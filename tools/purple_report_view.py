"""Render Purple Team assessment reports."""

import json


def render_purple_markdown(document):

    report = json.loads(document)

    if report.get("report_type") != "purple_team_assessment":
        raise ValueError("Unsupported Purple Team report")

    data = report["correlation"]

    lines = [
        "# Purple Team Assessment",
        "",
        f"Operation: {report['operation_id']}",
        f"Target: {data['target']}",
        f"Created: {report['created_at']}",
        f"Nmap report SHA-256: {data['nmap_report_sha256']}",
        f"Capture SHA-256: {data['capture_sha256']}",
        "",
        "## Evidence Summary",
        "",
        f"- Nmap reported ports: {data['nmap_reported_open_ports']}",
        f"- Capture packets: {data['capture_packet_count']}",
        f"- Target packets: {data['target_packet_count']}",
        f"- Matching ports: {data['matching_port_count']}",
        "",
        "## Metadata Matches",
        "",
    ]

    if not data["metadata_matches"]:
        lines.append("- No matching metadata observed.")

    for match in data["metadata_matches"]:
        lines.append(
            f"- TCP port {match['port']}: "
            f"{match['matching_packets']} matching packets"
        )

    lines.extend([
        "",
        "## Ports Without Observed Matches",
        "",
        str(data["ports_without_observed_matches"]),
        "",
        "## Confirmed Vulnerabilities",
        "",
        "None established by this correlation.",
        "",
        "## Limitations",
        "",
    ])

    for limitation in data["limitations"]:
        lines.append(f"- {limitation}")

    return "\n".join(lines) + "\n"
