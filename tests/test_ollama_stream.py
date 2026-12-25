import json
import unittest

from threading import Event
from unittest.mock import MagicMock, patch

import requests

from agent.ollama_stream import (
    StreamProtocolError,
    consume_chat_stream,
    stream_chat
)


def chunk(content="", done=False, **extra):
    return json.dumps({
        "message": {
            "role": "assistant",
            "content": content
        },
        "done": done,
        **extra
    }).encode()


class TestOllamaStream(unittest.TestCase):

    def test_incremental_delivery(self):
        received = []

        result = consume_chat_stream([
            chunk("Hello"),
            chunk(" world"),
            chunk(done=True)
        ], received.append)

        self.assertEqual(received, ["Hello", " world"])
        self.assertEqual(result.text, "Hello world")

    def test_completion_reason(self):
        result = consume_chat_stream([
            chunk("Answer"),
            chunk(done=True, done_reason="length")
        ], lambda _: None)

        self.assertEqual(result.done_reason, "length")

    def test_final_chunk_contains_text(self):
        result = consume_chat_stream([
            chunk("One"),
            chunk(" two", done=True)
        ], lambda _: None)

        self.assertEqual(result.text, "One two")

    def test_blank_lines_ignored(self):
        result = consume_chat_stream([
            b"", b"  ",
            chunk("Answer", done=True)
        ], lambda _: None)

        self.assertEqual(result.text, "Answer")

    def test_unicode(self):
        result = consume_chat_stream([
            chunk("DNS ✓", done=True)
        ], lambda _: None)

        self.assertEqual(result.text, "DNS ✓")

    def test_invalid_json(self):
        with self.assertRaises(StreamProtocolError):
            consume_chat_stream([b"invalid"], lambda _: None)

    def test_non_object(self):
        with self.assertRaises(StreamProtocolError):
            consume_chat_stream([b"[]"], lambda _: None)

    def test_server_error(self):
        with self.assertRaises(StreamProtocolError):
            consume_chat_stream([
                b'{"error":"test"}'
            ], lambda _: None)

    def test_invalid_completion_status(self):
        with self.assertRaises(StreamProtocolError):
            consume_chat_stream([
                chunk("Hello", done="true")
            ], lambda _: None)

    def test_invalid_role(self):
        record = {
            "done": True,
            "message": {
                "role": "user",
                "content": "Invalid"
            }
        }

        with self.assertRaises(StreamProtocolError):
            consume_chat_stream([
                json.dumps(record).encode()
            ], lambda _: None)

    def test_invalid_content(self):
        with self.assertRaises(StreamProtocolError):
            consume_chat_stream([
                chunk(123, done=True)
            ], lambda _: None)

    def test_empty_response(self):
        with self.assertRaises(StreamProtocolError):
            consume_chat_stream([
                chunk(done=True)
            ], lambda _: None)

    def test_incomplete_stream(self):
        with self.assertRaises(StreamProtocolError):
            consume_chat_stream([
                chunk("Partial")
            ], lambda _: None)

    def test_chunk_limit(self):
        with patch(
            "agent.ollama_stream.MAX_CHUNK_BYTES", 10
        ):
            with self.assertRaises(StreamProtocolError):
                consume_chat_stream([
                    chunk("Large")
                ], lambda _: None)

    def test_response_limit(self):
        with patch(
            "agent.ollama_stream.MAX_RESPONSE_CHARS", 5
        ):
            with self.assertRaises(StreamProtocolError):
                consume_chat_stream([
                    chunk("Hello"),
                    chunk(" world", done=True)
                ], lambda _: None)

    def test_cancel_before_stream(self):
        cancel = Event()
        cancel.set()

        result = consume_chat_stream(
            [],
            lambda _: None,
            cancel
        )

        self.assertTrue(result.cancelled)
        self.assertEqual(result.text, "")

    def test_cancel_after_first_chunk(self):
        cancel = Event()
        received = []

        def receive(text):
            received.append(text)
            cancel.set()

        result = consume_chat_stream([
            chunk("Partial"),
            chunk("Discarded", done=True)
        ], receive, cancel)

        self.assertTrue(result.cancelled)
        self.assertEqual(result.text, "Partial")
        self.assertEqual(received, ["Partial"])

    def test_http_streaming_and_cleanup(self):
        response = MagicMock()

        response.iter_lines.return_value = iter([
            chunk("Answer", done=True)
        ])

        context = MagicMock()
        context.__enter__.return_value = response

        payload = {"model": "test"}

        with patch(
            "agent.ollama_stream.requests.post",
            return_value=context
        ) as post:
            result = stream_chat(
                "http://127.0.0.1:11434/api/chat",
                payload,
                lambda _: None
            )

        self.assertEqual(result.text, "Answer")

        post.assert_called_once_with(
            "http://127.0.0.1:11434/api/chat",
            json={"model": "test", "stream": True},
            stream=True,
            allow_redirects=False,
            proxies={"no_proxy": "*"},
            timeout=(10, 120)
        )

        self.assertNotIn("stream", payload)
        context.__exit__.assert_called_once()

    def test_http_error_cleanup(self):
        response = MagicMock()

        response.raise_for_status.side_effect = (
            requests.HTTPError("test")
        )

        context = MagicMock()
        context.__enter__.return_value = response

        with patch(
            "agent.ollama_stream.requests.post",
            return_value=context
        ):
            with self.assertRaises(requests.HTTPError):
                stream_chat(
                    "http://127.0.0.1:11434/api/chat",
                    {},
                    lambda _: None
                )

        context.__exit__.assert_called_once()

    def test_cancel_prevents_http_request(self):
        cancel = Event()
        cancel.set()

        with patch(
            "agent.ollama_stream.requests.post"
        ) as post:
            result = stream_chat(
                "http://127.0.0.1:11434/api/chat",
                {},
                lambda _: None,
                cancel
            )

        self.assertTrue(result.cancelled)
        post.assert_not_called()


if __name__ == "__main__":
    unittest.main()
