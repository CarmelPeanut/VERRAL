"""Statistics calculated from the current packet evidence selection."""

from collections import Counter
from math import isfinite


def endpoint(packet, direction):
    return (
        packet[direction]
        or packet[f"mac_{direction}"]
    )


def transport(packet):
    if (
        packet["tcp_source_port"] is not None
        or packet["tcp_destination_port"] is not None
    ):
        return (
            "TCP",
            packet["tcp_source_port"],
            packet["tcp_destination_port"]
        )

    if (
        packet["udp_source_port"] is not None
        or packet["udp_destination_port"] is not None
    ):
        return (
            "UDP",
            packet["udp_source_port"],
            packet["udp_destination_port"]
        )

    return "Other", None, None


def endpoint_label(address, port):
    if port is None:
        return address

    if ":" in address:
        return f"[{address}]:{port}"

    return f"{address}:{port}"


def summarize_packets(packets):
    protocols = Counter()
    endpoints = Counter()
    conversations = {}
    total_bytes = 0

    for packet in packets:
        size = packet["length"]
        total_bytes += size

        protocols.update(set(packet["protocols"]))

        source = endpoint(packet, "source")
        destination = endpoint(packet, "destination")

        endpoints.update({
            address for address in (source, destination)
            if address is not None
        })

        if source is None or destination is None:
            continue

        protocol, source_port, destination_port = transport(packet)

        left = endpoint_label(source, source_port)
        right = endpoint_label(destination, destination_port)

        first, second = sorted((left, right))
        key = (protocol, first, second)

        entry = conversations.setdefault(key, {
            "transport": protocol,
            "endpoint_a": first,
            "endpoint_b": second,
            "packets": 0,
            "bytes": 0,
            "a_to_b": 0,
            "b_to_a": 0
        })

        entry["packets"] += 1
        entry["bytes"] += size

        direction = "a_to_b" if left == first else "b_to_a"
        entry[direction] += 1

    timeline = []

    if packets:
        start = min(packet["time"] for packet in packets)
        end = max(packet["time"] for packet in packets)
        span = end - start

        if not isfinite(span):
            raise ValueError("Invalid timeline duration")

        width = max(1.0, span / 20)

        bins = {}

        for packet in packets:
            index = min(19, int((packet["time"] - start) / width))

            entry = bins.setdefault(index, {
                "start": start + index * width,
                "end": start + (index + 1) * width,
                "packets": 0,
                "bytes": 0
            })

            entry["packets"] += 1
            entry["bytes"] += packet["length"]

        timeline = [bins[index] for index in sorted(bins)]

    return {
        "packet_count": len(packets),
        "total_bytes": total_bytes,
        "protocols": dict(sorted(
            protocols.items(),
            key=lambda item: (-item[1], item[0])
        )),
        "endpoints": dict(sorted(
            endpoints.items(),
            key=lambda item: (-item[1], item[0])
        )),
        "conversations": sorted(
            conversations.values(),
            key=lambda item: (
                -item["packets"],
                item["endpoint_a"],
                item["endpoint_b"]
            )
        ),
        "timeline": timeline
    }
