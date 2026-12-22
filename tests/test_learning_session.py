import unittest

from types import SimpleNamespace

from gui.learning_session import (
    LearningSession,
    get_learning_session
)

from gui.guided_content import (
    get_topics,
    get_workflow
)


class TestLearningSession(unittest.TestCase):

    def setUp(self):
        self.session = LearningSession()

    def test_initial_state(self):
        self.assertTrue(self.session.enabled)
        self.assertEqual(self.session.topic, "red")

    def test_initial_progress(self):
        self.assertEqual(self.session.progress(), (0, 4))

    def test_choose_topic(self):
        self.session.choose("purple")
        self.assertEqual(self.session.topic, "purple")

    def test_invalid_topic(self):
        with self.assertRaises(ValueError):
            self.session.choose("unknown")

    def test_complete_lesson(self):
        self.session.mark_complete("red")
        self.assertEqual(self.session.progress(), (1, 4))

    def test_duplicate_completion(self):
        self.session.mark_complete("red")
        self.session.mark_complete("red")
        self.assertEqual(self.session.progress(), (1, 4))

    def test_advance_lesson(self):
        self.assertEqual(self.session.next_topic(), "blue")

    def test_last_lesson(self):
        self.session.choose("review")
        self.assertEqual(self.session.next_topic(), "review")

    def test_workspace_request(self):
        self.assertEqual(
            self.session.request_workspace(),
            "Scanner"
        )

    def test_consume_request(self):
        self.session.request_workspace()
        self.assertTrue(self.session.consume_request("red"))
        self.assertFalse(self.session.consume_request("red"))

    def test_disabled_guidance(self):
        self.session.enabled = False

        with self.assertRaises(RuntimeError):
            self.session.request_workspace()

    def test_session_reused(self):
        window = SimpleNamespace()

        self.assertIs(
            get_learning_session(window),
            get_learning_session(window)
        )

    def test_sessions_independent(self):
        other = LearningSession()

        self.session.mark_complete("blue")

        self.assertEqual(other.progress(), (0, 4))

    def test_workflow_instructions(self):
        for topic in get_topics():
            self.assertTrue(get_workflow(topic).strip())


if __name__ == "__main__":
    unittest.main()
