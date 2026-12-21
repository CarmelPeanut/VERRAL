"""Offline network packet metadata analysis."""

import hashlib
import shutil
import subprocess

from ipaddress import IPv4Address, IPv6Address
from pathlib import Path
from tempfile import TemporaryDirectory


MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_PACKETS = 5000
TIMEOUT = 30

FIELDS = (
    "frame.number",
    "frame.len",
    "ip.src",
    "ip.dst",
    "ipv6.src",
    "ipv6.dst",
    "tcp.srcport",
    "tcp.dstport",
    "udp.srcport",
    "udp.dstport",
)

CAPTURE_MAGIC = {
    bytes.fromhex("d4c3b2a1"),
    bytes.fromhex("a1b2c3d4"),
    bytes.fromhex("4d3cb2a1"),
    bytes.fromhex("a1b23c4d"),
    bytes.fromhex("0a0d0d0a"),
}


def parse_integer(value, minimum, maximum):
    number = int(value)

    if not minimum <= number <= maximum:
        raise ValueError("Invalid numeric packet field")

    return number


def parse_address(value, address_type):
    return str(address_type(value)) if value else None


def parse_port(value):
    return parse_integer(value, 0, 65535) if value else None


def parse_packets(output):
    packets = []

    for line in output.splitlines():
        if not line:
            continue

        values = line.split("\t")

        if len(values) != len(FIELDS):
            raise ValueError("Invalid TShark output")

        number = parse_integer(
            values[0], 1, MAX_PACKETS + 1
        )

        if number != len(packets) + 1:
            raise ValueError("Unexpected packet sequence")

        packets.append({
            "number": number,
            "length": parse_integer(
                values[1], 0, 4294967295
            ),
            "ipv4_source": parse_address(
                values[2], IPv4Address
            ),
            "ipv4_destination": parse_address(
                values[3], IPv4Address
            ),
            "ipv6_source": parse_address(
                values[4], IPv6Address
            ),
            "ipv6_destination": parse_address(
                values[5], IPv6Address
            ),
            "tcp_source_port": parse_port(values[6]),
            "tcp_destination_port": parse_port(values[7]),
            "udp_source_port": parse_port(values[8]),
            "udp_destination_port": parse_port(values[9]),
        })

    return packets


def analyze_capture(filename, *, authorized=False):
    """Analyze an explicitly authorized offline capture."""

    if authorized is not True:
        raise PermissionError(
            "Explicit capture analysis permission required"
        )

    path = Path(filename)

    if path.suffix.lower() not in (".pcap", ".pcapng"):
        raise ValueError("Unsupported capture extension")

    if path.is_symlink() or not path.is_file():
        raise ValueError("Capture must be a regular file")

    with path.open("rb") as handle:
        content = handle.read(MAX_FILE_BYTES + 1)

    if len(content) > MAX_FILE_BYTES:
        raise ValueError("Capture exceeds file size limit")

    if content[:4] not in CAPTURE_MAGIC:
        raise ValueError("Invalid capture file signature")

    executable = shutil.which("tshark")

    if executable is None:
        raise RuntimeError("TShark is not installed")

    checksum = hashlib.sha256(content).hexdigest()

    with TemporaryDirectory(
        prefix="packet-analysis-"
    ) as directory:

        snapshot = Path(directory) / (
            "evidence" + path.suffix.lower()
        )

        snapshot.write_bytes(content)

        command = [
            executable,
            "-n",
            "-r", str(snapshot),
            "-c", str(MAX_PACKETS + 1),
            "-T", "fields",
            "-E", "header=n",
            "-E", "separator=/t",
            "-E", "occurrence=f",
            "-E", "quote=n",
        ]

        for field in FIELDS:
            command.extend(["-e", field])

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=TIMEOUT,
                check=False,
            )
        except subprocess.TimeoutExpired as error:
            raise RuntimeError(
                "Packet analysis timed out"
            ) from error

        if result.returncode != 0:
            raise RuntimeError(
                "TShark could not analyze the capture"
            )

        packets = parse_packets(result.stdout)

    truncated = len(packets) > MAX_PACKETS
    packets = packets[:MAX_PACKETS]

    return {
        "analysis_type": "offline_packet_metadata",
        "capture_name": path.name,
        "capture_sha256": checksum,
        "capture_size": len(content),
        "packet_count": len(packets),
        "total_packet_bytes": sum(
            packet["length"] for packet in packets
        ),
        "truncated": truncated,
        "payload_extracted": False,
        "packets": packets,
    }
