
from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import uuid4

from config.settings_manager import (
    load_settings_strict as load_settings,
    require_valid_settings
)

from config.authorization_manager import is_authorized
from config.target_validator import validate_scope


@dataclass(frozen=True, slots=True)
class AssessmentContext:

    assessment_id: str
    target: str
    model: str
    scanner_timeout: int
    started_at: str


def create_assessment_context(settings=None):
    """Capture validated assessment configuration."""

    if settings is None:
        settings = load_settings()

    require_valid_settings(settings)

    target = settings["security"]["authorized_target"]

    valid, reason = validate_scope(target)

    if not valid:
        raise PermissionError(reason)

    if not is_authorized(target):
        raise PermissionError(
            "Target is not authorized"
        )

    return AssessmentContext(
        assessment_id=str(uuid4()),
        target=target,
        model=settings["ai"]["model"],
        scanner_timeout=settings["scanner"]["timeout"],
        started_at=datetime.now(
            timezone.utc
        ).isoformat()
    )
