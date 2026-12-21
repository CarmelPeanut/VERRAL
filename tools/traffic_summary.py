"""Summarize offline network evidence."""

from collections import Counter
from ipaddress import IPv4Address, IPv6Address
import re

from tools.packet_analyzer import MAX_PACKETS


def summarize_capture(evidence):

    if not isinstance(evidence, dict):
        raise ValueError("Invalid packet evidence")

    if evidence.get("analysis_type") != "offline_packet_metadata":
        raise ValueError("Unsupported evidence type")

    if evidence.get("payload_extracted") is not False:
        raise ValueError("Expected metadata-only evidence")

    checksum = evidence.get("capture_sha256")

    if not isinstance(checksum, str) or not re.fullmatch(
        r"[0-9a-f]{64}", checksum
    ):
        raise ValueError("Invalid evidence checksum")

    packets = evidence.get("packets")

    if not isinstance(packets, list):
        raise ValueError("Invalid packet collection")

    if len(packets) > MAX_PACKETS:
        raise ValueError("Packet limit exceeded")

    if evidence.get("packet_count") != len(packets):
        raise ValueError("Packet count mismatch")

    truncated = evidence.get("truncated")

    if type(truncated) is not bool:
        raise ValueError("Invalid truncation status")

    network = Counter({
        "IPv4": 0,
        "IPv6": 0,
        "Mixed": 0,
        "Other": 0,
    })

    transport = Counter({
        "TCP": 0,
        "UDP": 0,
        "Mixed": 0,
        "Other": 0,
    })

    sources = set()
    destinations = set()
    tcp_ports = Counter()
    udp_ports = Counter()
    total_bytes = 0

    for number, packet in enumerate(packets, 1):

        if not isinstance(packet, dict):
            raise ValueError("Invalid packet record")

        if packet.get("number") != number:
            raise ValueError("Invalid packet sequence")

        length = packet.get("length")

        if type(length) is not int or length < 0:
            raise ValueError("Invalid frame length")

        total_bytes += length

        ipv4 = False
        ipv6 = False

        for family, address_type in (
            ("ipv4", IPv4Address),
            ("ipv6", IPv6Address),
        ):
            for direction, collection in (
                ("source", sources),
                ("destination", destinations),
            ):
                address = packet.get(
                    f"{family}_{direction}"
                )

                if address is not None:
                    if not isinstance(address, str):
                        raise ValueError("Invalid address")

                    collection.add(
                        str(address_type(address))
                    )

                    if family == "ipv4":
                        ipv4 = True
                    else:
                        ipv6 = True

        if ipv4 and ipv6:
            network["Mixed"] += 1
        elif ipv4:
            network["IPv4"] += 1
        elif ipv6:
            network["IPv6"] += 1
        else:
            network["Other"] += 1

        ports = {}

        for protocol in ("tcp", "udp"):
            for direction in ("source", "destination"):
                key = f"{protocol}_{direction}_port"
                value = packet.get(key)

                if value is not None and (
                    type(value) is not int
                    or not 0 <= value <= 65535
                ):
                    raise ValueError("Invalid port")

                ports[key] = value

        tcp = any(
            ports[key] is not None
            for key in ports if key.startswith("tcp")
        )

        udp = any(
            ports[key] is not None
            for key in ports if key.startswith("udp")
        )

        if tcp and udp:
            transport["Mixed"] += 1

        elif tcp:
            transport["TCP"] += 1
            port = ports["tcp_destination_port"]

            if port is not None:
                tcp_ports[port] += 1

        elif udp:
            transport["UDP"] += 1
            port = ports["udp_destination_port"]

            if port is not None:
                udp_ports[port] += 1

        else:
            transport["Other"] += 1

    if total_bytes != evidence.get("total_packet_bytes"):
        raise ValueError("Packet byte count mismatch")

    observations = []

    if not packets:
        observations.append(
            "No packets were available for analysis."
        )

    if truncated:
        observations.append(
            "The packet limit was reached. "
            "Results represent a partial capture."
        )

    if transport["Mixed"]:
        observations.append(
            "Some packets contain multiple transport fields. "
            "Their port attribution remains ambiguous."
        )

    if network["Other"]:
        observations.append(
            "Some packets have no extracted IP addresses."
        )

    return {
        "analysis_type": "defensive_traffic_summary",
        "capture_sha256": checksum,
        "packet_count": len(packets),
        "observed_frame_bytes": total_bytes,
        "network_distribution": dict(network),
        "transport_distribution": dict(transport),
        "unique_source_addresses": len(sources),
        "unique_destination_addresses": len(destinations),
        "tcp_destination_ports": [
            {"port": port, "packets": count}
            for port, count in tcp_ports.most_common(10)
        ],
        "udp_destination_ports": [
            {"port": port, "packets": count}
            for port, count in udp_ports.most_common(10)
        ],
        "truncated": truncated,
        "payload_extracted": False,
        "observations": observations,
        "confirmed_vulnerabilities": [],
        "limitations": [
            "Observed traffic does not prove a port is open.",
            "Frame lengths are not application payload sizes.",
            "Packet metadata alone cannot establish malicious intent.",
            "No payloads or credentials were extracted.",
        ],
    }
