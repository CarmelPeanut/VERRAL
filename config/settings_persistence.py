
from copy import deepcopy

from config.settings_manager import (
    load_settings_strict as load_settings,
    save_settings,
    require_valid_settings,
    settings_transaction
)

from config.settings_collector import (
    EDITABLE_FIELDS,
    OPTIONAL_EDITABLE_FIELDS
)


def persist_configuration(
    original,
    candidate,
    *,
    scanning=False,
    chat_busy=False,
    load_error=None
):
    """Persist a validated configuration draft."""

    if type(scanning) is not bool:
        raise ValueError("Invalid scanner state")

    if type(chat_busy) is not bool:
        raise ValueError("Invalid AI processing state")

    if scanning:
        raise RuntimeError(
            "Cannot save during an active assessment"
        )

    if chat_busy:
        raise RuntimeError(
            "Cannot save during AI processing"
        )

    if load_error is not None:
        raise RuntimeError(
            "Cannot save after a configuration loading failure"
        )

    require_valid_settings(original)
    require_valid_settings(candidate)

    for section in original:

        if section == "version":

            if candidate[section] != original[section]:
                raise PermissionError(
                    "Configuration version is protected"
                )

            continue

        for key in original[section]:

            if (
                (section, key) in EDITABLE_FIELDS
                or (section, key) in OPTIONAL_EDITABLE_FIELDS
            ):
                continue

            if candidate[section][key] != original[section][key]:

                raise PermissionError(
                    f"Protected field modified: {section}.{key}"
                )

    with settings_transaction():
        current = load_settings()

        if current != original:

            raise RuntimeError(
                "Saved configuration changed externally. "
                "Reload settings before saving."
            )

        result = deepcopy(candidate)

        if current == candidate:

            return result, False

        save_settings(result)

        return result, True
