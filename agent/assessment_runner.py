
import json

from pathlib import Path
from time import perf_counter

from config.assessment_context import create_assessment_context
from config.target_validator import validate_scope
from tools.assessment_logger import log_assessment_event
from tools.activity_logger import log_event
from tools.network_scanner import scan_localhost
from tools.report_generator import save_report
from agent.pentest_agent import analyze_scan


def critical_audit(writer, *args, **kwargs):
    """Require an explicit successful audit result."""

    try:
        return writer(*args, **kwargs) is True

    except Exception:
        return False


def run_assessment(*, mode="general"):

    """Run a manually approved authorized assessment."""

    try:

        context = (
            create_assessment_context()
            if mode == "general"
            else create_assessment_context(mode=mode)
        )

        valid, reason = validate_scope(context.target)

        if not valid:
            raise PermissionError(reason)

    except (OSError, ValueError, PermissionError) as error:

        log_event(
            "scan_request_blocked",
            "authorization",
            level="WARNING",
            details={
                "reason": "Invalid assessment configuration",
                "error_type": type(error).__name__
            }
        )

        print(f"Assessment rejected: {error}")

        return "rejected"

    def record(event, component, level="INFO", details=None):

        return log_assessment_event(
            context,
            event,
            component,
            level=level,
            details=details
        )

    print("\nASSESSMENT AUTHORIZATION")
    print("Proposed action: Nmap service discovery")
    print(f"Assessment ID: {context.assessment_id}")
    print(f"Authorized target: {context.target}")

    print("Assessment mode:", mode)

    if mode == "profile_targeted":
        print("Profile:", context.profile_name)
        print("Targeted TCP ports:", context.targeted_ports)
    print(f"Requested model: {context.model}")
    print(f"Scanner timeout: {context.scanner_timeout}s")

    if not critical_audit(
        record,
        "scan_authorization_requested",
        "authorization"
    ):
        print("Scan blocked: audit failure")
        return "rejected"

    try:

        approval = input("Approve scan? [y/N]: ")

    except (KeyboardInterrupt, EOFError):

        approval = ""

    if approval.strip().lower() != "y":

        record(
            "scan_authorization_denied",
            "authorization"
        )

        print("Scan cancelled.")

        return "cancelled"

    if not critical_audit(
        record,
        "scan_authorization_granted",
        "authorization"
    ):
        print("Scan blocked: audit failure")
        return "rejected"

    assessment_started = perf_counter()
    stage_started = assessment_started

    stage = "Network scanner"
    analysis_failed = False

    try:

        if not critical_audit(
            record,
            "assessment_started",
            "assessment"
        ):
            print("Scan blocked: audit failure")
            return "rejected"

        print(f"\nScanning {context.target}...")

        if not critical_audit(
            record,
            "scan_started",
            "scanner"
        ):
            print("Scan blocked: audit failure")
            return "rejected"

        findings = scan_localhost(context)

        record(
            "scan_completed",
            "scanner",
            details={
                "open_port_count": len(findings),
                "duration_seconds": round(
                    perf_counter() - stage_started, 3
                )
            }
        )

        print("\nSCAN EVIDENCE")
        print(json.dumps(findings, indent=2))

        stage = "AI analysis"
        stage_started = perf_counter()

        record(
            "analysis_started",
            "ai"
        )

        print(f"\nWaiting for {context.model} analysis...")

        try:

            analysis = analyze_scan(
                findings,
                context
            )

            if not isinstance(analysis, str):
                raise ValueError("Invalid AI response")

            if not analysis.strip():
                raise ValueError("Empty AI response")

            record(
                "analysis_completed",
                "ai",
                details={
                    "verified": False,
                    "duration_seconds": round(
                        perf_counter() - stage_started, 3
                    )
                }
            )

        except Exception as error:

            analysis_failed = True

            record(
                "analysis_failed",
                "ai",
                level="ERROR",
                details={
                    "error_type": type(error).__name__,
                    "duration_seconds": round(
                        perf_counter() - stage_started, 3
                    )
                }
            )

            analysis = (
                "AI ANALYSIS UNAVAILABLE\n\n"
                f"Error type: {type(error).__name__}\n"
                "Scan evidence retained.\n"
                "Assessment is incomplete.\n"
                "No vulnerabilities have been confirmed."
            )

        print("\nAI SECURITY ASSESSMENT (UNVERIFIED)")
        print(analysis)

        stage = "Report generation"
        stage_started = perf_counter()

        record(
            "report_generation_started",
            "reports"
        )

        json_file, markdown_file = save_report(
            findings,
            analysis,
            context
        )

        record(
            "reports_saved",
            "reports",
            details={
                "json_file": Path(json_file).name,
                "markdown_file": Path(markdown_file).name,
                "analysis_failed": analysis_failed,
                "duration_seconds": round(
                    perf_counter() - stage_started, 3
                )
            }
        )

        status = (
            "Complete with limitations"
            if analysis_failed
            else "Assessment complete"
        )

        record(
            "assessment_completed",
            "assessment",
            level="WARNING" if analysis_failed else "INFO",
            details={
                "status": status,
                "duration_seconds": round(
                    perf_counter() - assessment_started, 3
                )
            }
        )

        print(f"\n{status}")

        return "limited" if analysis_failed else "complete"

    except (Exception, KeyboardInterrupt) as error:

        record(
            "assessment_failed",
            "assessment",
            level="ERROR",
            details={
                "stage": stage,
                "error_type": type(error).__name__,
                "stage_duration_seconds": round(
                    perf_counter() - stage_started, 3
                ),
                "total_duration_seconds": round(
                    perf_counter() - assessment_started, 3
                )
            }
        )

        print(
            f"\nAssessment failed: {stage} "
            f"({type(error).__name__})"
        )

        return "failed"
	
