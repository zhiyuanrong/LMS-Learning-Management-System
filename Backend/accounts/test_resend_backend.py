import json
from unittest.mock import patch
from urllib.error import HTTPError

from django.core.mail import EmailMessage, send_mail
from django.test import SimpleTestCase, override_settings

from .resend_backend import ResendDeliveryError, ResendEmailBackend


class ResendBackendTests(SimpleTestCase):
    @override_settings(MAILERS={"default": {
        "BACKEND": "accounts.resend_backend.ResendEmailBackend",
        "OPTIONS": {"api_key": "test-key"},
    }})
    @patch("accounts.resend_backend.build_opener")
    def test_django_send_mail_uses_https(self, build):
        opener = build.return_value
        opener.open.return_value.__enter__.return_value.read.return_value = b'{"id":"test-id"}'
        self.assertEqual(send_mail("Verify", "https://example.test/verify", "sender@example.test", ["user@example.test"]), 1)
        request = opener.open.call_args.args[0]
        self.assertEqual(request.full_url, "https://api.resend.com/emails")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-key")
        self.assertEqual(json.loads(request.data)["to"], ["user@example.test"])

    @patch("accounts.resend_backend.build_opener")
    def test_provider_failure_is_not_reported_as_success(self, build):
        build.return_value.open.side_effect = HTTPError("https://api.resend.com/emails", 403, "Forbidden", {}, None)
        message = EmailMessage("Verify", "body", "sender@example.test", ["user@example.test"])
        with self.assertRaisesMessage(ResendDeliveryError, "HTTP 403"):
            ResendEmailBackend("test-key").send_messages([message])
        self.assertEqual(ResendEmailBackend("test-key", fail_silently=True).send_messages([message]), 0)

    @patch("accounts.resend_backend.build_opener")
    def test_unacknowledged_delivery_fails(self, build):
        build.return_value.open.return_value.__enter__.return_value.read.return_value = b'{}'
        message = EmailMessage("Verify", "body", "sender@example.test", ["user@example.test"])
        with self.assertRaises(ResendDeliveryError):
            ResendEmailBackend("test-key").send_messages([message])
