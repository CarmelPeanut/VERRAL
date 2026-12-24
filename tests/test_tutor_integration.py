import unittest

from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

from gui.app import PentesterGUI
from agent.cybersecurity_tutor import TUTOR_SYSTEM_PROMPT


class TestTutorIntegration(unittest.TestCase):

    def request(self, mode):
        messages = [
            {"role": "system", "content": "VERRAL assistant"},
            {"role": "user", "content": "Explain an open TCP port."}
        ]

        window = SimpleNamespace(
            agent_mode=mode,
            chat_messages=messages,
            events=Mock()
        )

        response = MagicMock()

        response.__enter__.return_value = response
        response.iter_lines.return_value = [
            b'{"message":{"content":"An open port indicates a reachable service."},"done":true}'
        ]

        with patch(
            "gui.app.requests.post",
            return_value=response
        ) as post:
            PentesterGUI.run_chat(window)

        payload = post.call_args.kwargs["json"]

        return payload, window

    def test_tutor_prompt_applied(self):
        payload, _ = self.request("Tutor")

        self.assertIn(
            TUTOR_SYSTEM_PROMPT,
            payload["messages"][0]["content"]
        )

    def test_normal_chat_unchanged(self):
        payload, _ = self.request("Chat")

        self.assertNotIn(
            TUTOR_SYSTEM_PROMPT,
            payload["messages"][0]["content"]
        )

    def test_agent_chat_unchanged(self):
        payload, _ = self.request("Agent")

        self.assertNotIn(
            TUTOR_SYSTEM_PROMPT,
            payload["messages"][0]["content"]
        )

    def test_chat_history_preserved(self):
        _, window = self.request("Tutor")

        self.assertEqual(
            window.chat_messages[0]["content"],
            "VERRAL assistant"
        )

    def test_tutor_reply_delivered(self):
        _, window = self.request("Tutor")

        window.events.put.assert_any_call((
            "chat_response",
            "An open port indicates a reachable service."
        ))

        window.events.put.assert_any_call((
            "chat_finished", None
        ))


if __name__ == "__main__":
    unittest.main()
