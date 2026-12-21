from datetime import datetime, timezone
from pathlib import Path

from tools.audit_lock import audit_transaction
from tools.audit_persistence import (
    append_record,
    validate_directory
)
from tools.audit_validator import (
    ALLOWED_LEVELS,
    serialize_record,
    validate_level
)

LOG_DIR = Path(__file__).resolve().parents[1] / "logs"
LOG_FILE = LOG_DIR / "activity.jsonl"



def log_event(event, component, level="INFO", details=None):

    validate_level(level)

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "component": component,
        "event": event,
        "details": details if details is not None else {}
    }

    try:

        serialized = serialize_record(record)

        LOG_DIR.mkdir(
            mode=0o700,
            parents=True,
            exist_ok=True
        )

        validate_directory(LOG_DIR)

        if LOG_FILE.parent.resolve() != LOG_DIR.resolve():
            raise ValueError("Audit directory mismatch")

        with audit_transaction(LOG_DIR):

            append_record(LOG_FILE, serialized)

        return True

    except (OSError, TypeError, ValueError) as error:

        print(f"[LOGGER ERROR] {error}", flush=True)

        return False


if __name__ == "__main__":

    success = log_event(
        event="logger_test",
        component="system",
        level="INFO",
        details={
            "status": "success",
            "message": "Activity logger initialized"
        }
    )

    if success:
        print(f"Test event saved to: {LOG_FILE}")
    else:
        print("Logging test failed.")
