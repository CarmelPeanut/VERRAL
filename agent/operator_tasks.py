"""Structured interpretation of explicit operator tasks."""

import re

from dataclasses import dataclass
from ipaddress import IPv4Address

from agent.operator_commands import resolve_operator_command


@dataclass(frozen=True, slots=True)
class ScanRequest:
    target: str
    port: int

    def __post_init__(self):
        if not isinstance(self.target, str):
            raise ValueError("Invalid IPv4 target")

        if str(IPv4Address(self.target)) != self.target:
            raise ValueError("Invalid IPv4 target")

        if type(self.port) is not int or not 1 <= self.port <= 65535:
            raise ValueError("Invalid port")


SCAN_PATTERN = re.compile(
    r"(?:please )?scan "
    r"(?P<target>[0-9.]+)"
    r"(?::| on port | port )"
    r"(?P<port>[0-9]{1,5})"
    r"(?: and (?:generate|save|write) a report)?"
    r"\.?"
)


def parse_scan_request(message):
    """Parse explicit single-target, single-port requests."""

    if not isinstance(message, str):
        return None

    if resolve_operator_command(message) is not None:
        return None

    normalized = " ".join(message.casefold().split())

    if not re.match(r"^(?:please )?scan\b", normalized):
        return None

    if len(message) > 2000 or "\n" in message.strip():
        raise ValueError("Invalid scan instruction")

    match = SCAN_PATTERN.fullmatch(normalized)

    if match is None:
        raise ValueError(
            "Specify one IPv4 address and one port. "
            "Example: scan 127.0.0.1:8000"
        )

    return ScanRequest(
        target=match.group("target"),
        port=int(match.group("port"))
    )


@dataclass(frozen=True, slots=True)
class PacketPayloadRequest:
    packet_number: int

    def __post_init__(self):
        from tools.packet_payload import validate_packet_number

        validate_packet_number(self.packet_number)


def parse_payload_request(message):
    """Recognize explicit inspection of one selected packet."""

    if not isinstance(message, str):
        return None

    normalized = " ".join(message.casefold().split())

    prefix = r"(?:please )?show (?:the )?(?:raw )?payload\b"

    if not re.match(prefix, normalized):
        return None

    if len(message) > 2000 or any(
        character in message.strip() for character in ("\n", "\r")
    ):
        raise ValueError("Invalid packet inspection instruction")

    match = re.fullmatch(
        r"(?:please )?show (?:the )?(?:raw )?payload "
        r"of packet ([0-9]{1,4})\.?",
        normalized
    )

    if match is None:
        raise ValueError("Specify one packet number")

    return PacketPayloadRequest(int(match.group(1)))



@dataclass(frozen=True, slots=True)
class LiveCaptureRequest:
    protocol: str
    port: int
    duration: int
    packet_limit: int = 500
    analyze_after_capture: bool = False

    def __post_init__(self):
        if type(self.analyze_after_capture) is not bool:
            raise ValueError("Invalid analysis option")

        from tools.live_capture import validate_request

        validate_request(
            self.port,
            self.protocol,
            self.duration,
            packet_limit=self.packet_limit
        )


LIVE_CAPTURE_PATTERN = re.compile(
    r"(?:please )?capture "
    r"(?P<protocol>tcp|udp)"
    r"(?: traffic)? "
    r"(?:on )?port "
    r"(?P<port>[0-9]{1,5}) "
    r"for (?P<duration>[0-9]{1,3}) seconds?"
    r"(?: up to (?P<limit>[0-9]{1,4}) packets?)?"
    r"(?: and (?P<analysis>"
    r"(?:generate|save|write) a report|analyze it"
    r"))?"
    r"\.?"
)


def parse_live_capture_request(message):
    """Parse explicit, bounded live capture instructions."""

    if not isinstance(message, str):
        return None

    normalized = " ".join(message.casefold().split())

    if not re.match(
        r"^(?:please )?capture\b", normalized
    ):
        return None

    if len(message) > 2000 or any(
        character in message.strip()
        for character in ("\n", "\r")
    ):
        raise ValueError("Invalid capture instruction")

    match = LIVE_CAPTURE_PATTERN.fullmatch(normalized)

    if match is None:
        raise ValueError(
            "Specify TCP or UDP, one port, and duration. "
            "Example: capture UDP traffic on port 8080 "
            "for 5 seconds"
        )

    return LiveCaptureRequest(
        protocol=match.group("protocol"),
        port=int(match.group("port")),
        duration=int(match.group("duration")),
        packet_limit=int(match.group("limit") or 500),
        analyze_after_capture=match.group("analysis") is not None
    )
