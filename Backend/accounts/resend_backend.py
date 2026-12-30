"""Django email adapter for Resend's HTTPS API (no SMTP dependency)."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from django.core.mail.backends.base import BaseEmailBackend

class ResendDeliveryError(RuntimeError):
    """Keep provider credentials, message content and recipient data out of logs."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class ResendEmailBackend(BaseEmailBackend):
    def __init__(self, api_key, timeout=10, fail_silently=False, **kwargs):
        super().__init__(**kwargs)
        self.api_key = api_key
        self.timeout = timeout
        self.fail_silently = fail_silently
        self.opener = build_opener(_NoRedirect())

    def send_messages(self, email_messages):
        sent = 0
        for message in email_messages or []:
            if not message.recipients():
                continue
            try:
                # Existing account emails are plain text. Reject unsupported
                # features rather than silently removing content or recipients.
                if (message.attachments or message.cc or message.bcc or message.reply_to
                        or message.extra_headers or getattr(message, "alternatives", [])
                        or message.content_subtype != "plain"):
                    raise ResendDeliveryError("Unsupported email features.")
                payload = {
                    "from": message.from_email,
                    "to": message.to,
                    "subject": message.subject,
                }
                template = getattr(message, "resend_template", None)
                if template:
                    payload["template"] = template
                else:
                    payload["text"] = message.body
                request = Request(
                    "https://api.resend.com/emails",
                    data=json.dumps(payload).encode("utf-8"),
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                        "User-Agent": "999hub-mail/1.0",
                    },
                    method="POST",
                )
                with self.opener.open(request, timeout=self.timeout) as response:
                    result = json.loads(response.read(65536))
                    if not isinstance(result, dict) or not result.get("id"):
                        raise ResendDeliveryError("Email provider did not acknowledge the message.")
                sent += 1
            except HTTPError as exc:
                if not self.fail_silently:
                    raise ResendDeliveryError(f"Email provider returned HTTP {exc.code}.") from None
            except (URLError, OSError, ValueError, ResendDeliveryError):
                if not self.fail_silently:
                    raise ResendDeliveryError("Email delivery failed.") from None
        return sent
