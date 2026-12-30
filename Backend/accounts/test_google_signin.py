from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client, TestCase

from .models import EmailVerification, GoogleIdentity, PolicyAcceptance
from .legal import TERMS_VERSION, PRIVACY_VERSION


class GoogleSignInTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = Client(enforce_csrf_checks=True)
        self.nonce = "a" * 64
        self.claims = {
            "sub": "google-subject-001", "email": "student@gmail.com",
            "email_verified": True, "nonce": self.nonce,
        }
        self.env = patch.dict("os.environ", {"GOOGLE_CLIENT_ID": "test.apps.googleusercontent.com"})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.verify = patch("accounts.google_signin.verify_google_credential", return_value=self.claims)
        self.verifier = self.verify.start()
        self.addCleanup(self.verify.stop)

    def post(self, *, accept=True, **data):
        if accept:
            data = {"legal_accepted": True, "terms_version": TERMS_VERSION,
                    "privacy_version": PRIVACY_VERSION, **data}
        token = self.client.get("/api/account/csrf/").json()["token"]
        return self.client.post(
            "/api/account/google-sign-in/",
            {"credential": "signed-token", "nonce": self.nonce, **data},
            content_type="application/json", HTTP_X_CSRFTOKEN=token,
        )

    def test_google_requires_current_acceptance_before_creating_or_signing_in(self):
        self.assertEqual(self.post(username="student", accept=False).json()["code"],
                         "legal_acceptance_required")
        self.assertEqual(self.post(username="student", legal_accepted="true").status_code, 400)
        self.assertEqual(self.post(username="student", privacy_version="old").status_code, 409)
        self.assertFalse(get_user_model().objects.exists())
        self.assertFalse(PolicyAcceptance.objects.exists())
        self.assertFalse(GoogleIdentity.objects.exists())
        self.assertEqual(self.post(username="student").status_code, 200)
        user = get_user_model().objects.get(username="student")
        first = PolicyAcceptance.objects.get(user=user)
        self.assertTrue(first.age_confirmed)
        self.client.logout()
        self.assertEqual(self.post(accept=False).status_code, 400)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertEqual(self.post().status_code, 200)
        self.assertEqual(PolicyAcceptance.objects.filter(user=user).count(), 1)
        self.assertEqual(PolicyAcceptance.objects.get(user=user).accepted_at, first.accepted_at)

    def test_google_link_does_not_record_acceptance_without_correct_password(self):
        user = get_user_model().objects.create_user(
            username="existing", email=self.claims["email"], password="strong-password")
        EmailVerification.objects.create(user=user, verified_email=user.email)
        self.assertEqual(self.post(password="strong-password", accept=False).status_code, 400)
        self.assertEqual(self.post(password="wrong").status_code, 401)
        self.assertFalse(PolicyAcceptance.objects.exists())
        self.assertFalse(GoogleIdentity.objects.exists())
        self.assertEqual(self.post(password="strong-password").status_code, 200)
        self.assertTrue(PolicyAcceptance.objects.filter(user=user).exists())

    def test_registration_and_returning_subject(self):
        result = self.post()
        self.assertEqual(result.status_code, 409)
        self.assertEqual(result.json()["code"], "google_username_required")
        self.assertEqual(get_user_model().objects.count(), 0)
        result = self.post(username="student")
        self.assertEqual(result.status_code, 200, result.content)
        self.verifier.assert_called_with("signed-token", "test.apps.googleusercontent.com")
        user = get_user_model().objects.get(username="student")
        self.assertFalse(user.has_usable_password())
        self.assertTrue(EmailVerification.is_verified(user))
        self.assertEqual(GoogleIdentity.objects.get(user=user).subject, self.claims["sub"])
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))
        self.client.logout()
        self.claims["email"] = "renamed@gmail.com"
        self.assertEqual(self.post().status_code, 200)
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))
        user.refresh_from_db()
        self.assertEqual(user.email, "student@gmail.com")
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_existing_account_requires_password_and_preserves_id(self):
        user = get_user_model().objects.create_user(username="existing", email=self.claims["email"], password="strong-password")
        EmailVerification.objects.create(user=user, verified_email=user.email)
        self.assertEqual(self.post().json()["code"], "google_link_required")
        self.assertEqual(self.post(password="wrong").status_code, 401)
        self.assertFalse(GoogleIdentity.objects.exists())
        self.assertEqual(self.post(password="strong-password").status_code, 200)
        self.assertEqual(GoogleIdentity.objects.get().user_id, user.pk)
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))
        self.assertEqual(get_user_model().objects.count(), 1)
        self.client.logout()
        self.claims["sub"] = "other-google-subject"
        self.assertEqual(self.post(password="strong-password").status_code, 403)

    def test_username_check_is_case_insensitive(self):
        get_user_model().objects.create_user(username="Student", email="other@example.com")
        result = self.post(username="student")
        self.assertEqual(result.status_code, 409)
        self.assertIn("username", result.json()["field_errors"])
        self.assertFalse(GoogleIdentity.objects.exists())

    def test_unverified_or_non_authoritative_email(self):
        self.claims["email_verified"] = False
        self.assertEqual(self.post(username="student").status_code, 401)
        self.claims["email_verified"] = True
        self.claims["email"] = "student@example.com"
        self.assertEqual(self.post(username="student").status_code, 403)
        self.assertFalse(get_user_model().objects.exists())
        self.claims["hd"] = "example.com"
        self.assertEqual(self.post(username="student").status_code, 200)

    def test_non_authoritative_existing_email_can_link_after_verification(self):
        self.claims["email"] = "student@example.com"
        user = get_user_model().objects.create_user(username="existing", email=self.claims["email"], password="strong-password")
        self.assertEqual(self.post(password="strong-password").status_code, 403)
        EmailVerification.objects.create(user=user, verified_email=user.email)
        self.assertEqual(self.post(password="strong-password").status_code, 200)

    def test_rejects_bad_token_csrf_and_nonce(self):
        self.assertEqual(self.client.post("/api/account/google-sign-in/", {}).status_code, 403)
        self.assertEqual(self.post(nonce="b" * 64).status_code, 401)
        self.verifier.side_effect = ValueError("invalid token")
        self.assertEqual(self.post(username="student").status_code, 401)
        self.assertFalse(GoogleIdentity.objects.exists())
        self.assertFalse(get_user_model().objects.exists())

    def test_disabled_account_cannot_use_google(self):
        self.assertEqual(self.post(username="student").status_code, 200)
        self.client.logout()
        get_user_model().objects.filter(username="student").update(is_active=False)
        self.assertEqual(self.post().status_code, 403)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_unconfigured_google(self):
        with patch.dict("os.environ", {"GOOGLE_CLIENT_ID": ""}):
            self.assertEqual(self.post().status_code, 503)
