import unittest

from types import SimpleNamespace
from unittest.mock import Mock, patch

from gui.tutor_handoff import (
    build_tutor_question,
    open_tutor_for_topic
)


class TestTutorHandoff(unittest.TestCase):

    def setUp(self):
        self.window = SimpleNamespace(
            agent_mode="Chat",
            show_page=Mock(),
            mode_selector=Mock(),
            chat_entry=Mock(),
            send_message=Mock()
        )

        self.window.change_mode = Mock(
            side_effect=lambda mode: setattr(
                self.window, "agent_mode", mode
            )
        )

    def test_question_context(self):
        question = build_tutor_question("red")
        self.assertIn("Red Team", question)
        self.assertIn("synthetic example", question)

    def test_select_tutor_mode(self):
        with patch(
            "gui.tutor_handoff.protected_flags",
            return_value=(False, False)
        ):
            self.assertTrue(
                open_tutor_for_topic(self.window, "red")
            )

        self.window.show_page.assert_called_once_with("AI Chat")
        self.window.change_mode.assert_called_once_with("Tutor")

    def test_no_automatic_submission(self):
        with patch(
            "gui.tutor_handoff.protected_flags",
            return_value=(False, False)
        ):
            open_tutor_for_topic(self.window, "blue")

        self.window.send_message.assert_not_called()

    def test_busy_protection(self):
        with patch(
            "gui.tutor_handoff.protected_flags",
            return_value=(True, False)
        ), patch("gui.tutor_handoff.messagebox.showinfo"):

            self.assertFalse(
                open_tutor_for_topic(self.window, "purple")
            )

        self.window.show_page.assert_not_called()


if __name__ == "__main__":
    unittest.main()
