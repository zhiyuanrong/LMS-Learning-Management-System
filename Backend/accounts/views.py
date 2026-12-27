import json
import logging
from hashlib import sha256

from django.contrib.auth import authenticate, get_user_model, login, logout
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.signing import BadSignature, SignatureExpired
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from .emails import send_verification_email
from .forms import SignupForm
from .models import EmailVerification
from .tokens import validate_verification_token, token_matches_user


logger = logging.getLogger(__name__)


def send_if_allowed(user):
    # A shared cache is required when deploying multiple workers.
    key = f"lms-auth:verification-mail:{user.pk}"
    if not cache.add(key, 1, timeout=60):
        return
    try:
        send_verification_email(user)
    except Exception:
        cache.delete(key)
        logger.warning("Verification email delivery failed (user id=%s)", user.pk)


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
        return JsonResponse({"error": "Verify your email before signing in. You can request another link.", "code": "email_not_verified"}, status=403)
    login(request, user)
    return JsonResponse({"username": user.get_username()})


def signup_error(errors, status=400):
    return JsonResponse({
        "error": next(iter(errors.values()))[0],
        "field_errors": errors,
    }, status=status)


@never_cache
@require_POST
def account_sign_up(request):
    data = credentials(request)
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
    if errors:
        return signup_error(errors)
    if throttled("sign-up", email):
        return JsonResponse({"error": "Too many attempts. Try again in a few minutes."}, status=429)

    users = get_user_model().objects
    if users.filter(email__iexact=email).exists():
        return signup_error({"email": ["An account already uses that email."]}, status=409)
    form = SignupForm(data={"username": username, "email": email, "password1": password, "password2": confirm})
    if not form.is_valid():
        return signup_error(form.signup_field_errors())
    try:
        with transaction.atomic():
            user = form.save()
    except IntegrityError:
        return signup_error({"username": ["That username is already taken."]}, status=409)
    send_if_allowed(user)
    return JsonResponse({"verification_required": True}, status=201)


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
