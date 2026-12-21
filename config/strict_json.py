"""JSON parsing with duplicate object key rejection."""

import json


class DuplicateJSONKeyError(ValueError):
    """Raised when a JSON object contains duplicate keys."""


def reject_duplicate_keys(pairs):
    """Construct a dictionary without accepting duplicate keys."""

    result = {}

    for key, value in pairs:

        if key in result:

            raise DuplicateJSONKeyError(
                f"Duplicate JSON key: {key!r}"
            )

        result[key] = value

    return result


def load_strict_json(handle):
    """Read JSON while rejecting duplicate object keys."""

    return json.load(
        handle,
        object_pairs_hook=reject_duplicate_keys
    )


def loads_strict_json(content):
    """Parse JSON text while rejecting duplicate object keys."""

    return json.loads(
        content,
        object_pairs_hook=reject_duplicate_keys
    )
