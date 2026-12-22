"""Supervised live packet evidence collection."""

import os
import shutil
import stat
import subprocess

from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from config.settings_manager import load_settings_strict
from config.authorization_manager import is_authorized
from config.lab_policy import load_lab_policy
from config.lab_route import require_lab_route
from tools.local_interfaces import discover_local_interfaces
from tools.capture_endpoints import (
    CaptureEndpoints,
    validate_capture_endpoints
)
from tools.activity_logger import log_event
from tools.packet_analyzer import analyze_capture, MAX_FILE_BYTES


CAPTURE_DIR = (
    Path.home()
    / ".local/share/ai-pentester/captures"
)

MAX_DURATION = 120
MAX_PACKETS = 500
MAX_PACKET_LIMIT = 2000
MAX_CAPTURE_KB = 8192


def validate_request(
    port, protocol, duration, *, packet_limit=MAX_PACKETS
):

    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("Invalid capture port")

    if protocol not in ("tcp", "udp"):
        raise ValueError("Invalid capture protocol")

    if type(duration) is not int or not 1 <= duration <= MAX_DURATION:
        raise ValueError("Capture duration must be 1–120 seconds")

    if (
        type(packet_limit) is not int
        or not 1 <= packet_limit <= MAX_PACKET_LIMIT
    ):
        raise ValueError("Packet limit must be 1–2000")

    return {
        "target": "127.0.0.1",
        "interface": "lo",
        "port": port,
        "protocol": protocol,
        "duration": duration,
        "packet_limit": packet_limit,
    }


def require_current_authorization():

    settings = load_settings_strict()

    if (
        settings["security"]["authorized_target"]
        != "127.0.0.1"
    ):
        raise PermissionError(
            "Live capture currently requires localhost scope"
        )

    if is_authorized("127.0.0.1") is not True:
        raise PermissionError("Localhost authorization required")


def audit(event, operation_id, details=None, level="INFO"):

    metadata = {"operation_id": operation_id}

    if details:
        metadata.update(details)

    try:
        return log_event(
            event,
            "live_capture",
            level=level,
            details=metadata,
        ) is True

    except Exception:
        return False


def require_audit(event, operation_id, details=None):

    if not audit(event, operation_id, details):
        raise RuntimeError("Required capture audit failed")


def prepare_capture_directory():

    CAPTURE_DIR.mkdir(
        parents=True,
        mode=0o700,
        exist_ok=True,
    )

    information = CAPTURE_DIR.lstat()

    if (
        not stat.S_ISDIR(information.st_mode)
        or information.st_uid != os.geteuid()
        or information.st_mode & 0o077
    ):
        raise PermissionError(
            "Capture directory must be private"
        )


def require_endpoint_authorization(endpoints):

    if type(endpoints) is not CaptureEndpoints:
        raise ValueError("Invalid capture endpoints")

    load_settings_strict()

    result = validate_capture_endpoints(
        endpoints.interface,
        endpoints.local_address,
        endpoints.peer_address,
        inventory=discover_local_interfaces(),
        policy=load_lab_policy(),
        authorization=is_authorized
    )

    if result.local_address != "127.0.0.1":
        require_lab_route(result.peer_address)

    return result


def build_capture_filter(scope):

    local = scope["target"]
    peer = scope.get("peer_address", local)
    protocol = scope["protocol"]
    port = scope["port"]

    if local == peer:

        return (
            f"ip and src host {local} "
            f"and dst host {local} "
            f"and {protocol} port {port}"
        )

    return (
        f"ip and ((src host {local} and dst host {peer}) "
        f"or (src host {peer} and dst host {local})) "
        f"and {protocol} port {port}"
    )


def verify_capture_scope(evidence, scope):

    if (
        evidence["packet_count"] > scope.get("packet_limit", MAX_PACKETS)
        or evidence.get("truncated") is True
    ):
        raise ValueError("Capture packet limit exceeded")

    protocol = scope["protocol"]

    local = scope.get("target", "127.0.0.1")
    peer = scope.get("peer_address", local)

    allowed_pairs = (
        (local, peer),
        (peer, local)
    )

    other = "udp" if protocol == "tcp" else "tcp"

    for packet in evidence["packets"]:

        if (
            (
                packet["ipv4_source"],
                packet["ipv4_destination"]
            ) not in allowed_pairs
            or packet["ipv6_source"] is not None
            or packet["ipv6_destination"] is not None
        ):
            raise PermissionError("Unexpected capture address")

        if (
            packet[f"{other}_source_port"] is not None
            or packet[f"{other}_destination_port"] is not None
        ):
            raise PermissionError("Unexpected transport protocol")

        ports = (
            packet[f"{protocol}_source_port"],
            packet[f"{protocol}_destination_port"],
        )

        if None in ports or scope["port"] not in ports:
            raise PermissionError("Unexpected capture port")


def capture_packets(
    *,
    port,
    protocol,
    duration=5,
    packet_limit=MAX_PACKETS,
    endpoints=None,
    authorized=False,
):

    operation_id = str(uuid4())

    if authorized is not True:

        audit(
            "live_capture_denied",
            operation_id,
            level="WARNING",
        )

        raise PermissionError(
            "Explicit live capture approval required"
        )

    scope = validate_request(
        port, protocol, duration,
        packet_limit=packet_limit
    )

    if endpoints is None:

        require_current_authorization()

    else:

        approved = require_endpoint_authorization(endpoints)

        scope.update({
            "target": approved.local_address,
            "interface": approved.interface,
            "peer_address": approved.peer_address
        })

    require_audit(
        "live_capture_authorized",
        operation_id,
        scope,
    )

    try:
        prepare_capture_directory()

        executable = shutil.which("tshark")

        if executable is None:
            raise RuntimeError("TShark is unavailable")

        destination = CAPTURE_DIR / (
            f"capture_{operation_id}.pcap"
        )

        with TemporaryDirectory(
            prefix=".capture-",
            dir=CAPTURE_DIR,
        ) as directory:

            temporary = Path(directory) / "evidence.pcap"

            capture_filter = build_capture_filter(scope)
            if endpoints is not None:
                require_endpoint_authorization(endpoints)

            command = [
                executable,
                "-n",
                "-i", scope["interface"],
                "-p",
                "-f", capture_filter,
                "-a", f"duration:{duration}",
                "-a", f"filesize:{MAX_CAPTURE_KB}",
                "-c", str(scope["packet_limit"]),
                "-s", "0",
                "-F", "pcap",
                "-w", str(temporary),
            ]

            try:
                result = subprocess.run(
                    command,
                    capture_output=True,
                    timeout=duration + 10,
                    check=False,
                )

            except subprocess.TimeoutExpired as error:
                raise RuntimeError(
                    "Live capture timed out"
                ) from error

            if result.returncode != 0:
                raise RuntimeError(
                    "Capture failed; check TShark permissions"
                )

            if (
                temporary.is_symlink()
                or not temporary.is_file()
            ):
                raise ValueError("Capture file missing")

            temporary.chmod(0o600)

            if temporary.stat().st_size > MAX_FILE_BYTES:
                raise ValueError("Capture exceeds evidence limit")

            evidence = analyze_capture(
                temporary,
                authorized=True,
            )

            verify_capture_scope(evidence, scope)

            if endpoints is None:
                require_current_authorization()
            else:
                require_endpoint_authorization(endpoints)

            details = {
                **scope,
                "capture_sha256": evidence["capture_sha256"],
                "packet_count": evidence["packet_count"],
                "capture_size": evidence["capture_size"],
            }

            require_audit(
                "live_capture_validated",
                operation_id,
                details,
            )

            os.link(temporary, destination)

    except Exception as error:

        audit(
            "live_capture_failed",
            operation_id,
            {"error_type": type(error).__name__},
            level="ERROR",
        )

        raise

    completion_audited = audit(
        "live_capture_saved",
        operation_id,
        {
            **details,
            "capture_file": destination.name,
        },
    )

    return {
        "operation_id": operation_id,
        "capture_path": str(destination),
        "scope": scope,
        "capture_sha256": evidence["capture_sha256"],
        "packet_count": evidence["packet_count"],
        "capture_size": evidence["capture_size"],
        "raw_packet_data_preserved": True,
        "completion_audited": completion_audited,
    }
