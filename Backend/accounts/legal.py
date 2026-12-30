"""Versioned admission check for the policies shown at /terms and /privacy."""
from django.http import JsonResponse

from .models import PolicyAcceptance

TERMS_VERSION = "2026-12-29"
PRIVACY_VERSION = "2026-12-29"


def acceptance_error(data):
    if data.get("legal_accepted") is not True:
        return JsonResponse({
            "error": "Confirm that you are 18 or older and agree to the Terms of Use and acknowledge the Privacy Policy.",
            "code": "legal_acceptance_required",
        }, status=400)
    if data.get("terms_version") != TERMS_VERSION or data.get("privacy_version") != PRIVACY_VERSION:
        return JsonResponse({
            "error": "The policies have been updated. Refresh this page, review them and confirm again.",
            "code": "legal_version_changed",
        }, status=409)
    return None


def record_acceptance(user):
    # Call only after explicit version-matched acceptance and verified credentials.
    # Keep the original timestamp even when a user checks the box on subsequent logins.
    return PolicyAcceptance.objects.get_or_create(
        user=user, terms_version=TERMS_VERSION, privacy_version=PRIVACY_VERSION,
    )[0]
