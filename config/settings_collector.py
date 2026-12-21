
from copy import deepcopy

from config.settings_manager import require_valid_settings


EDITABLE_FIELDS = {
    ("ai", "model"): str,
    ("ai", "connection_timeout"): int,
    ("ai", "read_timeout"): int,
    ("ai", "selection_read_timeout"): int,
    ("ai", "chat_token_limit"): int,
    ("ai", "assessment_token_limit"): int,
    ("ai", "tool_selection_token_limit"): int,
    ("ai", "chat_temperature"): float,
    ("ai", "assessment_temperature"): float,
    ("ai", "selection_temperature"): float,
    ("scanner", "timeout"): int,
    ("appearance", "theme"): str
}


def collect_settings(original, values):
    """Build a validated configuration draft."""

    require_valid_settings(original)

    if not isinstance(values, dict):
        raise ValueError("Invalid draft values")

    if set(values) != set(EDITABLE_FIELDS):
        raise ValueError(
            "Missing or unexpected editable fields"
        )

    candidate = deepcopy(original)

    for field, converter in EDITABLE_FIELDS.items():

        section, key = field

        raw = values[field]

        if not isinstance(raw, str):
            raise ValueError(
                f"{key} must be supplied as text"
            )

        raw = raw.strip()

        if not raw:
            raise ValueError(
                f"{key} cannot be empty"
            )

        try:

            value = converter(raw)

        except (ValueError, TypeError, OverflowError):

            raise ValueError(
                f"Invalid value for {key}"
            ) from None

        candidate[section][key] = value

    require_valid_settings(candidate)

    return candidate
