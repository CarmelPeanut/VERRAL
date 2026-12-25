"""Provider-independent AI configuration and Ollama adapter."""

from dataclasses import dataclass
from typing import Protocol

import requests

from agent.ollama_stream import stream_chat
from config.settings_manager import (
    load_settings_strict,
    require_valid_settings
)


@dataclass(frozen=True)
class GenerationOptions:
    temperature: float
    max_tokens: int
    timeout: tuple
    context_window: int | None = None


@dataclass(frozen=True)
class CompletionResult:
    text: str
    done_reason: str | None = None


@dataclass(frozen=True)
class AIConfiguration:
    provider: str
    endpoint: str
    model: str

    connection_timeout: int
    read_timeout: int
    selection_read_timeout: int

    chat_token_limit: int
    assessment_token_limit: int
    tool_selection_token_limit: int

    chat_temperature: float
    assessment_temperature: float
    selection_temperature: float
    hardware_profile: str = "balanced"

    @property
    def profile(self):
        from config.ai_profiles import get_profile
        return get_profile(self.hardware_profile)

    @classmethod
    def from_settings(cls, settings):
        require_valid_settings(settings)
        return cls(**settings["ai"])

    def options(self, task):
        timeout = (
            self.connection_timeout,
            self.read_timeout
        )

        if task == "chat":
            return GenerationOptions(
                self.chat_temperature,
                self.chat_token_limit,
                timeout,
                self.profile.context_window
            )

        if task == "tutor":
            return GenerationOptions(
                self.chat_temperature,
                min(4096, self.chat_token_limit * 3),
                timeout,
                self.profile.context_window
            )

        if task == "assessment":
            return GenerationOptions(
                self.assessment_temperature,
                self.assessment_token_limit,
                timeout
            )

        if task == "selection":
            return GenerationOptions(
                self.selection_temperature,
                self.tool_selection_token_limit,
                (
                    self.connection_timeout,
                    self.selection_read_timeout
                )
            )

        raise ValueError("Unknown AI task")


class AIProvider(Protocol):

    def complete(
        self, messages, task="chat", *, response_schema=None
    ):
        ...

    def stream(
        self, messages, on_chunk,
        task="chat", cancel_event=None
    ):
        ...

    def list_models(self):
        ...


class OllamaProvider:

    def __init__(self, configuration, *, post=None, get=None):
        if configuration.provider != "ollama":
            raise ValueError("Unsupported provider")

        self.configuration = configuration
        self.post = requests.post if post is None else post
        self.get = requests.get if get is None else get

    @property
    def chat_url(self):
        return (
            self.configuration.endpoint.rstrip("/")
            + "/api/chat"
        )

    @property
    def tags_url(self):
        return (
            self.configuration.endpoint.rstrip("/")
            + "/api/tags"
        )

    def payload(self, messages, task):
        options = self.configuration.options(task)

        return {
            "model": self.configuration.model,
            "messages": [
                {
                    "role": message["role"],
                    "content": message["content"]
                }
                for message in messages
            ],
            "options": {
                "temperature": options.temperature,
                "num_predict": options.max_tokens,
                **(
                    {"num_ctx": options.context_window}
                    if options.context_window is not None
                    else {}
                )
            }
        }

    def complete(
        self, messages, task="chat", *, response_schema=None
    ):
        options = self.configuration.options(task)

        payload = self.payload(messages, task)
        payload["stream"] = False

        if response_schema is not None:
            payload["format"] = response_schema

        response = self.post(
            self.chat_url,
            json=payload,
            allow_redirects=False,
            proxies={"no_proxy": "*"},
            timeout=options.timeout
        )

        status = getattr(response, "status_code", None)

        if isinstance(status, int) and 300 <= status < 400:
            response.close()
            raise ValueError("AI server redirects are not permitted")

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Invalid AI response")

        if data.get("error") or data.get("done") is False:
            raise ValueError("Incomplete AI response")

        message = data.get("message")

        if not isinstance(message, dict):
            raise ValueError("Missing AI message")

        text = message.get("content")

        if not isinstance(text, str) or not text.strip():
            raise ValueError("Empty AI response")

        reason = data.get("done_reason")

        if reason is not None and not isinstance(reason, str):
            raise ValueError("Invalid completion reason")

        return CompletionResult(text, reason)

    def stream(
        self, messages, on_chunk,
        task="chat", cancel_event=None
    ):
        options = self.configuration.options(task)

        return stream_chat(
            self.chat_url,
            self.payload(messages, task),
            on_chunk,
            cancel_event=cancel_event,
            timeout=options.timeout,
            post=self.post
        )

    def list_models(self):
        response = self.get(
            self.tags_url,
            allow_redirects=False,
            proxies={"no_proxy": "*"},
            timeout=(
                self.configuration.connection_timeout,
                10
            )
        )

        status = getattr(response, "status_code", None)

        if isinstance(status, int) and 300 <= status < 400:
            response.close()
            raise ValueError("AI server redirects are not permitted")

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Invalid model response")

        models = data.get("models")

        if not isinstance(models, list):
            raise ValueError("Invalid model list")

        names = set()

        for model in models:
            if not isinstance(model, dict):
                raise ValueError("Invalid model entry")

            name = model.get("name")

            if (
                not isinstance(name, str)
                or not name
                or len(name) > 200
                or any(character.isspace() for character in name)
            ):
                raise ValueError("Invalid model name")

            names.add(name)

        return sorted(names, key=str.casefold)


def create_provider(settings=None, *, post=None, get=None):
    if settings is None:
        settings = load_settings_strict()

    configuration = AIConfiguration.from_settings(settings)

    if configuration.provider == "ollama":
        return OllamaProvider(
            configuration, post=post, get=get
        )

    raise ValueError("Unsupported AI provider")


def configured_model_label():
    """Return the configured model without contacting the server."""
    try:
        return load_settings_strict()["ai"]["model"]
    except (OSError, ValueError, RuntimeError, KeyError, TypeError):
        return "Unavailable"
