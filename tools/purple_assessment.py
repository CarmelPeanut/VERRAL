"""Audited offline Purple Team evidence correlation."""

import hashlib
import json
from config.app_info import application_info
import os

from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from config.authorization_manager import is_authorized
from config.lab_scope import validate_lab_scope
from config.strict_json import load_strict_json
from tools.activity_logger import log_event
from tools.packet_analyzer import analyze_capture
from tools.evidence_correlation import correlate_evidence


REPORT_DIR = Path(__file__).resolve().parents[1] / "reports"
MAX_REPORT_BYTES = 2 * 1024 * 1024


def load_assessment_report(filename):

    path = Path(filename)

    if (
        path.suffix != ".json"
        or not path.name.startswith("assessment_")
    ):
        raise ValueError("Expected an Nmap assessment JSON report")

    if path.is_symlink() or not path.is_file():
        raise ValueError("Assessment must be a regular file")

    with path.open("rb") as handle:
        content = handle.read(MAX_REPORT_BYTES + 1)

    if len(content) > MAX_REPORT_BYTES:
        raise ValueError("Assessment report exceeds size limit")

    report = load_strict_json(
        StringIO(content.decode("utf-8"))
    )

    if not isinstance(report, dict):
        raise ValueError("Invalid assessment report")

    if report.get("scanner") != "Nmap":
        raise ValueError("Unsupported scanner report")

    target = report.get("authorized_target")

    valid, reason = validate_lab_scope(target)

    if not valid:
        raise PermissionError(reason)

    if is_authorized(target) is not True:
        raise PermissionError(
            "Assessment target is not currently authorized"
        )

    checksum = hashlib.sha256(content).hexdigest()

    return report, checksum


def audit(event, operation_id, details=None, level="INFO"):

    metadata = {
        "operation_id": operation_id,
        "analysis_type": "purple_team_evidence_correlation",
    }

    if details:
        metadata.update(details)

    try:
        return log_event(
            event,
            "purple_team",
            level=level,
            details=metadata,
        ) is True

    except Exception:
        return False


def require_audit(event, operation_id, details=None):

    if not audit(event, operation_id, details):
        raise RuntimeError("Required Purple Team audit failed")


def save_purple_report(operation_id, correlation):

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    destination = REPORT_DIR / (
        f"purple_{operation_id}.json"
    )

    report = {
        "report_type": "purple_team_assessment",
        "operation_id": operation_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "correlation": correlation,
        "confirmed_vulnerabilities": [],
    }

    temporary = None

    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=REPORT_DIR,
            prefix="purple_",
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


def run_purple_assessment(
    report_filename,
    capture_filename,
    *,
    authorized=False,
):

    operation_id = str(uuid4())

    if authorized is not True:
        audit(
            "purple_assessment_denied",
            operation_id,
            level="WARNING",
        )

        raise PermissionError(
            "Explicit evidence analysis permission required"
        )

    require_audit(
        "purple_assessment_authorized",
        operation_id,
    )

    try:
        report, report_hash = load_assessment_report(
            report_filename
        )

        evidence = analyze_capture(
            capture_filename,
            authorized=True,
        )

        correlation = correlate_evidence(
            report,
            evidence,
        )

        correlation["nmap_report_sha256"] = report_hash

        if is_authorized(correlation["target"]) is not True:
            raise PermissionError(
                "Target authorization is no longer valid"
            )

        metadata = {
            "target": correlation["target"],
            "nmap_report_sha256": report_hash,
            "capture_sha256": correlation["capture_sha256"],
            "matching_port_count": correlation[
                "matching_port_count"
            ],
        }

        require_audit(
            "purple_evidence_correlated",
            operation_id,
            metadata,
        )

        report_path = save_purple_report(
            operation_id,
            correlation,
        )

    except Exception as error:
        audit(
            "purple_assessment_failed",
            operation_id,
            {"error_type": type(error).__name__},
            level="ERROR",
        )

        raise

    completion_audited = audit(
        "purple_report_created",
        operation_id,
        {
            **metadata,
            "report": report_path.name,
        },
    )

    return {
        "operation_id": operation_id,
        "correlation": correlation,
        "report_path": str(report_path),
        "completion_audited": completion_audited,
    }
