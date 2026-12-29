from django.conf import settings
from django.core.signing import TimestampSigner
from django.utils.crypto import salted_hmac, constant_time_compare


signer = TimestampSigner(salt="accounts.email-verification.v1")
status_signer = TimestampSigner(salt="accounts.email-verification-status.v1")


def _fingerprint(user):
    # Bind the token to the current address and password without exposing either.
    return salted_hmac(
        "accounts.email-verification.fingerprint",
        f"{user.pk}:{user.email}:{user.password}",
        algorithm="sha256",
    ).hexdigest()


def generate_verification_token(user):
    return signer.sign_object({"id": user.pk, "fingerprint": _fingerprint(user)})


def validate_verification_token(token):
    return signer.unsign_object(token, max_age=settings.EMAIL_VERIFICATION_MAX_AGE)


def generate_verification_status_token(user):
    # This capability can only read verification status, not verify or sign in.
    return status_signer.sign_object({"id": user.pk, "fingerprint": _fingerprint(user)})


def validate_verification_status_token(token):
    return status_signer.unsign_object(token, max_age=settings.EMAIL_VERIFICATION_MAX_AGE)


def token_matches_user(data, user):
    return constant_time_compare(data["fingerprint"], _fingerprint(user))


def email_change_fingerprint(user):
    return salted_hmac(
        "accounts.email-change.fingerprint",
        f"{user.pk}:{user.email}:{user.password}",
        algorithm="sha256",
    ).hexdigest()
