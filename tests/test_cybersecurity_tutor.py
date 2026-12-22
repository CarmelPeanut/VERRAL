import unittest

from agent.cybersecurity_tutor import (
    TUTOR_SYSTEM_PROMPT,
    build_tutor_messages
)


class TestCybersecurityTutor(unittest.TestCase):

    def setUp(self):
        self.messages = [
            {"role": "system", "content": "VERRAL assistant"},
            {"role": "user", "content": "What is a network port?"}
        ]

    def test_tutor_context(self):
        result = build_tutor_messages(self.messages)
        self.assertIn(TUTOR_SYSTEM_PROMPT, result[0]["content"])

    def test_original_context(self):
        result = build_tutor_messages(self.messages)
        self.assertIn("VERRAL assistant", result[0]["content"])

    def test_history_unchanged(self):
        build_tutor_messages(self.messages)
        self.assertEqual(
            self.messages[0]["content"],
            "VERRAL assistant"
        )

    def test_question_preserved(self):
        result = build_tutor_messages(self.messages)
        self.assertEqual(result[1], self.messages[1])

    def test_missing_history(self):
        with self.assertRaises(ValueError):
            build_tutor_messages([])

    def test_missing_system_context(self):
        with self.assertRaises(ValueError):
            build_tutor_messages(self.messages[1:])


if __name__ == "__main__":
    unittest.main()
