import json
import logging
import re
import secrets
from datetime import timedelta
from hashlib import sha256

from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.hashers import check_password
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.signing import BadSignature, SignatureExpired
from django.core.validators import validate_email
from django.db import IntegrityError, connection, transaction
from django.db.models import Q, Value
from django.db.models.functions import Concat, Trim
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from .emails import send_verification_email, send_password_reset_email, send_email_change_email
from .forms import SignupForm
from .models import EmailVerification, PendingEmailChange
from .legal import acceptance_error, record_acceptance
from .tokens import (
    validate_verification_token, token_matches_user, email_change_fingerprint,
    generate_verification_status_token, validate_verification_status_token,
)


logger = logging.getLogger(__name__)


def send_if_allowed(user, *, password_reset=False):
    # A shared cache is required when deploying multiple workers.
    scope = "reset-mail" if password_reset else "verification-mail"
    key = f"lms-auth:{scope}:{user.pk}"
    if not cache.add(key, 1, timeout=60):
        return "cooldown"
    try:
        if password_reset:
            send_password_reset_email(user)
        else:
            send_verification_email(user)
        return "sent"
    except Exception:
        cache.delete(key)
        logger.warning("Account email delivery failed (user id=%s, scope=%s)", user.pk, scope)
        return "failed"


def credentials(request):
    try:
        body = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}
    return body if isinstance(body, dict) else {}


def email_address(data):
    email = data.get("email")
    if not isinstance(email, str) or len(email) > 254:
        return None
    email = email.strip().lower()
    try:
        validate_email(email)
    except ValidationError:
        return None
    return email


def throttled(scope, email):
    digest = sha256(email.encode()).hexdigest()
    key = f"lms-auth:{scope}:{digest}"
    if cache.add(key, 1, timeout=300):
        return False
    try:
        return cache.incr(key) > 12
    except ValueError:
        cache.add(key, 1, timeout=300)
        return False


@never_cache
@require_GET
def account_csrf(request):
    return JsonResponse({"token": get_token(request)})


@never_cache
@require_POST
def account_sign_in(request):
    data = credentials(request)
    email = email_address(data)
    password = data.get("password")
    if not email or not isinstance(password, str) or not 0 < len(password) <= 256:
        return JsonResponse({"error": "Enter a valid email and password."}, status=400)
    if throttled("sign-in", email):
        return JsonResponse({"error": "Too many attempts. Try again in a few minutes."}, status=429)

    users = get_user_model().objects
    matches = list(users.filter(email__iexact=email).values_list("username", flat=True)[:2])
    if len(matches) != 1:
        # Match the password hashing work performed by Django for a failed login.
        get_user_model()().set_password(password)
        return JsonResponse({"error": "Email or password is incorrect."}, status=401)
    user = authenticate(request, username=matches[0], password=password)
    if user is None:
        return JsonResponse({"error": "Email or password is incorrect."}, status=401)
    if not EmailVerification.is_verified(user):
        delivery = send_if_allowed(user)
        messages = {
            "sent": "Verify your email before signing in. A verification link has been sent. Check your inbox and spam folder.",
            "cooldown": "Verify your email before signing in. A verification link was recently requested. Check your inbox or try again in a minute.",
            "failed": "Verify your email before signing in. We could not send the verification email. Please try again.",
        }
        return JsonResponse({
            "error": messages[delivery], "code": "email_not_verified", "delivery": delivery,
            "verification_status_token": generate_verification_status_token(user),
        }, status=403)
    error = acceptance_error(data)
    if error is not None:
        return error
    record_acceptance(user)
    login(request, user)
    return JsonResponse({"username": user.get_username()})


def lock_email_address(email):
    # Serialize signup and email-change claims for the same normalized address.
    if connection.vendor == "postgresql":
        key = int.from_bytes(sha256(email.encode()).digest()[:8], "big", signed=True)
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [key])


USERNAME_PATTERN = re.compile(r"[A-Za-z0-9_.+-]{1,150}")
USERNAME_FORMAT = "Use 1–150 letters, numbers, underscores, dots, hyphens or plus signs (no spaces or @)."
USERNAME_TAKEN = "This username is already taken."


def username_value(raw):
    if not isinstance(raw, str):
        return None
    name = raw.strip()
    return name if USERNAME_PATTERN.fullmatch(name) else None


def username_taken(name, exclude_id=None):
    # Reserve old display names as well while existing accounts synchronize their handle.
    users = get_user_model().objects.annotate(
        legacy_name=Trim(Concat("first_name", Value(" "), "last_name")),
    ).filter(Q(username__iexact=name) | Q(legacy_name__iexact=name))
    if exclude_id is not None:
        users = users.exclude(pk=exclude_id)
    return users.exists()


def lock_username(name):
    if connection.vendor == "postgresql":
        key = int.from_bytes(sha256(("username:" + name.lower()).encode()).digest()[:8], "big", signed=True)
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [key])


@never_cache
@require_GET
def account_username_available(request):
    name = username_value(request.GET.get("username"))
    editing = request.GET.get("editing") == "1"
    if editing and not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to edit your username."}, status=401)
    if not name:
        return JsonResponse({"available": False, "message": USERNAME_FORMAT})
    # The Next.js proxy shares its peer address across anonymous users.
    peer = str(request.user.pk) if request.user.is_authenticated else request.META.get("REMOTE_ADDR", "unknown")
    key = "lms-auth:username-check:" + sha256(peer.encode()).hexdigest()
    if not cache.add(key, 1, timeout=60):
        try:
            if cache.incr(key) > 600:
                return JsonResponse({"error": "Too many checks. Try again shortly."}, status=429)
        except ValueError:
            cache.add(key, 1, timeout=60)
    taken = username_taken(name, request.user.pk if editing else None)
    return JsonResponse({"available": not taken, "message": USERNAME_TAKEN if taken else "Username is available."})


def signup_error(errors, status=400):
    return JsonResponse({
        "error": next(iter(errors.values()))[0],
        "field_errors": errors,
    }, status=status)


@never_cache
@require_POST
def account_sign_up(request):
    data = credentials(request)
    error = acceptance_error(data)
    if error is not None:
        return error
    email = email_address(data)
    username, password, confirm = (data.get(key) for key in ("username", "password", "confirm"))
    errors = {}
    if not email:
        errors["email"] = ["Enter a valid email address."]
    for field, value, limit in (("username", username, 150), ("password", password, 256), ("confirm", confirm, 256)):
        if not isinstance(value, str) or not value:
            errors[field] = ["This field is required."]
        elif len(value) > limit:
            errors[field] = [f"Use at most {limit} characters."]
    name = username_value(username)
    if not name:
        errors["username"] = [USERNAME_FORMAT]
    if errors:
        return signup_error(errors)
    username = name
    if throttled("sign-up", email):
        return JsonResponse({"error": "Too many attempts. Try again in a few minutes."}, status=429)

    users = get_user_model().objects
    if users.filter(email__iexact=email).exists():
        return signup_error({"email": ["An account already uses that email."]}, status=409)
    if username_taken(username):
        return signup_error({"username": [USERNAME_TAKEN]}, status=409)
    form = SignupForm(data={"username": username, "email": email, "password1": password, "password2": confirm})
    if not form.is_valid():
        return signup_error(form.signup_field_errors())
    try:
        with transaction.atomic():
            lock_email_address(email)
            lock_username(username)
            if username_taken(username):
                return signup_error({"username": [USERNAME_TAKEN]}, status=409)
            if users.filter(email__iexact=email).exists():
                return signup_error({"email": ["An account already uses that email."]}, status=409)
            user = form.save()
            record_acceptance(user)
    except IntegrityError:
        return signup_error({"username": ["That username is already taken."]}, status=409)
    delivery = send_if_allowed(user)
    return JsonResponse({
        "verification_required": True, "delivery": delivery,
        "verification_status_token": generate_verification_status_token(user),
    }, status=201)


@never_cache
@require_POST
def account_sign_out(request):
    logout(request)
    return JsonResponse({"signed_out": True})


@never_cache
@require_POST
def account_verify_email(request):
    token = credentials(request).get("token")
    if not isinstance(token, str) or not 0 < len(token) <= 2048:
        return JsonResponse({"error": "Invalid verification link."}, status=400)
    try:
        data = validate_verification_token(token)
        with transaction.atomic():
            user = get_user_model().objects.select_for_update().get(pk=data["id"])
            if not user.is_active or not user.email or not token_matches_user(data, user):
                return JsonResponse({"error": "Invalid verification link."}, status=400)
            # Do not verify ambiguous addresses on the built-in auth.User model.
            if get_user_model().objects.filter(email__iexact=user.email).exclude(pk=user.pk).exists():
                return JsonResponse({"error": "This address is associated with multiple accounts. Contact support."}, status=409)
            EmailVerification.objects.update_or_create(
                user=user, defaults={"verified_email": user.email},
            )
    except SignatureExpired:
        return JsonResponse({"error": "Verification link expired. Request a new link."}, status=400)
    except (BadSignature, get_user_model().DoesNotExist, KeyError, TypeError, ValueError):
        return JsonResponse({"error": "Invalid verification link."}, status=400)
    return JsonResponse({"verified": True})


@never_cache
@require_GET
def account_verification_status(request):
    # Require a signed capability issued after signup or password authentication.
    # Never expose verification status via an arbitrary email address lookup.
    authorization = request.headers.get("Authorization", "")
    prefix = "Bearer "
    if not authorization.startswith(prefix) or not 0 < len(authorization) - len(prefix) <= 2048:
        return JsonResponse({"status": "expired"}, status=401)
    token = authorization[len(prefix):]
    try:
        data = validate_verification_status_token(token)
        user = get_user_model().objects.get(pk=data["id"])
        if not user.is_active or not user.email or not token_matches_user(data, user):
            return JsonResponse({"status": "expired"}, status=401)
    except (BadSignature, get_user_model().DoesNotExist, KeyError, TypeError, ValueError):
        return JsonResponse({"status": "expired"}, status=401)
    return JsonResponse({"status": "verified" if EmailVerification.is_verified(user) else "pending"})


@never_cache
@require_POST
def account_resend_verification(request):
    email = email_address(credentials(request))
    if not email:
        return JsonResponse({"error": "Enter a valid email address."}, status=400)
    if throttled("resend-verification", email):
        return JsonResponse({"error": "Too many attempts. Try again later."}, status=429)
    matches = list(get_user_model().objects.filter(email__iexact=email, is_active=True)[:2])
    if len(matches) == 1 and not EmailVerification.is_verified(matches[0]):
        send_if_allowed(matches[0])
    # The response is identical for unknown, verified, and unverified addresses.
    return JsonResponse({"message": "If an unverified account exists, a link will be sent."})


RESET_INVALID = "This password reset link is invalid or has expired. Request a new link."


@never_cache
@require_POST
def account_forgot_password(request):
    email = email_address(credentials(request))
    if not email:
        return JsonResponse({"error": "Enter a valid email address."}, status=400)
    if throttled("forgot-password", email):
        return JsonResponse({"error": "Too many attempts. Try again later."}, status=429)
    matches = list(get_user_model().objects.filter(email__iexact=email)[:2])
    if len(matches) == 1 and matches[0].is_active and matches[0].has_usable_password():
        send_if_allowed(matches[0], password_reset=True)
    return JsonResponse({"message": "If an account exists, a password reset link will be sent."})


def reset_user(data, *, lock=False):
    uid, token = data.get("uid"), data.get("token")
    if (not isinstance(uid, str) or not uid.isascii() or not uid.isdecimal()
            or not 0 < len(uid) <= 19 or int(uid) > 9223372036854775807
            or not isinstance(token, str) or not 0 < len(token) <= 128):
        return None
    users = get_user_model().objects
    if lock:
        users = users.select_for_update()
    user = users.filter(pk=int(uid), is_active=True).first()
    if (not user or not user.email or not user.has_usable_password()
            or not default_token_generator.check_token(user, token)):
        return None
    if get_user_model().objects.filter(email__iexact=user.email).exclude(pk=user.pk).exists():
        return None
    return user


@never_cache
@require_POST
def account_check_reset(request):
    if not reset_user(credentials(request)):
        return JsonResponse({"error": RESET_INVALID, "code": "invalid_reset"}, status=400)
    return JsonResponse({"valid": True})


@never_cache
@require_POST
def account_reset_password(request):
    data = credentials(request)
    with transaction.atomic():
        # Recheck while holding the row lock so concurrent requests cannot reuse a token.
        user = reset_user(data, lock=True)
        if not user:
            return JsonResponse({"error": RESET_INVALID, "code": "invalid_reset"}, status=400)
        password, confirm = data.get("password"), data.get("confirm")
        errors = {}
        if not isinstance(password, str) or not 0 < len(password) <= 256:
            errors["password"] = ["Enter a new password of at most 256 characters."]
        if not isinstance(confirm, str) or not 0 < len(confirm) <= 256 or password != confirm:
            errors["confirm"] = ["Passwords do not match."]
        if errors:
            return signup_error(errors)
        # Use the hash directly; user.check_password may upgrade an old hash on a match.
        if check_password(password, user.password):
            return signup_error({"password": ["The new password must differ from your current password."]})
        try:
            validate_password(password, user)
        except ValidationError as exc:
            return signup_error({"password": exc.messages})
        user.set_password(password)
        user.save(update_fields=["password"])
        # Possession of a valid reset link also proves access to the registered email.
        if not EmailVerification.is_verified(user):
            EmailVerification.objects.update_or_create(user=user, defaults={"verified_email": user.email})
    return JsonResponse({"reset": True})

@never_cache
@require_POST
def account_update_name(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to update your profile."}, status=401)
    name = username_value(credentials(request).get("name"))
    if not name:
        return signup_error({"username": [USERNAME_FORMAT]})
    try:
        with transaction.atomic():
            user = get_user_model().objects.select_for_update().get(pk=request.user.pk)
            lock_username(name)
            if username_taken(name, user.pk):
                return signup_error({"username": [USERNAME_TAKEN]}, status=409)
            user.username = name
            user.first_name = name
            user.last_name = ""
            user.save(update_fields=["username", "first_name", "last_name"])
    except IntegrityError:
        return signup_error({"username": [USERNAME_TAKEN]}, status=409)
    return JsonResponse({"display_name": name, "username": name})


@never_cache
@require_POST
def account_request_email_change(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to change your email."}, status=401)
    data = credentials(request)
    email, password = email_address(data), data.get("password")
    if not email or not isinstance(password, str) or not 0 < len(password) <= 256:
        return JsonResponse({"error": "Enter a valid new email and current password."}, status=400)
    if throttled("email-change-password", str(request.user.pk)):
        return JsonResponse({"error": "Too many attempts. Try again in a few minutes."}, status=429)
    users = get_user_model().objects
    key = f"lms-auth:email-change:{request.user.pk}"
    token = secrets.token_urlsafe(32)
    digest = sha256(token.encode()).hexdigest()
    with transaction.atomic():
        user = users.select_for_update().get(pk=request.user.pk)
        if not user.is_active or not check_password(password, user.password):
            return JsonResponse({"error": "Current password is incorrect."}, status=403)
        if not EmailVerification.is_verified(user):
            return JsonResponse({"error": "Verify your current email first."}, status=403)
        if email == user.email.lower():
            return JsonResponse({"error": "Enter a different email address."}, status=400)
        if users.filter(email__iexact=email).exclude(pk=user.pk).exists():
            return JsonResponse({"error": "That email is already in use."}, status=409)
        if not cache.add(key, 1, timeout=60):
            return JsonResponse({"error": "Wait 60 seconds before requesting another link."}, status=429)
        PendingEmailChange.objects.update_or_create(user=user, defaults={
            "email": email, "token_digest": digest,
            "fingerprint": email_change_fingerprint(user),
            "expires_at": timezone.now() + timedelta(minutes=30),
        })
    try:
        send_email_change_email(email, token)
    except Exception:
        PendingEmailChange.objects.filter(user=user, token_digest=digest).delete()
        cache.delete(key)
        logger.warning("Email change delivery failed (user id=%s)", user.pk)
        return JsonResponse({"error": "Could not send the confirmation email. Your current email is unchanged."}, status=503)
    return JsonResponse({"pending": True})


@never_cache
@require_POST
def account_confirm_email_change(request):
    token = credentials(request).get("token")
    invalid = {"error": "This email change link is invalid or expired. Request a new link in Settings."}
    if not isinstance(token, str) or len(token) != 43 or not token.isascii():
        return JsonResponse(invalid, status=400)
    digest = sha256(token.encode()).hexdigest()
    users = get_user_model().objects
    with transaction.atomic():
        user_id = PendingEmailChange.objects.filter(token_digest=digest).values_list("user_id", flat=True).first()
        if user_id is None:
            return JsonResponse(invalid, status=400)
        user = users.select_for_update().filter(pk=user_id, is_active=True).first()
        pending = PendingEmailChange.objects.select_for_update().filter(user_id=user_id, token_digest=digest).first()
        if (not user or not pending or pending.expires_at <= timezone.now()
                or not constant_time_compare(pending.fingerprint, email_change_fingerprint(user))):
            return JsonResponse(invalid, status=400)
        lock_email_address(pending.email)
        if users.filter(email__iexact=pending.email).exclude(pk=user.pk).exists():
            return JsonResponse({"error": "That email is already in use."}, status=409)
        user.email = pending.email
        user.save(update_fields=["email"])
        EmailVerification.objects.update_or_create(user=user, defaults={"verified_email": user.email})
        pending.delete()
    return JsonResponse({"changed": True})
