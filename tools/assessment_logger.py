
from config.assessment_context import AssessmentContext
from config.assessment_context import assessment_scope_metadata
from tools.activity_logger import log_event
from config.target_validator import validate_target, validate_scope
from config.authorization_manager import is_authorized



def log_assessment_event(
    context,
    event,
    component,
    level="INFO",
    details=None
):
    """Record an event with consistent assessment attribution."""

    if type(context) is not AssessmentContext:
        raise TypeError("Invalid assessment context")

    authorization_current = None

    if context.target != "127.0.0.1":
        valid, reason = validate_target(context.target)

        if not valid:
            raise PermissionError(reason)

        try:
            eligible, reason = validate_scope(context.target)
            authorization_current = (
                eligible and is_authorized(context.target) is True
            )
        except (OSError, ValueError):
            authorization_current = False

        if (
            not authorization_current
            and event not in (
                "assessment_failed",
                "scan_authorization_denied"
            )
        ):
            raise PermissionError(
                "Remote assessment authorization unavailable"
            )

    if details is not None and not isinstance(details, dict):
        raise TypeError("Event details must be a dictionary")

    metadata = {
        "assessment_id": context.assessment_id,
        "target": context.target,
        "model": context.model,
        "started_at": context.started_at,
        "scanner_timeout": context.scanner_timeout
    }

    if authorization_current is not None:
        metadata["authorization_current"] = authorization_current

    scope = assessment_scope_metadata(context)

    if scope["assessment_mode"] in ("profile_targeted", "operator_targeted"):
        metadata.update(scope)

    event_details = dict(details or {})

    for key, value in metadata.items():

        if key in event_details and event_details[key] != value:
            raise ValueError(
                f"Conflicting assessment metadata: {key}"
            )

    event_details.update(metadata)

    return log_event(
        event,
        component,
        level=level,
        details=event_details
    )
