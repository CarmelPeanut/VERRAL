"""Audited offline packet exploration."""

from uuid import uuid4

from tools.activity_logger import log_event
from tools.packet_explorer import explore_capture


def audit(event, operation_id, details=None, level="INFO"):
    metadata = {
        "operation_id": operation_id,
        "analysis_type": "offline_packet_exploration"
    }

    if details:
        metadata.update(details)

    try:
        return log_event(
            event,
            "packet_explorer",
            level=level,
            details=metadata
        ) is True

    except Exception:
        return False


def require_audit(event, operation_id, details=None):
    if not audit(event, operation_id, details):
        raise RuntimeError("Required packet exploration audit failed")


def run_packet_exploration(filename, *, authorized=False):
    operation_id = str(uuid4())

    if authorized is not True:
        audit(
            "packet_exploration_denied",
            operation_id,
            level="WARNING"
        )
        raise PermissionError("Capture authorization required")

    require_audit(
        "packet_exploration_authorized",
        operation_id
    )

    try:
        result = explore_capture(
            filename,
            authorized=True
        )

        require_audit(
            "packet_exploration_completed",
            operation_id,
            {
                "capture_sha256": result["capture_sha256"],
                "packet_count": result["packet_count"],
                "truncated": result["truncated"]
            }
        )

    except Exception as error:
        audit(
            "packet_exploration_failed",
            operation_id,
            {"error_type": type(error).__name__},
            level="ERROR"
        )
        raise

    return {
        **result,
        "operation_id": operation_id
    }
