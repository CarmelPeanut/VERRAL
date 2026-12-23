import json
import unittest

from types import SimpleNamespace
from unittest.mock import Mock, patch

from agent.packet_interpretation import build_packet_interpretation
from gui.packet_ai_handoff import open_packet_interpretation
from test_packet_explorer_stats import packet


class TestPacketInterpretation(unittest.TestCase):

    def setUp(self):
        self.result = {
            "capture_name": "private_capture.pcap",
            "packet_count": 2,
            "truncated": False
        }
        self.selection = [packet()]

    def test_empty_selection(self):
        with self.assertRaises(ValueError):
            build_packet_interpretation(self.result, [])

    def test_selected_packet_count(self):
        question = build_packet_interpretation(
            self.result, self.selection
        )

        evidence = json.loads(question.split("Evidence: ", 1)[1])

        self.assertEqual(evidence["selected_packets"], 1)
        self.assertEqual(evidence["analyzed_packets"], 2)

    def test_private_filename_excluded(self):
        question = build_packet_interpretation(
            self.result, self.selection
        )

        self.assertNotIn("private_capture.pcap", question)

    def test_payload_excluded(self):
        selected = [packet(payload="private_test_payload")]

        question = build_packet_interpretation(
            self.result, selected
        )

        self.assertNotIn("private_test_payload", question)

    @patch("gui.packet_ai_handoff.protected_flags", return_value=(True, False))
    def test_busy_denies_handoff(self, flags):
        window = SimpleNamespace(show_page=Mock())

        self.assertFalse(
            open_packet_interpretation(
                window, self.result, self.selection
            )
        )

        window.show_page.assert_not_called()

    @patch("gui.packet_ai_handoff.protected_flags", return_value=(False, False))
    def test_tutor_handoff_without_submission(self, flags):
        window = SimpleNamespace(
            current_page="AI Chat",
            agent_mode="Tutor",
            show_page=Mock(),
            change_mode=Mock(),
            mode_selector=Mock(),
            chat_entry=Mock(),
            send_message=Mock()
        )

        self.assertTrue(open_packet_interpretation(
            window, self.result, self.selection
        ))

        window.change_mode.assert_called_once_with("Tutor")
        window.chat_entry.insert.assert_called_once()
        window.send_message.assert_not_called()


if __name__ == "__main__":
    unittest.main()
