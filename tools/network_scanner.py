import subprocess
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from config.settings_manager import load_settings_strict as load_settings
from config.assessment_context import AssessmentContext
from config.assessment_context import assessment_scope_metadata
from config.authorization_manager import is_authorized
from config.target_validator import validate_scope
from config.lab_route import require_lab_route
import xml.etree.ElementTree as ET
from config.network_environment import NetworkEnvironment
from tools.scan_cancellation import run_cancellable


def scan_localhost(context=None, *, ports=None, cancel_event=None):
    """Run a validated single-target assessment."""

    if type(context) is AssessmentContext:
        assessment_scope_metadata(context)

        if context.assessment_mode in (
            "profile_targeted", "operator_targeted"
        ):
            if ports is not None and ports != context.targeted_ports:
                raise ValueError(
                    "Ports differ from approved assessment context"
                )

            ports = context.targeted_ports

    if ports is not None:
        if (
            type(ports) is not tuple
            or not ports
            or len(ports) > 256
            or any(
                type(port) is not int
                or not 1 <= port <= 65535
                for port in ports
            )
            or len(set(ports)) != len(ports)
        ):
            raise ValueError("Invalid targeted TCP ports")

        if context is None:
            raise PermissionError(
                "Targeted assessments require an assessment context"
            )

    environment = None

    settings = load_settings()

    if context is None:

        target = settings["security"]["authorized_target"]
        timeout = settings["scanner"]["timeout"]

    else:

        if type(context) is not AssessmentContext:
            raise TypeError("Invalid assessment context")

        target = context.target
        timeout = context.scanner_timeout

        if target != settings["security"]["authorized_target"]:
            raise PermissionError(
                "Assessment target no longer matches settings"
            )

        if type(timeout) is not int or not 10 <= timeout <= 600:
            raise ValueError("Invalid assessment scanner timeout")

    if context is None and target != "127.0.0.1":
        raise PermissionError(
            "Laboratory assessments require an assessment context"
        )

    valid, reason = validate_scope(target)

    if not valid:
        raise PermissionError(reason)

    if not is_authorized(target):
        raise PermissionError(
            "Target is not enabled in the authorization registry"
        )

    if target != "127.0.0.1":

        environment = require_lab_route(target)

        if not is_authorized(target):
            raise PermissionError(
                "Target authorization was revoked"
            )

    command = [
        "nmap",
        "-sV",
        "-oX",
        "-",
        target
    ]

    routed = (
        type(environment) is NetworkEnvironment
        and environment.mode == "routed"
    )

    if routed:
        command.insert(1, "-Pn")

    if ports is not None:
        command[-1:-1] = [
            "-p",
            ",".join(str(port) for port in ports)
        ]

    result = (subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=timeout
    ) if cancel_event is None else run_cancellable(command, timeout, cancel_event))

    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    root = ET.fromstring(result.stdout)
    if routed:
        hosts = root.findall(".//host")

        if not any(
            host.find("status") is not None
            and host.find("status").get("state") == "up"
            for host in hosts
        ):
            raise RuntimeError(
                "Routed assessment returned no host record"
            )

    findings = []

    for port in root.findall(".//port"):
        state = port.find("state")
        service = port.find("service")

        if state is None or state.get("state") != "open":
            continue

        details = service.attrib if service is not None else {}

        findings.append({
            "target": target,
            "port": int(port.get("portid")),
            "protocol": port.get("protocol"),
            "state": state.get("state"),
            "service": details.get("name", "unknown"),
            "product": details.get("product", "unknown"),
            "software_version": details.get("version", "unknown"),
            "extra_info": details.get("extrainfo", ""),
            "detection_method": details.get("method", "unknown"),
            "confidence": details.get("conf", "unknown")
        })

    return findings


if __name__ == "__main__":
    print("Standalone scanner execution is disabled.")
    print("Use an approved assessment entry point.")
    print("From the project directory, run:")
    print("python -m agent.pentest_agent")
    raise SystemExit(1)
