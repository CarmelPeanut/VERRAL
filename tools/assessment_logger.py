
from config.assessment_context import AssessmentContext
from tools.activity_logger import log_event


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

    if context.target != "127.0.0.1":
        raise PermissionError(
            "Assessment logging remains restricted to localhost"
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
