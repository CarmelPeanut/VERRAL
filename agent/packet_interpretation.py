"""Prepare a bounded AI interpretation request from loaded evidence."""

import json

from tools.packet_explorer_stats import summarize_packets


def build_packet_interpretation(result, selection):
    if not selection:
        raise ValueError("No packet evidence selected")

    summary = summarize_packets(selection)

    evidence = {
        "selected_packets": summary["packet_count"],
        "analyzed_packets": result["packet_count"],
        "capture_truncated": result["truncated"],
        "frame_bytes": summary["total_bytes"],
        "protocol_layers": dict(
            list(summary["protocols"].items())[:10]
        ),
        "top_endpoints": dict(
            list(summary["endpoints"].items())[:8]
        ),
        "top_conversations": summary["conversations"][:6],
        "busiest_intervals": sorted(
            summary["timeline"],
            key=lambda item: -item["packets"]
        )[:5],
        "example_frame_numbers": [
            packet["number"] for packet in selection[:10]
        ]
    }

    return (
        "Interpret this authorized offline network evidence. "
        "Identify meaningful observations, explain the communication "
        "patterns, distinguish ordinary traffic from potential concerns, "
        "and recommend additional checks on this evidence. "
        "Do not assume a vulnerability or intrusion is confirmed. "
        "The supplied statistics are limited to the selected packets; "
        "top lists may be incomplete. "
        "Evidence: "
        + json.dumps(evidence, separators=(",", ":"), allow_nan=False)
    )
