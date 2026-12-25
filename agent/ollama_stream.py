"""Bounded streaming text responses from the local Ollama API."""

import json
from dataclasses import dataclass

import requests


MAX_CHUNK_BYTES = 262144
MAX_RESPONSE_CHARS = 1000000


class StreamProtocolError(ValueError):
    pass


@dataclass(frozen=True)
class StreamResult:
    text: str
    done_reason: str = ""
    cancelled: bool = False


def consume_chat_stream(lines, on_chunk, cancel_event=None):
    pieces = []
    size = 0

    iterator = iter(lines)

    while True:
        if cancel_event is not None and cancel_event.is_set():
            return StreamResult(
                "".join(pieces),
                cancelled=True
            )

        try:
            line = next(iterator)
        except StopIteration:
            break

        if cancel_event is not None and cancel_event.is_set():
            return StreamResult(
                "".join(pieces),
                cancelled=True
            )

        if not line or not line.strip():
            continue

        if len(line) > MAX_CHUNK_BYTES:
            raise StreamProtocolError("Streaming chunk too large")

        try:
            data = json.loads(line)
        except (ValueError, UnicodeError, TypeError):
            raise StreamProtocolError(
                "Invalid streaming JSON"
            ) from None

        if not isinstance(data, dict):
            raise StreamProtocolError("Invalid streaming record")

        if "error" in data:
            raise StreamProtocolError(
                "Ollama reported a streaming error"
            )

        done = data.get("done")

        if type(done) is not bool:
            raise StreamProtocolError(
                "Missing or invalid completion status"
            )

        message = data.get("message", {})

        if not isinstance(message, dict):
            raise StreamProtocolError(
                "Invalid streaming message"
            )

        if message.get("role", "assistant") != "assistant":
            raise StreamProtocolError(
                "Invalid streaming message role"
            )

        content = message.get("content", "")

        if not isinstance(content, str):
            raise StreamProtocolError(
                "Invalid streaming content"
            )

        size += len(content)

        if size > MAX_RESPONSE_CHARS:
            raise StreamProtocolError(
                "Streaming response exceeded size limit"
            )

        if content:
            pieces.append(content)
            on_chunk(content)

        if done:
            answer = "".join(pieces)

            if not answer.strip():
                raise StreamProtocolError(
                    "Empty AI response"
                )

            reason = data.get("done_reason", "")

            if not isinstance(reason, str):
                raise StreamProtocolError(
                    "Invalid completion reason"
                )

            return StreamResult(answer, reason)

    if cancel_event is not None and cancel_event.is_set():
        return StreamResult(
            "".join(pieces),
            cancelled=True
        )

    raise StreamProtocolError(
        "Stream ended before completion"
    )


def stream_chat(
    url,
    payload,
    on_chunk,
    cancel_event=None,
    timeout=(10, 120),
    post=None
):
    if cancel_event is not None and cancel_event.is_set():
        return StreamResult("", cancelled=True)

    request_body = dict(payload)
    request_body["stream"] = True

    request = requests.post if post is None else post

    with request(
        url,
        json=request_body,
        stream=True,
        allow_redirects=False,
        proxies={"no_proxy": "*"},
        timeout=timeout
    ) as response:

        status = getattr(response, "status_code", None)

        if isinstance(status, int) and 300 <= status < 400:
            response.close()
            raise ValueError("AI server redirects are not permitted")

        response.raise_for_status()

        return consume_chat_stream(
            response.iter_lines(chunk_size=64),
            on_chunk,
            cancel_event
        )
