import json
from unittest.mock import patch

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from Home.assistant import answer_question, retrieve
from Home.models import tour


class AssistantTests(TestCase):
    def setUp(self):
        cache.clear()
        tour.objects.create(
            name="Ekaki Cup", townhall="TH16", format="5v5",
            status="REGISTRATION OPEN", description="Weekend knockout event.",
            prizepool="500.00", regdate="2026-12-01",
        )

    def post(self, body, raw=False):
        return self.client.post(
            reverse("assistant_chat"),
            data=body if raw else json.dumps(body),
            content_type="application/json",
        )

    def test_rejects_get(self):
        self.assertEqual(self.client.get(reverse("assistant_chat")).status_code, 405)

    def test_validation(self):
        self.assertEqual(self.post({"message": "  "}).status_code, 400)
        self.assertEqual(self.post({"message": "x" * 1001}).status_code, 400)
        self.assertEqual(self.post("not json", raw=True).status_code, 400)
        self.assertEqual(self.post([1, 2]).status_code, 400)

    @override_settings(ANTHROPIC_API_KEY="")
    def test_answers_from_live_tournament_data(self):
        res = self.post({"message": "Is registration open for the Ekaki Cup?"})
        self.assertEqual(res.status_code, 200)
        answer = res.json()["answer"]
        self.assertIn("Ekaki Cup", answer)
        self.assertIn("REGISTRATION OPEN", answer)

    @override_settings(ANTHROPIC_API_KEY="")
    def test_unknown_question_points_to_discord(self):
        self.assertIn("discord.gg", answer_question("zzzqqq flurbo"))

    @override_settings(ANTHROPIC_API_KEY="")
    def test_greeting(self):
        self.assertIn("Ask me about", answer_question("hello"))

    def test_private_fields_never_indexed(self):
        from Signup.models import Signup
        Signup.objects.create(
            username="p1", email="secret@example.com", age=20, country="India",
            contact_number="9999999999", townhall=15, image="a.png", sign="b.png", password="pw",
        )
        blob = " ".join(c["text"] for c in retrieve("players registered", k=10))
        for secret in ("secret@example.com", "9999999999", "pw"):
            self.assertNotIn(secret, blob)

    @override_settings(ANTHROPIC_API_KEY="test-key")
    def test_model_failure_falls_back(self):
        import requests
        with patch("Home.assistant.requests.post", side_effect=requests.ConnectionError()):
            answer = answer_question("Tell me about Ekaki Cup")
        self.assertIn("Ekaki Cup", answer)

    @override_settings(ANTHROPIC_API_KEY="test-key")
    def test_model_called_with_context_and_clean_history(self):
        class FakeResp:
            def raise_for_status(self): pass
            def json(self): return {"content": [{"type": "text", "text": "Yes, it is open."}]}
        with patch("Home.assistant.requests.post", return_value=FakeResp()) as post:
            answer = answer_question(
                "Is Ekaki Cup open?",
                [{"role": "assistant", "content": "stray"}, {"role": "user", "content": "hi"},
                 {"role": "bogus", "content": "x"}],
            )
        self.assertEqual(answer, "Yes, it is open.")
        sent = post.call_args.kwargs["json"]["messages"]
        self.assertEqual(sent[0]["role"], "user")          # leading assistant turn dropped
        self.assertIn("Ekaki Cup", sent[-1]["content"])    # retrieved context attached
        self.assertNotIn("bogus", json.dumps(sent))

    @override_settings(ANTHROPIC_API_KEY="")
    def test_rate_limit(self):
        for _ in range(20):
            self.assertEqual(self.post({"message": "hello"}).status_code, 200)
        self.assertEqual(self.post({"message": "hello"}).status_code, 429)
