from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client, TestCase, override_settings
from django.core import mail
from urllib.parse import urlparse, parse_qs
from unittest.mock import patch

from .models import EmailVerification
from .tokens import generate_verification_token


class AccountTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = Client(enforce_csrf_checks=True)

    def submit(self, endpoint, data):
        token = self.client.get("/api/account/csrf/").json()["token"]
        return self.client.post(
            f"/api/account/{endpoint}/",
            data,
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )

    def test_signup_profile_logout_and_email_login(self):
        password = "Coffee!Stars7Moon"
        self.assertEqual(self.client.get("/api/me/profile/").status_code, 401)
        result = self.submit("sign-up", {
            "username": "newstudent",
            "email": "STUDENT@example.com",
            "password": password,
            "confirm": password,
        })
        self.assertEqual(result.status_code, 201, result.content)
        account = get_user_model().objects.get(username="newstudent")
        self.assertTrue(account.check_password(password))
        self.assertEqual(account.email, "student@example.com")
        self.assertEqual(self.client.get("/api/me/profile/").status_code, 401)
        self.assertFalse(EmailVerification.is_verified(account))
        self.assertEqual(len(mail.outbox), 1)
        url = next(line for line in mail.outbox[0].body.splitlines() if line.startswith("http"))
        token = parse_qs(urlparse(url).query)["token"][0]
        self.assertEqual(self.submit("sign-in", {"email": account.email, "password": password}).status_code, 403)
        self.assertEqual(self.submit("verify-email", {"token": token}).status_code, 200)
        self.assertTrue(EmailVerification.is_verified(account))
        self.assertEqual(self.submit("sign-in", {"email": account.email, "password": password}).status_code, 200)
        self.assertEqual(self.client.get("/api/me/profile/").json()["username"], "newstudent")

        self.assertEqual(self.submit("sign-out", {}).status_code, 200)
        self.assertEqual(self.client.get("/api/me/profile/").status_code, 401)
        self.assertEqual(self.submit("sign-in", {"email": account.email, "password": "wrong"}).status_code, 401)
        self.assertEqual(self.submit("sign-in", {"email": "STUDENT@example.com", "password": password}).status_code, 200)
        self.assertEqual(self.client.get("/api/me/profile/").json()["username"], "newstudent")

    def test_rejects_missing_csrf_and_duplicate_email(self):
        get_user_model().objects.create_user(username="existing", email="student@example.com", password="existing-password")
        self.assertEqual(self.client.post("/api/account/sign-in/", {}).status_code, 403)
        result = self.submit("sign-up", {
            "username": "different",
            "email": "STUDENT@example.com",
            "password": "Coffee!Stars7Moon",
            "confirm": "Coffee!Stars7Moon",
        })
        self.assertEqual(result.status_code, 409)
        self.assertFalse(get_user_model().objects.filter(username="different").exists())


    def test_invalid_expired_or_changed_email_token(self):
        user = get_user_model().objects.create_user(username="student", email="student@example.com", password="StrongPassword!42")
        token = generate_verification_token(user)
        self.assertEqual(self.submit("verify-email", {"token": token + "x"}).status_code, 400)
        with override_settings(EMAIL_VERIFICATION_MAX_AGE=-1):
            self.assertEqual(self.submit("verify-email", {"token": token}).status_code, 400)
        user.email = "changed@example.com"
        user.save(update_fields=["email"])
        self.assertEqual(self.submit("verify-email", {"token": token}).status_code, 400)
        self.assertFalse(EmailVerification.is_verified(user))

    def test_resend_is_rate_limited_and_does_not_reveal_existence(self):
        user = get_user_model().objects.create_user(username="student", email="student@example.com", password="StrongPassword!42")
        result = self.submit("resend-verification", {"email": user.email})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(self.submit("resend-verification", {"email": user.email}).json(), result.json())
        self.assertEqual(self.submit("resend-verification", {"email": "unknown@example.com"}).json(), result.json())
        self.assertEqual(len(mail.outbox), 1)

    def test_delivery_failure_leaves_account_available_for_resend(self):
        with patch("accounts.views.send_verification_email", side_effect=OSError):
            result = self.submit("sign-up", {"username": "student", "email": "student@example.com",
                "password": "Coffee!Stars7Moon", "confirm": "Coffee!Stars7Moon"})
        self.assertEqual(result.status_code, 201)
        self.assertEqual(self.submit("resend-verification", {"email": "student@example.com"}).status_code, 200)
        self.assertEqual(len(mail.outbox), 1)

    def test_verified_email_change_requires_new_verification(self):
        user = get_user_model().objects.create_user(username="student", email="student@example.com", password="StrongPassword!42")
        self.assertEqual(self.submit("verify-email", {"token": generate_verification_token(user)}).status_code, 200)
        user.email = "changed@example.com"
        user.save(update_fields=["email"])
        self.assertFalse(EmailVerification.is_verified(user))
        self.assertEqual(self.submit("sign-in", {"email": user.email, "password": "StrongPassword!42"}).status_code, 403)

    def test_signup_returns_password_error_on_password_not_confirmation(self):
        response = self.submit("sign-up", {
            "username": "student", "email": "student@example.com",
            "password": "12345678", "confirm": "12345678",
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.json()["field_errors"])
        self.assertNotIn("confirm", response.json()["field_errors"])

    def test_signup_returns_confirmation_error_for_mismatch(self):
        response = self.submit("sign-up", {
            "username": "student", "email": "student@example.com",
            "password": "Coffee!Stars7Moon", "confirm": "different",
        })
        self.assertEqual(response.status_code, 400)
        self.assertEqual(set(response.json()["field_errors"]), {"confirm"})

    def test_signup_returns_username_error_for_taken_username(self):
        get_user_model().objects.create_user(username="student", email="other@example.com", password="StrongPassword!42")
        response = self.submit("sign-up", {
            "username": "STUDENT", "email": "student@example.com",
            "password": "Coffee!Stars7Moon", "confirm": "Coffee!Stars7Moon",
        })
        self.assertEqual(response.status_code, 400)
        self.assertEqual(set(response.json()["field_errors"]), {"username"})

    def test_signup_returns_email_error_for_taken_email(self):
        get_user_model().objects.create_user(username="other", email="student@example.com", password="StrongPassword!42")
        response = self.submit("sign-up", {
            "username": "student", "email": "STUDENT@example.com",
            "password": "Coffee!Stars7Moon", "confirm": "Coffee!Stars7Moon",
        })
        self.assertEqual(response.status_code, 409)
        self.assertEqual(set(response.json()["field_errors"]), {"email"})
