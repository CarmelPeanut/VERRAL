
import json
from copy import deepcopy
from pathlib import Path

from config.configuration_lock import configuration_lock
from config.strict_json import load_strict_json


CONFIG_DIR = Path(__file__).resolve().parent
SETTINGS_FILE = CONFIG_DIR / "settings.json"

DEFAULT_SETTINGS = {
    "version": 1,

    "ai": {
        "provider": "ollama",
        "hardware_profile": "balanced",
        "endpoint": "http://192.168.56.1:11434",
        "model": "qwen2.5:3b",

        "connection_timeout": 10,
        "read_timeout": 300,
        "selection_read_timeout": 60,

        "chat_token_limit": 512,
        "assessment_token_limit": 1024,
        "tool_selection_token_limit": 64,

        "chat_temperature": 0.3,
        "assessment_temperature": 0.1,
        "selection_temperature": 0.0
    },

    "scanner": {
        "timeout": 120
    },

    "security": {
        "authorized_target": "127.0.0.1"
    },

    "appearance": {
        "theme": "dark",
        "color_scheme": "blue",
        "startup_view": "workspace"
    }
}


def get_default_settings():
    """Return an independent copy of the defaults."""

    return deepcopy(DEFAULT_SETTINGS)


def get_chat_url(settings):
    """Construct the Ollama chat API endpoint."""

    endpoint = settings["ai"]["endpoint"]

    return endpoint.rstrip("/") + "/api/chat"


def get_tags_url(settings):
    """Construct the Ollama model discovery endpoint."""

    endpoint = settings["ai"]["endpoint"]

    return endpoint.rstrip("/") + "/api/tags"




def require_valid_settings(settings):
    """Reject invalid configuration."""

    from config.settings_validator import validate_settings

    errors = validate_settings(settings)

    if errors:
        raise ValueError(
            "Invalid settings: " + "; ".join(errors)
        )

    return settings


def load_settings_strict():
    """Load existing settings without default fallback."""

    with SETTINGS_FILE.open(
        "r", encoding="utf-8"
    ) as handle:
        settings = load_strict_json(handle)

    require_valid_settings(settings)

    settings["ai"].setdefault("hardware_profile", "balanced")
    settings["appearance"].setdefault("startup_view", "workspace")
    return settings


def load_settings():
    """Load saved settings or return defaults."""

    if not SETTINGS_FILE.exists():
        return require_valid_settings(get_default_settings())

    with SETTINGS_FILE.open("r", encoding="utf-8") as file:
        settings = load_strict_json(file)

    require_valid_settings(settings)
    settings["ai"].setdefault("hardware_profile", "balanced")
    settings["appearance"].setdefault("startup_view", "workspace")
    return settings


def settings_transaction():
    """Return a lock for the active settings location."""

    SETTINGS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    return configuration_lock(
        SETTINGS_FILE.with_suffix(".lock")
    )


def save_settings(settings):
    """Save settings using atomic file replacement."""

    with settings_transaction():
        import os
        import tempfile

        require_valid_settings(settings)

        content = json.dumps(
            settings,
            indent=4,
            allow_nan=False
        ) + "\n"

        CONFIG_DIR.mkdir(parents=True, exist_ok=True)

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=CONFIG_DIR,
                prefix="settings_",
                suffix=".tmp",
                delete=False
            ) as file:

                temp_path = Path(file.name)
                file.write(content)
                file.flush()
                os.fsync(file.fileno())

            temp_path.replace(SETTINGS_FILE)

        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

        return SETTINGS_FILE


def initialize_settings():
    """Create the configuration file if it is missing."""

    with settings_transaction():
        if SETTINGS_FILE.exists():
            return load_settings()

        settings = get_default_settings()
        save_settings(settings)

        return settings


def restore_defaults():
    """Replace saved configuration with default values."""

    with settings_transaction():
        settings = get_default_settings()
        save_settings(settings)

        return settings


if __name__ == "__main__":

    settings = get_default_settings()

    print("Configuration manager initialized")

    print("\nDefault configuration:\n")

    print(json.dumps(settings, indent=4))

    print("\nConfiguration file location:")

    print(SETTINGS_FILE)

    print("\nOllama chat endpoint:")

    print(get_chat_url(settings))

    print("\nOllama model discovery endpoint:")

    print(get_tags_url(settings))
