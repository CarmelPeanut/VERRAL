"""Protected Settings page actions."""

from copy import deepcopy
from io import StringIO
from time import monotonic

import requests

from config.settings_manager import (
    get_default_settings,
    require_valid_settings,
    get_tags_url,
)

from config.settings_collector import EDITABLE_FIELDS
from config.strict_json import load_strict_json


MAX_RESPONSE_BYTES = 256 * 1024


def restore_editable_defaults(original):

    require_valid_settings(original)

    defaults = get_default_settings()
    draft = deepcopy(original)

    for section, key in EDITABLE_FIELDS:
        draft[section][key] = deepcopy(
            defaults[section][key]
        )

    draft["appearance"]["startup_view"] = (
        defaults["appearance"]["startup_view"]
    )

    require_valid_settings(draft)

    return draft


def check_ollama_connection(
    settings, *, authorized=False, include_models=False
):

    if authorized is not True:
        raise PermissionError(
            "Explicit connection test approval required"
        )

    require_valid_settings(settings)

    url = get_tags_url(settings)
    deadline = monotonic() + 5
    content = bytearray()

    try:
        with requests.Session() as session:

            session.trust_env = False

            with session.get(
                url,
                timeout=(2, 3),
                allow_redirects=False,
                stream=True,
            ) as response:

                if response.status_code != 200:
                    raise RuntimeError(
                        "Ollama connection test failed"
                    )

                for chunk in response.iter_content(4096):

                    if monotonic() > deadline:
                        raise RuntimeError(
                            "Connection test exceeded time limit"
                        )

                    content.extend(chunk)

                    if len(content) > MAX_RESPONSE_BYTES:
                        raise ValueError(
                            "Ollama response exceeds limit"
                        )

    except requests.RequestException as error:
        raise RuntimeError(
            "Unable to connect to Ollama"
        ) from error

    data = load_strict_json(
        StringIO(content.decode("utf-8"))
    )

    if not isinstance(data, dict):
        raise ValueError("Invalid Ollama response")

    models = data.get("models")

    if not isinstance(models, list):
        raise ValueError("Invalid model inventory")

    names = set()

    for entry in models:

        if not isinstance(entry, dict):
            raise ValueError("Invalid model entry")

        name = entry.get("name")

        if (
            not isinstance(name, str)
            or not name
            or len(name) > 200
            or any(character.isspace() for character in name)
        ):
            raise ValueError("Invalid model name")

        names.add(name)

    model = settings["ai"]["model"]

    result = {
        "reachable": True,
        "configured_model": model,
        "model_available": model in names,
        "model_count": len(names),
        "inference_requested": False,
    }

    if include_models:
        result["models"] = sorted(
            names, key=str.casefold
        )

    return result
