from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client, TestCase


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
