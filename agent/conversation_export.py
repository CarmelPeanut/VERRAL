"""Export one AI workspace to a private local JSON file."""

import json
import os

from datetime import datetime, timezone
from pathlib import Path

from agent.conversation_store import MODES


def export_conversation(store, mode, filename):
    if mode not in MODES:
        raise ValueError("Unknown AI workspace")

    from agent.conversation_store import LOCAL_EVIDENCE_PLACEHOLDER

    messages = [
        dict(message, content=LOCAL_EVIDENCE_PLACEHOLDER)
        if message.get("local_only") is True
        else message
        for message in store.load(mode)
    ]

    if not messages:
        raise ValueError("No saved conversation to export")

    destination = Path(filename)

    document = {
        "schema_version": 1,
        "application": "VERRAL",
        "workspace": mode,
        "exported_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "messages": messages
    }

    content = json.dumps(
        document,
        indent=2,
        ensure_ascii=False,
        allow_nan=False
    ) + "\n"

    fd = os.open(
        destination,
        os.O_WRONLY | os.O_CREAT |
        os.O_EXCL | os.O_NOFOLLOW,
        0o600
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())

    except BaseException:
        destination.unlink(missing_ok=True)
        raise

    return destination
