import unittest

from copy import deepcopy

from agent.conversation_context import build_model_context
from config.ai_profiles import get_profile


class TestConversationContext(unittest.TestCase):

    def setUp(self):
        self.messages = [
            {"role": "system", "content": "System instructions"}
        ]

        for number in range(20):
            self.messages.extend([
                {
                    "role": "user",
                    "content": f"Question {number}"
                },
                {
                    "role": "assistant",
                    "content": f"Answer {number}"
                }
            ])

        self.messages.append({
            "role": "user",
            "content": "Current question"
        })

    def context(self, profile):
        return build_model_context(
            self.messages, get_profile(profile)
        )

    def test_lightweight_history_limit(self):
        self.assertEqual(
            len(self.context("lightweight")), 8
        )

    def test_balanced_history_limit(self):
        self.assertEqual(
            len(self.context("balanced")), 14
        )

    def test_performance_history_limit(self):
        self.assertEqual(
            len(self.context("performance")), 26
        )

    def test_system_preserved(self):
        self.assertEqual(
            self.context("lightweight")[0],
            self.messages[0]
        )

    def test_current_question_preserved(self):
        self.assertEqual(
            self.context("lightweight")[-1],
            self.messages[-1]
        )

    def test_latest_completed_turns(self):
        context = self.context("lightweight")

        self.assertEqual(
            context[-2]["content"], "Answer 19"
        )

    def test_original_history_unchanged(self):
        original = deepcopy(self.messages)

        self.context("lightweight")

        self.assertEqual(self.messages, original)

    def test_interrupted_turn_excluded(self):
        self.messages[-3]["status"] = "interrupted"
        self.messages[-2]["status"] = "interrupted"

        contents = [
            message["content"]
            for message in self.context("lightweight")
        ]

        self.assertNotIn("Answer 19", contents)
        self.assertNotIn("Question 19", contents)

    def test_context_size_limit(self):
        self.messages[-2]["content"] = "X" * 10000

        self.assertEqual(
            len(self.context("lightweight")), 2
        )

    def test_current_question_not_truncated(self):
        question = "X" * 15000

        self.messages[-1]["content"] = question

        context = self.context("lightweight")

        self.assertEqual(context[-1]["content"], question)


if __name__ == "__main__":
    unittest.main()
