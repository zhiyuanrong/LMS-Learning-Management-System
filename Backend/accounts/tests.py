from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client, TestCase, override_settings
from django.core import mail
from urllib.parse import urlparse, parse_qs
from unittest.mock import patch

from .models import EmailVerification, PolicyAcceptance
from .legal import TERMS_VERSION, PRIVACY_VERSION
from .tokens import generate_verification_token


class AccountTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = Client(enforce_csrf_checks=True)

    def submit(self, endpoint, data, *, accept=True):
        if accept and endpoint in ("sign-up", "sign-in"):
            data = {"legal_accepted": True, "terms_version": TERMS_VERSION,
                    "privacy_version": PRIVACY_VERSION, **data}
        token = self.client.get("/api/account/csrf/").json()["token"]
        return self.client.post(
            f"/api/account/{endpoint}/",
            data,
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )

    def test_signup_requires_explicit_current_policy_acceptance(self):
        data = {"username": "adultstudent", "email": "adult@example.com",
                "password": "Coffee!Stars7Moon", "confirm": "Coffee!Stars7Moon"}
        for invalid in ({}, {"legal_accepted": False}, {"legal_accepted": "true"},
                        {"legal_accepted": 1}, {"legal_accepted": True, "terms_version": "old",
                                               "privacy_version": PRIVACY_VERSION},
                        {"legal_accepted": True, "terms_version": TERMS_VERSION}):
            with self.subTest(invalid=invalid):
                result = self.submit("sign-up", {**data, **invalid}, accept=False)
                self.assertIn(result.status_code, (400, 409))
                self.assertFalse(get_user_model().objects.exists())
                self.assertFalse(PolicyAcceptance.objects.exists())
                self.assertEqual(len(mail.outbox), 0)
        result = self.submit("sign-up", data)
        self.assertEqual(result.status_code, 201, result.content)
        user = get_user_model().objects.get(username=data["username"])
        acceptance = PolicyAcceptance.objects.get(user=user)
        self.assertEqual((acceptance.terms_version, acceptance.privacy_version),
                         (TERMS_VERSION, PRIVACY_VERSION))
        self.assertTrue(acceptance.age_confirmed)
        self.assertIsNotNone(acceptance.accepted_at)

    def test_existing_login_requires_acceptance_and_keeps_first_timestamp(self):
        user = get_user_model().objects.create_user(
            username="existing", email="existing@example.com", password="Coffee!Stars7Moon")
        EmailVerification.objects.create(user=user, verified_email=user.email)
        data = {"email": user.email, "password": "Coffee!Stars7Moon"}
        self.assertEqual(self.submit("sign-in", data, accept=False).json()["code"], "legal_acceptance_required")
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertFalse(PolicyAcceptance.objects.exists())
        self.assertEqual(self.submit("sign-in", {**data, "password": "incorrect"}).status_code, 401)
        self.assertFalse(PolicyAcceptance.objects.exists())
        self.assertEqual(self.submit("sign-in", data).status_code, 200)
        first = PolicyAcceptance.objects.get(user=user)
        self.client.logout()
        stale = self.submit("sign-in", {**data, "privacy_version": "old"})
        self.assertEqual(stale.json()["code"], "legal_version_changed")
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertEqual(self.submit("sign-in", data).status_code, 200)
        self.assertEqual(PolicyAcceptance.objects.filter(user=user).count(), 1)
        self.assertEqual(PolicyAcceptance.objects.get(user=user).accepted_at, first.accepted_at)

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

    def test_verification_status_updates_across_devices_without_login(self):
        password = "Coffee!Stars7Moon"
        result = self.submit("sign-up", {
            "username": "student", "email": "student@example.com",
            "password": password, "confirm": password,
        })
        self.assertEqual(result.status_code, 201)
        watch = result.json()["verification_status_token"]
        endpoint = "/api/account/verification-status/"
        headers = {"HTTP_AUTHORIZATION": f"Bearer {watch}"}
        pending = self.client.get(endpoint, **headers)
        self.assertEqual(pending.json(), {"status": "pending"})
        self.assertIn("no-store", pending["Cache-Control"])
        self.assertEqual(self.client.get(endpoint + "?email=student@example.com").status_code, 401)

        # A second browser follows the email link without the first browser's cookies.
        phone = Client(enforce_csrf_checks=True)
        csrf = phone.get("/api/account/csrf/").json()["token"]
        url = next(line for line in mail.outbox[0].body.splitlines() if line.startswith("http"))
        token = parse_qs(urlparse(url).query)["token"][0]
        # Neither token can be substituted for the other.
        self.assertEqual(self.client.get(endpoint, HTTP_AUTHORIZATION=f"Bearer {token}").status_code, 401)
        self.assertEqual(self.submit("verify-email", {"token": watch}).status_code, 400)
        self.assertEqual(phone.post("/api/account/verify-email/", {"token": token},
            content_type="application/json", HTTP_X_CSRFTOKEN=csrf).status_code, 200)

        self.assertEqual(self.client.get(endpoint, **headers).json(), {"status": "verified"})
        self.assertEqual(self.client.get(endpoint, **headers).json(), {"status": "verified"})
        self.assertEqual(self.client.get("/api/me/profile/").status_code, 401)
        self.assertEqual(phone.get("/api/me/profile/").status_code, 401)
        self.assertEqual(self.submit("sign-in", {"email": "student@example.com", "password": password}).status_code, 200)

    def test_verification_status_capability_requires_correct_password_and_expires(self):
        password = "StrongPassword!42"
        user = get_user_model().objects.create_user(
            username="student", email="student@example.com", password=password)
        wrong = self.submit("sign-in", {"email": user.email, "password": "wrong"})
        self.assertNotIn("verification_status_token", wrong.json())
        resend = self.submit("resend-verification", {"email": user.email})
        self.assertNotIn("verification_status_token", resend.json())
        result = self.submit("sign-in", {"email": user.email, "password": password})
        self.assertEqual(result.status_code, 403)
        watch = result.json()["verification_status_token"]
        endpoint = "/api/account/verification-status/"
        headers = {"HTTP_AUTHORIZATION": f"Bearer {watch}"}
        self.assertEqual(self.client.get(endpoint, **headers).json(), {"status": "pending"})
        self.assertEqual(self.client.get(endpoint, HTTP_AUTHORIZATION=f"Bearer {watch}x").status_code, 401)
        with override_settings(EMAIL_VERIFICATION_MAX_AGE=-1):
            self.assertEqual(self.client.get(endpoint, **headers).status_code, 401)
        user.set_password("NewPassword!42")
        user.save(update_fields=["password"])
        self.assertEqual(self.client.get(endpoint, **headers).status_code, 401)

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
        self.assertEqual(response.status_code, 409)
        self.assertEqual(set(response.json()["field_errors"]), {"username"})

    def test_signup_returns_email_error_for_taken_email(self):
        get_user_model().objects.create_user(username="other", email="student@example.com", password="StrongPassword!42")
        response = self.submit("sign-up", {
            "username": "student", "email": "STUDENT@example.com",
            "password": "Coffee!Stars7Moon", "confirm": "Coffee!Stars7Moon",
        })
        self.assertEqual(response.status_code, 409)
        self.assertEqual(set(response.json()["field_errors"]), {"email"})

    def test_unverified_login_sends_email_automatically_with_shared_cooldown(self):
        password = "StrongPassword!42"
        user = get_user_model().objects.create_user(
            username="student", email="student@example.com", password=password)
        credentials = {"email": user.email, "password": password}
        wrong = self.submit("sign-in", {**credentials, "password": "wrong"})
        self.assertEqual(wrong.status_code, 401)
        self.assertEqual(len(mail.outbox), 0)

        result = self.submit("sign-in", credentials)
        self.assertEqual(result.status_code, 403)
        self.assertEqual(result.json()["code"], "email_not_verified")
        self.assertIn("has been sent", result.json()["error"])
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [user.email])
        self.assertEqual(self.client.get("/api/me/profile/").status_code, 401)

        self.assertEqual(self.submit("sign-in", credentials).status_code, 403)
        self.assertEqual(self.submit("resend-verification", {"email": user.email}).status_code, 200)
        self.assertEqual(len(mail.outbox), 1)

        url = next(line for line in mail.outbox[0].body.splitlines() if line.startswith("http"))
        token = parse_qs(urlparse(url).query)["token"][0]
        self.assertEqual(self.submit("verify-email", {"token": token}).status_code, 200)
        self.assertEqual(self.submit("sign-in", credentials).status_code, 200)
        self.assertEqual(len(mail.outbox), 1)

    def test_unverified_login_can_retry_after_delivery_failure(self):
        password = "StrongPassword!42"
        user = get_user_model().objects.create_user(
            username="student", email="student@example.com", password=password)
        credentials = {"email": user.email, "password": password}
        with patch("accounts.views.send_verification_email", side_effect=OSError):
            result = self.submit("sign-in", credentials)
        self.assertEqual(result.status_code, 403)
        self.assertIn("could not send", result.json()["error"])
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(self.submit("sign-in", credentials).status_code, 403)
        self.assertEqual(len(mail.outbox), 1)

    def test_password_reset_flow_and_one_time_token(self):
        old = "StrongPassword!42"
        new = "Coffee!Stars7Moon"
        user = get_user_model().objects.create_user(
            username="student", email="student@example.com", password=old)
        EmailVerification.objects.create(user=user, verified_email=user.email)
        self.assertEqual(self.submit("sign-in", {"email": user.email, "password": old}).status_code, 200)
        requested = self.submit("forgot-password", {"email": user.email})
        self.assertEqual(requested.status_code, 200)
        self.assertEqual(self.submit("forgot-password", {"email": user.email}).json(), requested.json())
        self.assertEqual(self.submit("forgot-password", {"email": "unknown@example.com"}).json(), requested.json())
        self.assertEqual(len(mail.outbox), 1)
        url = next(line for line in mail.outbox[0].body.splitlines() if line.startswith("http"))
        self.assertEqual(urlparse(url).path, "/reset-password")
        link = {key: values[0] for key, values in parse_qs(urlparse(url).query).items()}
        self.assertEqual(self.submit("check-reset", link).status_code, 200)
        self.assertEqual(self.submit("reset-password", {**link, "password": old, "confirm": old}).status_code, 400)
        self.assertEqual(self.submit("reset-password", {**link, "password": new, "confirm": "mismatch"}).status_code, 400)
        self.assertEqual(self.submit("reset-password", {**link, "password": "12345678", "confirm": "12345678"}).status_code, 400)
        user.refresh_from_db()
        self.assertTrue(user.check_password(old))
        self.assertEqual(self.submit("reset-password", {**link, "password": new, "confirm": new}).status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.check_password(new))
        self.assertFalse(user.check_password(old))
        self.assertTrue(EmailVerification.is_verified(user))
        self.assertEqual(self.submit("check-reset", link).status_code, 400)
        self.assertEqual(self.submit("reset-password", {**link, "password": old, "confirm": old}).status_code, 400)
        self.assertEqual(self.client.get("/api/me/profile/").status_code, 401)
        self.assertEqual(self.submit("sign-in", {"email": user.email, "password": old}).status_code, 401)
        self.assertEqual(self.submit("sign-in", {"email": user.email, "password": new}).status_code, 200)

    def test_reset_rejects_expired_invalid_and_verification_tokens(self):
        from django.contrib.auth.tokens import default_token_generator
        user = get_user_model().objects.create_user(
            username="student", email="student@example.com", password="StrongPassword!42")
        link = {"uid": str(user.pk), "token": default_token_generator.make_token(user)}
        self.assertEqual(self.submit("check-reset", {**link, "token": generate_verification_token(user)}).status_code, 400)
        self.assertEqual(self.submit("check-reset", {**link, "uid": "9999999999999999999"}).status_code, 400)
        with override_settings(PASSWORD_RESET_TIMEOUT=-1):
            self.assertEqual(self.submit("check-reset", link).status_code, 400)
        self.assertFalse(EmailVerification.is_verified(user))
        self.assertEqual(self.submit("reset-password", {**link, "password": "Coffee!Stars7Moon", "confirm": "Coffee!Stars7Moon"}).status_code, 200)
        self.assertTrue(EmailVerification.is_verified(user))

    def test_reset_does_not_send_for_inactive_or_ambiguous_accounts(self):
        for name, email, active in [
            ("inactive", "inactive@example.com", False),
            ("first", "duplicate@example.com", True),
            ("second", "duplicate@example.com", False),
        ]:
            get_user_model().objects.create_user(username=name, email=email, is_active=active, password="StrongPassword!42")
        for email in ("inactive@example.com", "duplicate@example.com", "missing@example.com"):
            self.assertEqual(self.submit("forgot-password", {"email": email}).status_code, 200)
        self.assertEqual(len(mail.outbox), 0)

    def test_profile_settings_and_email_change(self):
        password = "StrongPassword!42"
        user = get_user_model().objects.create_user(username="student", email="old@example.com", password=password)
        EmailVerification.objects.create(user=user, verified_email=user.email)
        self.assertEqual(self.submit("update-name", {"name": "JasonRong"}).status_code, 401)
        self.client.force_login(user)
        self.assertEqual(self.client.post("/api/account/update-name/", {}).status_code, 403)
        self.assertEqual(self.submit("update-name", {"name": "JasonRong"}).status_code, 200)
        profile = self.client.get("/api/me/profile/").json()
        self.assertEqual(profile["display_name"], "JasonRong")
        self.assertEqual(profile["username"], "JasonRong")
        self.assertEqual(profile["email"], "old@example.com")
        data = {"email": "NEW@example.com", "password": password}
        self.assertEqual(self.submit("request-email-change", {**data, "password": "wrong"}).status_code, 403)
        self.assertEqual(self.submit("request-email-change", data).status_code, 200)
        self.assertEqual(self.submit("request-email-change", data).status_code, 429)
        self.assertEqual(mail.outbox[-1].to, ["new@example.com"])
        url = next(line for line in mail.outbox[-1].body.splitlines() if line.startswith("http"))
        token = parse_qs(urlparse(url).query)["token"][0]
        user.refresh_from_db()
        self.assertEqual(user.email, "old@example.com")
        self.assertTrue(EmailVerification.is_verified(user))
        self.client.logout()
        self.assertEqual(self.submit("confirm-email-change", {"token": token}).status_code, 200)
        self.assertEqual(self.submit("confirm-email-change", {"token": token}).status_code, 400)
        user.refresh_from_db()
        self.assertEqual(user.email, "new@example.com")
        self.assertTrue(EmailVerification.is_verified(user))
        self.assertEqual(self.submit("sign-in", {"email": "new@example.com", "password": password}).status_code, 200)
        self.assertEqual(self.submit("sign-in", {"email": "old@example.com", "password": password}).status_code, 401)

    def test_email_change_duplicate_expired_and_delivery_failure(self):
        from django.utils import timezone
        from .models import PendingEmailChange
        password = "StrongPassword!42"
        user = get_user_model().objects.create_user(username="student", email="old@example.com", password=password)
        EmailVerification.objects.create(user=user, verified_email=user.email)
        get_user_model().objects.create_user(username="other", email="taken@example.com", password=password)
        self.client.force_login(user)
        self.assertEqual(self.submit("request-email-change", {"email": "TAKEN@example.com", "password": password}).status_code, 409)
        data = {"email": "new@example.com", "password": password}
        with patch("accounts.views.send_email_change_email", side_effect=OSError):
            self.assertEqual(self.submit("request-email-change", data).status_code, 503)
        self.assertFalse(PendingEmailChange.objects.filter(user=user).exists())
        self.assertEqual(self.submit("request-email-change", data).status_code, 200)
        url = next(line for line in mail.outbox[-1].body.splitlines() if line.startswith("http"))
        token = parse_qs(urlparse(url).query)["token"][0]
        PendingEmailChange.objects.filter(user=user).update(expires_at=timezone.now())
        self.assertEqual(self.submit("confirm-email-change", {"token": token}).status_code, 400)
        user.refresh_from_db()
        self.assertEqual(user.email, "old@example.com")

    def test_username_availability_and_rename_share_restrictions(self):
        users = get_user_model().objects
        user = users.create_user(username="student", first_name="JuiceWrld", email="old@example.com", password="StrongPassword!42")
        EmailVerification.objects.create(user=user, verified_email=user.email)
        other = users.create_user(username="Taken", first_name="Legacy", email="other@example.com", password="StrongPassword!42")
        url = "/api/account/username-available/"
        for name in ("TAKEN", "legacy", "JuiceWrld", "not allowed"):
            self.assertFalse(self.client.get(url, {"username": name}).json()["available"])
        self.assertTrue(self.client.get(url, {"username": "fresh"}).json()["available"])
        self.client.force_login(user)
        self.assertTrue(self.client.get(url, {"username": "JuiceWrld", "editing": 1}).json()["available"])
        self.assertFalse(self.client.get(url, {"username": "Taken", "editing": 1}).json()["available"])
        self.assertEqual(self.submit("update-name", {"name": "tAkEn"}).status_code, 409)
        self.assertEqual(self.submit("update-name", {"name": "Legacy"}).status_code, 409)
        self.assertEqual(self.submit("update-name", {"name": "bad name"}).status_code, 400)
        self.assertEqual(self.submit("update-name", {"name": "JuiceWrld"}).status_code, 200)
        user.refresh_from_db()
        self.assertEqual(user.username, "JuiceWrld")
        self.assertEqual(user.get_full_name(), "JuiceWrld")
        self.assertEqual(user.email, "old@example.com")
        self.assertTrue(EmailVerification.is_verified(user))
        self.assertEqual(self.client.get("/api/me/profile/").json()["username"], "JuiceWrld")
        self.assertTrue(self.client.get(url, {"username": "JuiceWrld", "editing": 1}).json()["available"])
        self.assertEqual(self.submit("sign-out", {}).status_code, 200)
        self.assertEqual(self.submit("sign-in", {"email": user.email, "password": "StrongPassword!42"}).status_code, 200)
        self.assertTrue(users.filter(pk=other.pk, username="Taken").exists())
