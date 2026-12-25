import json
import unittest

from threading import Event
from unittest.mock import Mock, MagicMock

from agent.ai_provider import (
    AIConfiguration,
    create_provider
)

from config.settings_manager import get_default_settings


class TestAIProvider(unittest.TestCase):

    def setUp(self):
        self.settings = get_default_settings()

        self.post = Mock()
        self.get = Mock()

        self.provider = create_provider(
            self.settings,
            post=self.post,
            get=self.get
        )

        self.messages = [
            {"role": "user", "content": "What is DNS?"}
        ]

    def test_default_model(self):
        self.assertEqual(
            self.provider.configuration.model,
            "qwen2.5:3b"
        )

    def test_custom_model(self):
        self.settings["ai"]["model"] = "example-model:7b"

        provider = create_provider(self.settings)

        self.assertEqual(
            provider.configuration.model,
            "example-model:7b"
        )

    def test_custom_endpoint(self):
        self.settings["ai"]["endpoint"] = (
            "http://127.0.0.1:11434"
        )

        provider = create_provider(self.settings)

        self.assertEqual(
            provider.chat_url,
            "http://127.0.0.1:11434/api/chat"
        )

    def test_configuration_snapshot(self):
        self.settings["ai"]["model"] = "changed"

        self.assertEqual(
            self.provider.configuration.model,
            "qwen2.5:3b"
        )

    def test_unsupported_provider(self):
        self.settings["ai"]["provider"] = "unknown"

        with self.assertRaises(ValueError):
            create_provider(self.settings)

    def test_invalid_endpoint(self):
        self.settings["ai"]["endpoint"] = "invalid"

        with self.assertRaises(ValueError):
            create_provider(self.settings)

    def test_chat_options(self):
        options = self.provider.configuration.options("chat")
        self.assertEqual(options.max_tokens, 512)

    def test_tutor_options(self):
        options = self.provider.configuration.options("tutor")
        self.assertEqual(options.max_tokens, 1536)

    def test_assessment_options(self):
        options = self.provider.configuration.options("assessment")
        self.assertEqual(options.max_tokens, 1024)

    def test_selection_options(self):
        options = self.provider.configuration.options("selection")
        self.assertEqual(options.max_tokens, 64)
        self.assertEqual(options.timeout, (10, 60))

    def test_custom_token_limit(self):
        self.settings["ai"]["chat_token_limit"] = 256

        config = AIConfiguration.from_settings(self.settings)

        self.assertEqual(
            config.options("chat").max_tokens, 256
        )

    def test_unknown_task(self):
        with self.assertRaises(ValueError):
            self.provider.configuration.options("unknown")

    def test_completion(self):
        self.post.return_value.json.return_value = {
            "message": {"content": "DNS resolves names."},
            "done": True,
            "done_reason": "stop"
        }

        result = self.provider.complete(self.messages)

        self.assertEqual(result.text, "DNS resolves names.")

        request = self.post.call_args.kwargs

        self.assertFalse(request["json"]["stream"])
        self.assertEqual(
            request["json"]["model"], "qwen2.5:3b"
        )

    def test_invalid_completion(self):
        self.post.return_value.json.return_value = {
            "message": {"content": ""}
        }

        with self.assertRaises(ValueError):
            self.provider.complete(self.messages)

    def test_streaming(self):
        response = MagicMock()

        response.__enter__.return_value = response

        response.iter_lines.return_value = [
            json.dumps({
                "message": {
                    "role": "assistant",
                    "content": "DNS explanation"
                },
                "done": True,
                "done_reason": "stop"
            }).encode()
        ]

        self.post.return_value = response

        chunks = []

        result = self.provider.stream(
            self.messages, chunks.append
        )

        self.assertEqual(result.text, "DNS explanation")

        self.assertEqual(chunks, ["DNS explanation"])

    def test_pre_cancelled_stream(self):
        cancel = Event()
        cancel.set()

        result = self.provider.stream(
            self.messages,
            lambda text: None,
            cancel_event=cancel
        )

        self.assertTrue(result.cancelled)

        self.post.assert_not_called()

    def test_model_discovery(self):
        self.get.return_value.json.return_value = {
            "models": [
                {"name": "qwen2.5:3b"},
                {"name": "llama3.2:3b"},
                {"name": "qwen2.5:3b"}
            ]
        }

        self.assertEqual(
            self.provider.list_models(),
            ["llama3.2:3b", "qwen2.5:3b"]
        )

    def test_invalid_model_discovery(self):
        self.get.return_value.json.return_value = {
            "models": [{"name": ""}]
        }

        with self.assertRaises(ValueError):
            self.provider.list_models()


if __name__ == "__main__":
    unittest.main()
