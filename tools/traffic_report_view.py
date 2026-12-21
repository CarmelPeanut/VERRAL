"""Render saved Blue Team traffic assessments."""

import json


def render_traffic_markdown(document):

    report = json.loads(document)

    if report.get("report_type") != (
        "blue_team_traffic_assessment"
    ):
        raise ValueError("Unsupported traffic report")

    summary = report["summary"]

    lines = [
        "# Blue Team Traffic Assessment",
        "",
        f"Operation: {report['operation_id']}",
        f"Created: {report['created_at']}",
        f"Evidence SHA-256: {summary['capture_sha256']}",
        "",
        "## Traffic Summary",
        "",
        f"- Packets: {summary['packet_count']}",
        f"- Frame bytes: {summary['observed_frame_bytes']}",
        f"- Unique sources: {summary['unique_source_addresses']}",
        f"- Unique destinations: {summary['unique_destination_addresses']}",
        f"- Truncated: {summary['truncated']}",
        "",
        "## Network Distribution",
        "",
    ]

    for protocol, count in summary[
        "network_distribution"
    ].items():
        lines.append(f"- {protocol}: {count}")

    lines.extend([
        "",
        "## Transport Distribution",
        "",
    ])

    for protocol, count in summary[
        "transport_distribution"
    ].items():
        lines.append(f"- {protocol}: {count}")

    for protocol in ("tcp", "udp"):
        lines.extend([
            "",
            f"## {protocol.upper()} Destination Ports",
            "",
        ])

        entries = summary[
            f"{protocol}_destination_ports"
        ]

        if not entries:
            lines.append("- None observed")

        for entry in entries:
            lines.append(
                f"- Port {entry['port']}: "
                f"{entry['packets']} packets"
            )

    lines.extend([
        "",
        "## Observations",
        "",
    ])

    if not summary["observations"]:
        lines.append("- No additional observations.")

    for observation in summary["observations"]:
        lines.append(f"- {observation}")

    lines.extend([
        "",
        "## Confirmed Vulnerabilities",
        "",
        "None established by packet metadata alone.",
        "",
        "## Assessment Limitations",
        "",
    ])

    for limitation in summary["limitations"]:
        lines.append(f"- {limitation}")

    return "\n".join(lines) + "\n"
