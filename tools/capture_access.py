"""Explicitly authorized local inspection of saved captures."""

import hashlib
from ipaddress import IPv4Address
import os
import shutil
import stat
import subprocess

from pathlib import Path
from uuid import UUID

from tools import live_capture


def validate_capture_file(result):

    identifier = str(UUID(result["operation_id"]))

    expected = live_capture.CAPTURE_DIR / (
        f"capture_{identifier}.pcap"
    )

    path = Path(result["capture_path"])

    if path != expected:
        raise PermissionError("Unexpected evidence path")

    information = path.lstat()

    if (
        not stat.S_ISREG(information.st_mode)
        or information.st_uid != os.geteuid()
        or information.st_mode & 0o077
    ):
        raise PermissionError("Unsafe capture file")

    with path.open("rb") as handle:
        content = handle.read(
            live_capture.MAX_FILE_BYTES + 1
        )

    if len(content) > live_capture.MAX_FILE_BYTES:
        raise ValueError("Evidence size limit exceeded")

    digest = hashlib.sha256(content).hexdigest()

    if digest != result["capture_sha256"]:
        raise ValueError("Evidence checksum mismatch")

    return path


def recorded_capture_scope(result):
    """Describe historical evidence without requiring a live route."""

    if "scope" not in result:
        return {"capture_scope_status": "not_recorded"}

    scope = result["scope"]

    if not isinstance(scope, dict):
        raise ValueError("Invalid recorded capture scope")

    interface = scope.get("interface")
    local = scope.get("target")
    peer = scope.get(
        "peer_address",
        local if local == "127.0.0.1" else None
    )

    if not isinstance(interface, str) or not interface.strip():
        raise ValueError("Invalid recorded interface")

    if not isinstance(local, str) or not isinstance(peer, str):
        raise ValueError("Invalid recorded endpoints")

    local = str(IPv4Address(local))
    peer = str(IPv4Address(peer))

    if "127.0.0.1" in (local, peer):
        if not (
            local == peer == "127.0.0.1"
            and interface == "lo"
        ):
            raise ValueError("Invalid recorded loopback scope")

    elif local == peer:
        raise ValueError("Invalid recorded peer")

    return {
        "capture_scope_status": "recorded",
        "capture_interface": interface,
        "capture_local_address": local,
        "capture_peer_address": peer
    }


def open_raw_capture(result, *, authorized=False):

    if authorized is not True:
        raise PermissionError(
            "Raw evidence access requires approval"
        )

    path = validate_capture_file(result)
    scope_details = recorded_capture_scope(result)

    executable = shutil.which("wireshark")

    if executable is None:
        raise RuntimeError("Wireshark GUI is unavailable")

    operation_id = result["operation_id"]

    details = {
        "capture_file": path.name,
        "capture_sha256": result["capture_sha256"],
        **scope_details,
    }

    live_capture.require_audit(
        "raw_capture_access_authorized",
        operation_id,
        details,
    )

    subprocess.Popen(
        [
            executable,
            "-n",
            "-r", str(path),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )

    return live_capture.audit(
        "raw_capture_viewer_started",
        operation_id,
        details,
    )
