import unittest

from copy import deepcopy
from queue import Queue
from threading import Event
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from config.settings_manager import get_default_settings
from gui.app import PentesterGUI


class TestGUIAIConfiguration(unittest.TestCase):

    def run_request(self, profile, mode="Chat"):

        settings = get_default_settings()
        settings["ai"].update({
            "endpoint": "http://192.168.56.2:11434",
            "model": "example-model:3b",
            "hardware_profile": profile,
            "chat_token_limit": 256
        })

        messages = [
            {"role": "system", "content": "Test assistant"}
        ]

        for number in range(20):
            messages.extend([
                {"role": "user", "content": f"Question {number}"},
                {"role": "assistant", "content": f"Answer {number}"}
            ])

        messages.append({
            "role": "user",
            "content": "Current question"
        })

        original = deepcopy(messages)

        window = SimpleNamespace(
            agent_mode=mode,
            chat_messages=messages,
            events=Queue(),
            _chat_cancel_event=Event()
        )

        response = MagicMock()
        response.status_code = 200
        response.__enter__.return_value = response

        response.iter_lines.return_value = [
            b'{"message":{"content":"Test response"},"done":false}',
            b'{"message":{"content":""},"done":true,"done_reason":"stop"}'
        ]

        with patch(
            "agent.ai_provider.load_settings_strict",
            return_value=settings
        ), patch(
            "gui.app.requests.post",
            return_value=response
        ) as post:

            PentesterGUI.run_chat(window)

        post.assert_called_once()

        request = post.call_args
        payload = request.kwargs["json"]

        self.assertEqual(
            request.args[0],
            "http://192.168.56.2:11434/api/chat"
        )

        self.assertEqual(payload["model"], "example-model:3b")
        self.assertEqual(messages, original)

        self.assertEqual(
            payload["messages"][-1]["content"],
            "Current question"
        )

        events = []

        while not window.events.empty():
            events.append(window.events.get_nowait())

        self.assertIn(("chat_response", "Test response"), events)
        self.assertIn(("chat_finished", None), events)

        return payload

    def test_lightweight(self):
        payload = self.run_request("lightweight")
        self.assertEqual(payload["options"]["num_ctx"], 4096)
        self.assertEqual(payload["options"]["num_predict"], 256)
        self.assertEqual(len(payload["messages"]), 8)

    def test_balanced(self):
        payload = self.run_request("balanced")
        self.assertEqual(payload["options"]["num_ctx"], 8192)
        self.assertEqual(len(payload["messages"]), 14)

    def test_performance(self):
        payload = self.run_request("performance")
        self.assertEqual(payload["options"]["num_ctx"], 16384)
        self.assertEqual(len(payload["messages"]), 26)

    def test_tutor(self):
        payload = self.run_request("lightweight", "Tutor")
        self.assertEqual(payload["options"]["num_predict"], 768)
        self.assertEqual(payload["options"]["num_ctx"], 4096)


if __name__ == "__main__":
    unittest.main()
