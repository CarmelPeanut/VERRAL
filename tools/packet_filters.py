"""Structured filtering of already loaded packet evidence."""

import re

from dataclasses import dataclass, fields
from ipaddress import ip_address, ip_network
from math import isfinite


MAC_PATTERN = r"(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}"


def address_filter(value):
    value = value.strip()

    if not value:
        return None

    if re.fullmatch(MAC_PATTERN, value):
        return value.lower()

    try:
        return ip_network(value, strict=False)
    except ValueError as error:
        raise ValueError("Enter a valid IP, CIDR, or MAC address") from error


def integer_filter(value, maximum, label):
    value = value.strip()

    if not value:
        return None

    if not value.isascii() or not value.isdecimal():
        raise ValueError(f"{label} must be an integer")

    number = int(value)

    if not 0 <= number <= maximum:
        raise ValueError(f"{label} is outside the allowed range")

    return number


def time_filter(value):
    value = value.strip()

    if not value:
        return None

    try:
        number = float(value)
    except ValueError as error:
        raise ValueError("Time must be numeric") from error

    if not isfinite(number):
        raise ValueError("Time must be finite")

    return number


@dataclass(frozen=True)
class PacketFilter:
    source: object = None
    destination: object = None
    port: int | None = None
    min_length: int | None = None
    max_length: int | None = None
    start_time: float | None = None
    end_time: float | None = None

    @property
    def active(self):
        return any(
            getattr(self, field.name) is not None
            for field in fields(self)
        )


def build_filter(
    source="",
    destination="",
    port="",
    min_length="",
    max_length="",
    start_time="",
    end_time=""
):
    result = PacketFilter(
        source=address_filter(source),
        destination=address_filter(destination),
        port=integer_filter(port, 65535, "Port"),
        min_length=integer_filter(
            min_length, 4294967295, "Minimum length"
        ),
        max_length=integer_filter(
            max_length, 4294967295, "Maximum length"
        ),
        start_time=time_filter(start_time),
        end_time=time_filter(end_time)
    )

    if (
        result.min_length is not None
        and result.max_length is not None
        and result.min_length > result.max_length
    ):
        raise ValueError("Minimum length exceeds maximum length")

    if (
        result.start_time is not None
        and result.end_time is not None
        and result.start_time > result.end_time
    ):
        raise ValueError("Start time exceeds end time")

    return result


def matches_address(packet, direction, expected):
    if expected is None:
        return True

    if isinstance(expected, str):
        actual = packet[f"mac_{direction}"]
        return actual is not None and actual.lower() == expected

    actual = packet[direction]

    if actual is None:
        return False

    return ip_address(actual) in expected


def matches_packet(packet, criteria):
    if not matches_address(packet, "source", criteria.source):
        return False

    if not matches_address(packet, "destination", criteria.destination):
        return False

    if criteria.port is not None:
        ports = (
            packet["tcp_source_port"],
            packet["tcp_destination_port"],
            packet["udp_source_port"],
            packet["udp_destination_port"]
        )

        if criteria.port not in ports:
            return False

    if (
        criteria.min_length is not None
        and packet["length"] < criteria.min_length
    ):
        return False

    if (
        criteria.max_length is not None
        and packet["length"] > criteria.max_length
    ):
        return False

    if (
        criteria.start_time is not None
        and packet["time"] < criteria.start_time
    ):
        return False

    if (
        criteria.end_time is not None
        and packet["time"] > criteria.end_time
    ):
        return False

    return True


def apply_packet_filter(packets, criteria):
    return [
        packet for packet in packets
        if matches_packet(packet, criteria)
    ]
