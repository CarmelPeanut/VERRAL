"""Export selected packet findings with evidence attribution."""

import json
import os
import re

from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from config.app_info import application_info
from tools.packet_exploration import audit, require_audit
from tools.packet_explorer_stats import summarize_packets


REPORT_DIR = Path(__file__).resolve().parents[1] / "reports"


def export_packet_selection(
    result, selection, *, authorized=False, report_dir=None
):
    if authorized is not True:
        raise PermissionError("Explicit evidence export required")

    checksum = result["capture_sha256"]

    if not re.fullmatch(r"[0-9a-f]{64}", checksum):
        raise ValueError("Invalid capture checksum")

    available = {
        packet["number"]: packet
        for packet in result["packets"]
    }

    selected = set()

    for packet in selection:
        number = packet["number"]

        if number in selected:
            raise ValueError("Duplicate selected packet")

        if available.get(number) != packet:
            raise ValueError("Selection does not match loaded evidence")

        selected.add(number)

    if not selection:
        raise ValueError("No packets selected for export")

    operation_id = str(uuid4())

    metadata = {
        "capture_sha256": checksum,
        "selected_packet_count": len(selection)
    }

    require_audit(
        "packet_export_authorized",
        operation_id,
        metadata
    )

    temporary = None

    try:
        directory = (
            REPORT_DIR if report_dir is None else Path(report_dir)
        )

        directory.mkdir(parents=True, exist_ok=True)

        destination = directory / (
            f"packet_explorer_{operation_id}.json"
        )

        report = {
            "report_type": "blue_team_packet_exploration",
            "application": application_info(),
            "operation_id": operation_id,
            "source_operation_id": result["operation_id"],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "capture_name": result["capture_name"],
            "capture_sha256": checksum,
            "analyzed_packet_count": result["packet_count"],
            "capture_truncated": result["truncated"],
            "selected_packet_count": len(selection),
            "payload_included": False,
            "statistics": summarize_packets(selection),
            "packets": selection
        }

        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=directory,
            prefix=".packet_explorer_",
            suffix=".tmp",
            delete=False
        ) as handle:

            temporary = Path(handle.name)

            json.dump(
                report, handle,
                indent=2, allow_nan=False
            )

            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())

        os.link(temporary, destination)

    except Exception as error:
        audit(
            "packet_export_failed",
            operation_id,
            {"error_type": type(error).__name__},
            level="ERROR"
        )
        raise

    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

    completion = audit(
        "packet_export_completed",
        operation_id,
        {**metadata, "report": destination.name}
    )

    return {
        "report_path": str(destination),
        "completion_audited": completion
    }
