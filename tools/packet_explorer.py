"""Interactive analysis of authorized offline packet evidence."""

import hashlib
import math
import os
import re
import shutil
import stat
import subprocess

from ipaddress import IPv4Address, IPv6Address
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.packet_analyzer import (
    MAX_FILE_BYTES,
    MAX_PACKETS,
    TIMEOUT,
    CAPTURE_MAGIC,
    parse_integer,
    parse_address,
    parse_port
)


FIELDS = (
    "frame.number",
    "frame.time_relative",
    "frame.len",
    "frame.protocols",
    "eth.src",
    "eth.dst",
    "ip.src",
    "ip.dst",
    "ipv6.src",
    "ipv6.dst",
    "tcp.srcport",
    "tcp.dstport",
    "udp.srcport",
    "udp.dstport"
)


def read_evidence(filename):
    path = Path(filename)

    if path.suffix.lower() not in (".pcap", ".pcapng"):
        raise ValueError("Unsupported capture extension")

    fd = os.open(
        path,
        os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    )

    with os.fdopen(fd, "rb") as handle:
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
            raise ValueError("Capture must be a regular file")

        content = handle.read(MAX_FILE_BYTES + 1)

    if len(content) > MAX_FILE_BYTES:
        raise ValueError("Capture exceeds file size limit")

    if content[:4] not in CAPTURE_MAGIC:
        raise ValueError("Invalid capture signature")

    return path, content


def parse_mac(value):
    if not value:
        return None

    if not re.fullmatch(
        r"(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}",
        value
    ):
        raise ValueError("Invalid MAC address")

    return value.lower()


def parse_explorer_rows(output):
    packets = []

    for line in output.splitlines():
        if not line:
            continue

        fields = line.split("\t")

        if len(fields) != len(FIELDS):
            raise ValueError("Invalid packet explorer output")

        number = parse_integer(
            fields[0], 1, MAX_PACKETS + 1
        )

        if number != len(packets) + 1:
            raise ValueError("Unexpected packet sequence")

        relative_time = float(fields[1])

        if not math.isfinite(relative_time):
            raise ValueError("Invalid packet timestamp")

        protocols = fields[3]

        if len(protocols) > 1024 or (
            protocols and not re.fullmatch(
                r"[A-Za-z0-9_.:-]+", protocols
            )
        ):
            raise ValueError("Invalid protocol stack")

        tcp_source = parse_port(fields[10])
        tcp_destination = parse_port(fields[11])
        udp_source = parse_port(fields[12])
        udp_destination = parse_port(fields[13])

        packets.append({
            "number": number,
            "time": relative_time,
            "length": parse_integer(fields[2], 0, 4294967295),
            "protocols": protocols.lower().split(":") if protocols else [],
            "mac_source": parse_mac(fields[4]),
            "mac_destination": parse_mac(fields[5]),
            "source": (
                parse_address(fields[6], IPv4Address)
                or parse_address(fields[8], IPv6Address)
            ),
            "destination": (
                parse_address(fields[7], IPv4Address)
                or parse_address(fields[9], IPv6Address)
            ),
            "tcp_source_port": tcp_source,
            "tcp_destination_port": tcp_destination,
            "udp_source_port": udp_source,
            "udp_destination_port": udp_destination
        })

    return packets


def explore_capture(filename, *, authorized=False):
    if authorized is not True:
        raise PermissionError("Explicit capture permission required")

    path, content = read_evidence(filename)

    executable = shutil.which("tshark")

    if executable is None:
        raise RuntimeError("TShark is unavailable")

    with TemporaryDirectory(prefix="packet-explorer-") as directory:
        snapshot = Path(directory) / ("evidence" + path.suffix.lower())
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
            "-E", "quote=n"
        ]

        for field in FIELDS:
            command.extend(["-e", field])

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=TIMEOUT,
                check=False
            )
        except subprocess.TimeoutExpired as error:
            raise RuntimeError("Packet exploration timed out") from error

        if result.returncode != 0:
            raise RuntimeError("TShark could not read the capture")

        packets = parse_explorer_rows(result.stdout)

    truncated = len(packets) > MAX_PACKETS
    packets = packets[:MAX_PACKETS]

    return {
        "capture_name": path.name,
        "capture_sha256": hashlib.sha256(content).hexdigest(),
        "packet_count": len(packets),
        "truncated": truncated,
        "packets": packets
    }


def available_protocols(packets):
    return sorted({
        protocol
        for packet in packets
        for protocol in packet["protocols"]
    })


def filter_packets(packets, *, protocol="All", query=""):
    protocol = protocol.strip().lower()
    query = query.strip().casefold()
    matches = []

    for packet in packets:
        if protocol != "all" and protocol not in packet["protocols"]:
            continue

        searchable = " ".join(
            str(value).casefold()
            for value in packet.values()
            if value is not None
        )

        if query and query not in searchable:
            continue

        matches.append(packet)

    return matches
