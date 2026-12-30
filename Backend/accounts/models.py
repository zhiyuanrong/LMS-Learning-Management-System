import uuid

from django.conf import settings
from django.db import models


class EmailVerification(models.Model):
    """Keep verification separate from Django's existing auth.User table."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="email_verification",
    )
    verified_email = models.EmailField(max_length=254)
    verified_at = models.DateTimeField(auto_now=True)

    @classmethod
    def is_verified(cls, user):
        return bool(user.email) and cls.objects.filter(
            user=user, verified_email=user.email,
        ).exists()


class PendingEmailChange(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    email = models.EmailField(max_length=254)
    token_digest = models.CharField(max_length=64, unique=True)
    fingerprint = models.CharField(max_length=64)
    expires_at = models.DateTimeField()


class GoogleIdentity(models.Model):
    """Stable Google subject, separate from the user's mutable email address."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="google_identity",
    )
    subject = models.CharField(max_length=255, unique=True)
    linked_at = models.DateTimeField(auto_now_add=True)


class ProfilePicture(models.Model):
    """One small, normalized public avatar per account, stored durably in PostgreSQL."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile_picture",
    )
    version = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    image = models.BinaryField(max_length=96 * 1024, editable=False)

    @classmethod
    def version_for(cls, user):
        if not user.is_authenticated:
            return None
        return cls.objects.filter(user=user).values_list("version", flat=True).first()


class PolicyAcceptance(models.Model):
    """Record the first explicit acknowledgement of each pair of policy versions."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="policy_acceptances",
    )
    terms_version = models.CharField(max_length=32)
    privacy_version = models.CharField(max_length=32)
    accepted_at = models.DateTimeField(auto_now_add=True)
    age_confirmed = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "terms_version", "privacy_version"],
                                    name="unique_user_policy_versions"),
            models.CheckConstraint(condition=models.Q(age_confirmed=True), name="policy_adult_confirmed"),
        ]
