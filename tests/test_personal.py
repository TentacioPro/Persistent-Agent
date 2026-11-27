"""Regression checks for the personal feedback and goal lifecycle."""

import io
import json
import sqlite3
import unittest
from argparse import Namespace
from contextlib import redirect_stdout
from unittest.mock import Mock

import personal


class PersonalTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript(personal.SCHEMA)

    def test_only_accepted_feedback_guides_later_chat(self):
        model = Mock(return_value="Here is a plan.")
        with redirect_stdout(io.StringIO()):
            personal.chat(self.db, model, "Plan my next project.")
            personal.run(
                self.db,
                Namespace(
                    command="feedback", id=1, text="Start plans with a 20-minute task."
                ),
            )
        review = Mock(return_value="Start project plans with a 20-minute task.")
        self.assertEqual(personal.dream(self.db, review), 1)
        self.assertEqual(personal.dream(self.db, review), 0)

        for action, expected in (
            (None, []),
            ("accept", [review.return_value]),
            ("dismiss", []),
        ):
            with self.subTest(action=action), redirect_stdout(io.StringIO()):
                if action:
                    personal.run(self.db, Namespace(command=action, id=1))
                personal.chat(self.db, model, "Plan a new hobby.")
                messages = model.call_args.args[0]
                context = json.loads(
                    messages[0]["content"].split("Local context\n", 1)[1]
                )
                self.assertEqual(context["approved_lessons"], expected)
                self.assertTrue(
                    all(
                        "20-minute task" not in item["content"] for item in messages[1:]
                    )
                )

    def test_heartbeat_retries_a_failure_and_drafts_once(self):
        with redirect_stdout(io.StringIO()):
            personal.run(
                self.db, Namespace(command="goal", text="Publish a writing portfolio.")
            )
        failed_model = Mock(side_effect=personal.ModelError("model server restarting"))
        with self.assertRaises(personal.ModelError):
            personal.heartbeat(self.db, failed_model)

        model = Mock(return_value="Pick three writing samples.")
        self.assertEqual(personal.heartbeat(self.db, model), 1)
        self.assertEqual(personal.heartbeat(self.db, model), 0)
        model.assert_called_once()
        inbox = io.StringIO()
        with redirect_stdout(inbox):
            personal.show_rows(self.db, "inbox")
        self.assertIn(model.return_value, inbox.getvalue())

    def test_output_limit_returns_partial_chat_and_rejects_partial_lessons(self):
        payload = {
            "choices": [
                {"finish_reason": "length", "message": {"content": "A partial reply."}}
            ]
        }
        model = personal.LocalModel(personal.DEFAULT_URL, "personal")
        model.opener.open = Mock(
            side_effect=lambda *args, **kwargs: io.BytesIO(json.dumps(payload).encode())
        )

        self.assertIn("Output limit reached", model([], allow_partial=True))
        with self.assertRaisesRegex(personal.ModelError, "ran out of room"):
            model([], extract_lesson=True)
