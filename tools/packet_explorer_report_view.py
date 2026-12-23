"""Render exported packet investigation evidence."""

import json


def render_packet_explorer_markdown(document):
    report = json.loads(document)

    if report.get("report_type") != "blue_team_packet_exploration":
        raise ValueError("Unsupported packet exploration report")

    statistics = report["statistics"]

    lines = [
        "# Blue Team — Packet Investigation",
        "",
        f"Operation: {report['operation_id']}",
        f"Created: {report['created_at']}",
        f"Capture: {report['capture_name']}",
        f"Evidence SHA-256: {report['capture_sha256']}",
        "",
        "## Selected Evidence",
        "",
        f"- Analyzed packets: {report['analyzed_packet_count']}",
        f"- Selected packets: {report['selected_packet_count']}",
        f"- Frame bytes: {statistics['total_bytes']}",
        f"- Capture truncated: {report['capture_truncated']}",
        "- Raw payload included: No",
        "",
        "## Protocol Layers",
        ""
    ]

    for name, count in statistics["protocols"].items():
        lines.append(f"- {name.upper()}: {count} packets")

    lines.extend(["", "## Endpoints", ""])

    endpoints = list(statistics["endpoints"].items())

    for address, count in endpoints[:100]:
        lines.append(f"- {address}: {count} packets")

    if len(endpoints) > 100:
        lines.append("- Additional endpoints available in JSON view.")

    lines.extend(["", "## Conversations", ""])

    for entry in statistics["conversations"][:100]:
        lines.append(
            f"- {entry['transport']} "
            f"{entry['endpoint_a']} ↔ {entry['endpoint_b']}: "
            f"{entry['packets']} packets, {entry['bytes']} bytes"
        )

    if len(statistics["conversations"]) > 100:
        lines.append("- Additional conversations available in JSON view.")

    lines.extend(["", "## Timeline", ""])

    for entry in statistics["timeline"]:
        lines.append(
            f"- {entry['start']:.3f}–{entry['end']:.3f}s: "
            f"{entry['packets']} packets, {entry['bytes']} bytes"
        )

    lines.extend([
        "",
        "## Limitations",
        "",
        "These findings describe the selected packet evidence.",
        "Protocol counts may overlap.",
        "Packet metadata alone does not establish a vulnerability.",
        "Complete selected packet records are available in JSON view."
    ])

    return "\n".join(lines) + "\n"
