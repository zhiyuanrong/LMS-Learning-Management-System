"""Google Identity Services authentication; Django still owns the session."""
import logging
import os
import re

from django.contrib.auth import get_user_model, login
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.utils.crypto import constant_time_compare
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .models import EmailVerification, GoogleIdentity
from .legal import acceptance_error, record_acceptance
from .views import (
    USERNAME_FORMAT, USERNAME_TAKEN, credentials, email_address,
    lock_email_address, lock_username, signup_error, throttled,
    username_taken, username_value,
)


logger = logging.getLogger(__name__)


def verify_google_credential(credential, client_id):
    # Lazy import keeps standard email/password login independent of Google.
    from google.auth.transport import requests
    from google.oauth2 import id_token

    return id_token.verify_oauth2_token(credential, requests.Request(), client_id)


def problem(message, status=400, code=None):
    return JsonResponse({"error": message, **({"code": code} if code else {})}, status=status)


@never_cache
@require_POST
def account_google_sign_in(request):
    client_id = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
    if not client_id:
        return problem("Google sign-in is not configured.", 503)
    data = credentials(request)
    error = acceptance_error(data)
    if error is not None:
        return error
    credential, nonce = data.get("credential"), data.get("nonce")
    if (not isinstance(credential, str) or not 0 < len(credential) <= 8192
            or not isinstance(nonce, str) or not re.fullmatch(r"[a-f0-9]{64}", nonce)):
        return problem("Start Google sign-in again.", 400, "google_restart")
    # The existing reverse proxy can share a peer IP, so avoid a tiny IP-only limit.
    if throttled("google-credential", credential):
        return problem("Too many attempts. Start Google sign-in again in a few minutes.", 429, "google_restart")
    try:
        claims = verify_google_credential(credential, client_id)
    except ValueError:
        return problem("Google sign-in expired or could not be verified. Try again.", 401, "google_restart")
    except Exception:
        # Never log credentials, claims, passwords, or Google error payloads.
        logger.warning("Google token verification service unavailable")
        return problem("Google sign-in is temporarily unavailable. Try again.", 503, "google_restart")

    subject = claims.get("sub")
    signed_nonce = claims.get("nonce")
    email = email_address(claims)
    if (not isinstance(subject, str) or not 0 < len(subject) <= 255
            or not isinstance(signed_nonce, str) or not constant_time_compare(signed_nonce, nonce)
            or not email or claims.get("email_verified") is not True):
        return problem("Google could not verify this sign-in. Try again.", 401, "google_restart")

    # Google is authoritative for Gmail and verified Workspace addresses.
    # Other addresses need our existing email verification before use.
    authoritative = email.endswith("@gmail.com") or bool(claims.get("hd"))
    users = get_user_model().objects
    try:
        with transaction.atomic():
            lock_email_address("google:" + subject)
            identity = GoogleIdentity.objects.filter(subject=subject).first()
            if identity:
                user = users.select_for_update().get(pk=identity.user_id)
                if not user.is_active or not EmailVerification.is_verified(user):
                    return problem("This account is unavailable. Contact support.", 403, "google_restart")
            else:
                lock_email_address(email)
                matches = list(users.select_for_update().filter(email__iexact=email)[:2])
                if len(matches) > 1:
                    return problem("This email belongs to multiple accounts. Contact support.", 409, "google_restart")
                if matches:
                    user = matches[0]
                    if not user.is_active or GoogleIdentity.objects.filter(user=user).exists():
                        return problem("Use your existing sign-in method or contact support.", 403, "google_restart")
                    password = data.get("password")
                    if not isinstance(password, str) or not 0 < len(password) <= 256:
                        return problem("Enter your existing 999 HUB password to link Google.", 409, "google_link_required")
                    if throttled("google-link-password", str(user.pk)):
                        return problem("Too many password attempts. Try again later.", 429, "google_restart")
                    if not user.check_password(password):
                        return problem("Your current password is incorrect.", 401, "google_link_required")
                    if not EmailVerification.is_verified(user):
                        if not authoritative:
                            return problem("Verify your email through regular sign-in before linking Google.", 403, "google_restart")
                        EmailVerification.objects.update_or_create(user=user, defaults={"verified_email": user.email})
                else:
                    if not authoritative:
                        return problem("Register and verify your email first, then link Google.", 403, "google_restart")
                    if data.get("username") is None:
                        return problem("Choose a username to finish creating your account.", 409, "google_username_required")
                    username = username_value(data.get("username"))
                    if not username:
                        return signup_error({"username": [USERNAME_FORMAT]})
                    lock_username(username)
                    if username_taken(username):
                        return signup_error({"username": [USERNAME_TAKEN]}, status=409)
                    user = users.create_user(username=username, email=email, password=None)
                    EmailVerification.objects.create(user=user, verified_email=email)
                GoogleIdentity.objects.create(user=user, subject=subject)
            record_acceptance(user)
    except IntegrityError:
        return problem("That account or username is already in use. Try Google sign-in again.", 409, "google_restart")
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    return JsonResponse({"username": user.get_username()})
