"""Independent validation for structured audit records."""

import json
import math
import re

from datetime import datetime, timedelta


ALLOWED_LEVELS = frozenset({
    "INFO",
    "WARNING",
    "ERROR"
})

REQUIRED_FIELDS = frozenset({
    "timestamp",
    "level",
    "component",
    "event",
    "details"
})

MAX_IDENTIFIER_LENGTH = 100
MAX_NESTING_DEPTH = 32

IDENTIFIER_PATTERN = re.compile(
    r"[a-zA-Z][a-zA-Z0-9_]*"
)


class AuditValidationError(ValueError):
    """Raised when an audit record is invalid."""


def validate_identifier(value, field):

    if type(value) is not str:
        raise AuditValidationError(
            f"{field} must be a string"
        )

    if not 1 <= len(value) <= MAX_IDENTIFIER_LENGTH:
        raise AuditValidationError(
            f"Invalid {field} length"
        )

    if IDENTIFIER_PATTERN.fullmatch(value) is None:
        raise AuditValidationError(
            f"Invalid {field} identifier"
        )


def validate_level(level):

    if type(level) is not str:
        raise AuditValidationError(
            "Logging level must be a string"
        )

    if level not in ALLOWED_LEVELS:
        raise AuditValidationError(
            "Invalid logging level"
        )


def validate_timestamp(value):

    if type(value) is not str:
        raise AuditValidationError(
            "Timestamp must be a string"
        )

    try:
        timestamp = datetime.fromisoformat(value)

    except ValueError as error:
        raise AuditValidationError(
            "Invalid timestamp"
        ) from error

    if timestamp.utcoffset() != timedelta(0):
        raise AuditValidationError(
            "Timestamp must use UTC"
        )


def validate_json_value(
    value,
    depth=0,
    active=None
):

    if depth > MAX_NESTING_DEPTH:
        raise AuditValidationError(
            "Maximum audit nesting depth exceeded"
        )

    if active is None:
        active = set()

    value_type = type(value)

    if value is None:
        return

    if value_type in (str, bool, int):
        return

    if value_type is float:

        if not math.isfinite(value):
            raise AuditValidationError(
                "Non-finite numeric value"
            )

        return

    if value_type not in (dict, list):
        raise AuditValidationError(
            "Unsupported JSON value type"
        )

    identity = id(value)

    if identity in active:
        raise AuditValidationError(
            "Circular reference detected"
        )

    active.add(identity)

    try:

        if value_type is dict:

            for key, item in value.items():

                if type(key) is not str:
                    raise AuditValidationError(
                        "JSON keys must be strings"
                    )

                validate_json_value(
                    item,
                    depth + 1,
                    active
                )

        else:

            for item in value:

                validate_json_value(
                    item,
                    depth + 1,
                    active
                )

    finally:

        active.remove(identity)


def validate_details(details):

    if type(details) is not dict:
        raise AuditValidationError(
            "Event details must be a dictionary"
        )

    validate_json_value(details)


def validate_event(
    event,
    component,
    level,
    details
):

    validate_identifier(event, "event")
    validate_identifier(component, "component")
    validate_level(level)
    validate_details(details)


def validate_record(record):

    if type(record) is not dict:
        raise AuditValidationError(
            "Audit record must be a dictionary"
        )

    if record.keys() != REQUIRED_FIELDS:
        raise AuditValidationError(
            "Invalid audit record fields"
        )

    validate_timestamp(record["timestamp"])

    validate_event(
        record["event"],
        record["component"],
        record["level"],
        record["details"]
    )


def serialize_record(record):

    validate_record(record)

    try:

        return json.dumps(
            record,
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":")
        )

    except (
        TypeError,
        ValueError,
        OverflowError,
        RecursionError
    ) as error:

        raise AuditValidationError(
            "Audit serialization failed"
        ) from error
