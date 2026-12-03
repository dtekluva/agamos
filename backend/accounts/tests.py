from unittest import mock

from django.core.mail import EmailMultiAlternatives
from django.test import SimpleTestCase, override_settings

from config.email_backend import ResendEmailBackend


class ResendBackendTests(SimpleTestCase):
    @override_settings(RESEND_API_KEY="k")
    def test_posts_json_with_a_bearer_key(self):
        m = EmailMultiAlternatives("Hi", "text", "Agamos <no-reply@mg.example.com>", ["a@b.com"],
                                   reply_to=["help@example.com"])
        m.attach_alternative("<b>html</b>", "text/html")
        with mock.patch("config.email_backend.requests.post") as post:
            self.assertEqual(ResendEmailBackend().send_messages([m]), 1)
        url, kw = post.call_args.args[0], post.call_args.kwargs
        self.assertEqual(url, "https://api.resend.com/emails")
        self.assertEqual(kw["headers"]["Authorization"], "Bearer k")
        self.assertEqual(kw["json"]["to"], ["a@b.com"])
        self.assertEqual(kw["json"]["html"], "<b>html</b>")
        self.assertEqual(kw["json"]["reply_to"], ["help@example.com"])
