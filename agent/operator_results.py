"""Present assessment outcomes in the Agent workspace."""


def format_operator_result(
    context,
    outcome,
    *,
    findings=None,
    analysis=None,
    report_paths=None
):
    lines = [
        f"Assessment: {context.target}:{context.targeted_ports[0]}/tcp",
        f"Assessment ID: {context.assessment_id}",
        f"Outcome: {outcome}"
    ]

    if report_paths is None:
        lines.append("No completed report pair confirmed.")
        return "\n".join(lines)

    lines.extend([
        "",
        "VERIFIED SCAN EVIDENCE",
        f"Detected open services: {len(findings)}"
    ])

    for finding in findings[:10]:
        service = " ".join(
            str(finding.get("service", "unknown")).split()
        )[:100]

        lines.append(
            f"- TCP {finding['port']}: open - {service}"
        )

    if not findings:
        lines.append(
            "No open service was detected. "
            "This does not establish that the target is secure."
        )

    if analysis:
        lines.extend([
            "",
            "AI ANALYSIS (UNVERIFIED)",
            analysis[:1800]
        ])

        if len(analysis) > 1800:
            lines.append("Full analysis available in the saved reports.")

    lines.extend([
        "",
        "REPORTS SAVED",
        f"JSON: {report_paths[0]}",
        f"Markdown: {report_paths[1]}"
    ])

    return "\n".join(lines)



def format_traffic_result(result, filename):
    from pathlib import Path

    summary = result["summary"]

    lines = [
        "BLUE TEAM TRAFFIC ASSESSMENT",
        f"Capture: {Path(filename).name}",
        f"Operation ID: {result['operation_id']}",
        f"SHA256: {summary['capture_sha256']}",
        "",
        f"Packets analyzed: {summary['packet_count']}",
        f"Observed frame bytes: {summary['observed_frame_bytes']}",
        f"Unique source addresses: {summary['unique_source_addresses']}",
        f"Unique destination addresses: {summary['unique_destination_addresses']}",
        "",
        "TRANSPORT PROTOCOLS"
    ]

    for protocol, count in summary["transport_distribution"].items():
        if count:
            lines.append(f"- {protocol}: {count} packets")

    lines.append("")
    lines.append("OBSERVED DESTINATION PORTS")

    for protocol in ("tcp", "udp"):
        for item in summary[f"{protocol}_destination_ports"][:5]:
            lines.append(
                f"- {protocol.upper()} {item['port']}: "
                f"{item['packets']} packets"
            )

    lines.extend(["", "OBSERVATIONS"])

    lines.extend(
        f"- {item}" for item in summary["observations"]
    )

    if not summary["observations"]:
        lines.append("No additional metadata observations.")

    lines.extend(["", "LIMITATIONS"])

    lines.extend(
        f"- {item}" for item in summary["limitations"]
    )

    lines.extend([
        "",
        f"Report: {result['report_path']}",
        "Use 'Show payload of packet N' to inspect raw packet evidence."
    ])

    if not result["completion_audited"]:
        lines.append("Warning: Report saved, but completion audit failed.")

    return "\n".join(lines)


def format_explorer_result(result):
    from collections import Counter

    counts = Counter()

    for packet in result["packets"]:
        counts.update(set(packet["protocols"]))

    lines = [
        "PACKET EXPLORATION",
        f"Capture: {result['capture_name']}",
        f"Operation ID: {result['operation_id']}",
        f"SHA256: {result['capture_sha256']}",
        f"Packets explored: {result['packet_count']}",
        "",
        "OBSERVED PROTOCOLS"
    ]

    for protocol, count in counts.most_common(10):
        lines.append(f"- {protocol}: {count} packets")

    if result["truncated"]:
        lines.append("Packet analysis limit reached.")

    lines.extend(["", "PACKET SAMPLE"])

    for packet in result["packets"][:5]:
        lines.append(
            f"Packet {packet['number']}: "
            f"{packet['source'] or 'unknown'} -> "
            f"{packet['destination'] or 'unknown'}; "
            f"{packet['length']} frame bytes"
        )

    lines.append(
        "\nUse 'Show payload of packet N' to inspect raw packet evidence."
    )

    return "\n".join(lines)


def format_purple_result(result, sources):
    from pathlib import Path

    correlation = result["correlation"]
    report, capture = sources

    lines = [
        "PURPLE TEAM EVIDENCE CORRELATION",
        "",
        f"Operation ID: {result['operation_id']}",
        f"Assessment ID: {correlation['assessment_id']}",
        f"Target: {correlation['target']}",
        f"Nmap evidence: {Path(report).name}",
        f"Packet evidence: {Path(capture).name}",
        "",
        f"Packets examined: {correlation['capture_packet_count']}",
        f"Target packets: {correlation['target_packet_count']}",
        f"Eligible TCP packets: {correlation['eligible_target_tcp_packets']}",
        f"Matching ports: {correlation['matching_port_count']}",
        "",
        "Observed endpoint matches:"
    ]

    matches = correlation["metadata_matches"]

    for item in matches[:20]:
        lines.append(
            f"- TCP {item['port']}: "
            f"{item['matching_packets']} matching packets"
        )

    if not matches:
        lines.append("- None observed")

    if len(matches) > 20:
        lines.append("- Additional matches in saved report")

    unmatched = correlation["ports_without_observed_matches"]

    lines.extend([
        "",
        f"Ports without observed matches: {len(unmatched)}",
        f"Capture truncated: {correlation['truncated']}",
        "Confirmed vulnerabilities: none",
        "",
        "Evidence integrity:",
        f"Nmap SHA256: {correlation['nmap_report_sha256']}",
        f"Capture SHA256: {correlation['capture_sha256']}",
        "",
        "Limitations:"
    ])

    lines.extend(
        f"- {item}"
        for item in correlation["limitations"]
    )

    lines.extend([
        "",
        f"Report saved: {result['report_path']}",
        (
            "Completion audit: verified"
            if result["completion_audited"] is True
            else "Warning: completion audit failed"
        )
    ])

    return "\n".join(lines)
