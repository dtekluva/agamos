import logging

import requests
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

log = logging.getLogger(__name__)

API_URL = "https://api.resend.com/emails"


class ResendEmailBackend(BaseEmailBackend):
    """Send mail through Resend's HTTP API (POST /emails) using RESEND_API_KEY.

    Works with Django's normal send_mail / EmailMultiAlternatives, so existing
    callers keep working and HTML alternatives are forwarded as Resend `html`.
    The key can only send from mg.agamos.events.
    """

    def send_messages(self, email_messages):
        sent = 0
        for message in email_messages or []:
            body = {
                "from": message.from_email,
                "to": list(message.to),
                "subject": message.subject,
                "text": message.body,
            }
            if message.cc:
                body["cc"] = list(message.cc)
            if message.bcc:
                body["bcc"] = list(message.bcc)
            if message.reply_to:
                body["reply_to"] = list(message.reply_to)
            for content, mimetype in getattr(message, "alternatives", []) or []:
                if mimetype == "text/html":
                    body["html"] = content
            try:
                resp = requests.post(
                    API_URL,
                    json=body,
                    headers={"Authorization": f"Bearer {settings.RESEND_API_KEY}"},
                    timeout=15,
                )
                resp.raise_for_status()
                sent += 1
            except requests.RequestException as e:
                detail = getattr(getattr(e, "response", None), "text", "")[:300]
                log.warning("resend send to %s failed: %s %s", message.to, e, detail)
                if not self.fail_silently:
                    raise
        return sent
