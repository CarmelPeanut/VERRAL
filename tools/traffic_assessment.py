"""Audited offline traffic assessments."""

import json
from config.app_info import application_info
import os

from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from tools.activity_logger import log_event
from tools.packet_analyzer import analyze_capture
from tools.traffic_summary import summarize_capture


REPORT_DIR = Path(__file__).resolve().parents[1] / "reports"


def audit(event, operation_id, details=None, level="INFO"):
    metadata = {
        "operation_id": operation_id,
        "analysis_type": "offline_packet_metadata",
    }

    if details:
        metadata.update(details)

    try:
        return log_event(
            event,
            "traffic_analysis",
            level=level,
            details=metadata,
        ) is True

    except Exception:
        return False


def require_audit(event, operation_id, details=None):
    if not audit(event, operation_id, details):
        raise RuntimeError("Required traffic audit failed")


def save_traffic_report(operation_id, summary):
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    destination = REPORT_DIR / (
        f"traffic_{operation_id}.json"
    )

    report = {
        "report_type": "blue_team_traffic_assessment",
        "operation_id": operation_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "summary": summary,
        "confirmed_vulnerabilities": [],
    }

    temporary = None

    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=REPORT_DIR,
            prefix="traffic_",
            suffix=".tmp",
            delete=False,
        ) as handle:

            temporary = Path(handle.name)

            json.dump(
                dict(report, application=application_info()),
                handle,
                indent=4,
                allow_nan=False,
            )

            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())

        os.link(temporary, destination)

    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

    return destination


def run_offline_assessment(
    filename, *, authorized=False, expected_sha256=None
):
    operation_id = str(uuid4())

    if authorized is not True:
        audit(
            "traffic_analysis_denied",
            operation_id,
            level="WARNING",
        )

        raise PermissionError(
            "Explicit capture analysis permission required"
        )

    require_audit(
        "traffic_analysis_authorized",
        operation_id,
    )

    try:
        evidence = analyze_capture(
            filename,
            authorized=True,
        )

        summary = summarize_capture(evidence)

        if (
            expected_sha256 is not None
            and summary["capture_sha256"] != expected_sha256
        ):
            raise ValueError(
                "Capture checksum differs from collected evidence"
            )

        metadata = {
            "capture_sha256": summary["capture_sha256"],
            "packet_count": summary["packet_count"],
            "truncated": summary["truncated"],
        }

        require_audit(
            "traffic_evidence_processed",
            operation_id,
            metadata,
        )

        report_path = save_traffic_report(
            operation_id,
            summary,
        )

    except Exception as error:
        audit(
            "traffic_analysis_failed",
            operation_id,
            {"error_type": type(error).__name__},
            level="ERROR",
        )

        raise

    completion_audited = audit(
        "traffic_report_created",
        operation_id,
        {
            **metadata,
            "report": report_path.name,
        },
    )

    return {
        "operation_id": operation_id,
        "summary": summary,
        "report_path": str(report_path),
        "completion_audited": completion_audited,
    }
