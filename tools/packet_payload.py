"""Inspect payload evidence from a selected offline capture."""

import hashlib
import re
import shutil
import subprocess

from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from tools.packet_analyzer import MAX_PACKETS, TIMEOUT
from tools.packet_explorer import read_evidence
from tools.packet_exploration import require_audit


MAX_PREVIEW_BYTES = 1024

PAYLOAD_FIELDS = (
    "tcp.payload",
    "udp.payload",
    "data.data"
)


def validate_packet_number(number):
    if type(number) is not int or not 1 <= number <= MAX_PACKETS:
        raise ValueError("Invalid packet number")


def parse_payload_output(output, number):
    validate_packet_number(number)

    rows = output.splitlines()

    if not rows:
        raise ValueError("Requested packet not found")

    if len(rows) != 1:
        raise ValueError("Unexpected packet output")

    fields = rows[0].split("\t")

    if len(fields) != 4 or fields[0] != str(number):
        raise ValueError("Packet number mismatch")

    payloads = []

    for name, value in zip(PAYLOAD_FIELDS, fields[1:]):
        if not value:
            continue

        if not re.fullmatch(
            r"[0-9a-fA-F]{2}(?::?[0-9a-fA-F]{2})*",
            value
        ):
            raise ValueError("Invalid hexadecimal payload")

        raw = bytes.fromhex(value.replace(":", ""))

        preview = raw[:MAX_PREVIEW_BYTES]

        payloads.append({
            "field": name,
            "total_bytes": len(raw),
            "preview_bytes": len(preview),
            "preview_hex": preview.hex(),
            "truncated": len(raw) > len(preview)
        })

    return payloads


def inspect_packet_payload(
    filename,
    number,
    *,
    authorized=False,
    expected_sha256=None
):
    if authorized is not True:
        raise PermissionError("Explicit packet inspection required")

    validate_packet_number(number)

    path, content = read_evidence(filename)
    checksum = hashlib.sha256(content).hexdigest()

    if expected_sha256 is not None and expected_sha256 != checksum:
        raise ValueError("Capture evidence checksum mismatch")

    executable = shutil.which("tshark")

    if executable is None:
        raise RuntimeError("TShark is unavailable")

    operation_id = str(uuid4())

    metadata = {
        "capture_sha256": checksum,
        "packet_number": number
    }

    require_audit(
        "packet_payload_inspection_requested",
        operation_id,
        metadata
    )

    with TemporaryDirectory(prefix="verral-payload-") as directory:
        snapshot = Path(directory) / ("evidence" + path.suffix.lower())
        snapshot.write_bytes(content)

        command = [
            executable,
            "-n",
            "-r", str(snapshot),
            "-c", str(number),
            "-Y", f"frame.number == {number}",
            "-T", "fields",
            "-E", "header=n",
            "-E", "separator=/t",
            "-E", "occurrence=f",
            "-E", "quote=n",
            "-e", "frame.number"
        ]

        for field in PAYLOAD_FIELDS:
            command.extend(["-e", field])

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
            check=False
        )

        if result.returncode != 0:
            raise RuntimeError("TShark payload inspection failed")

        payloads = parse_payload_output(result.stdout, number)

    require_audit(
        "packet_payload_inspection_completed",
        operation_id,
        {
            **metadata,
            "preview_bytes": sum(
                item["preview_bytes"] for item in payloads
            )
        }
    )

    return {
        "operation_id": operation_id,
        "capture_name": path.name,
        "capture_sha256": checksum,
        "packet_number": number,
        "payloads": payloads
    }
