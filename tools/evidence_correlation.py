"""Correlate authorized assessment evidence with offline traffic."""

from uuid import UUID

from config.lab_scope import validate_lab_scope
from tools.traffic_summary import summarize_capture


def correlate_evidence(report, evidence):

    if not isinstance(report, dict):
        raise ValueError("Invalid assessment report")

    if report.get("scanner") != "Nmap":
        raise ValueError("Unsupported scanner evidence")

    target = report.get("authorized_target")

    valid, reason = validate_lab_scope(target)

    if not valid:
        raise PermissionError(reason)

    assessment_id = report.get("assessment_id")

    if assessment_id is not None:
        identifier = UUID(assessment_id)

        if identifier.version != 4:
            raise ValueError("Invalid assessment identifier")

        assessment_id = str(identifier)

    findings = report.get("findings")

    if not isinstance(findings, list):
        raise ValueError("Invalid assessment findings")

    if len(findings) > 1000:
        raise ValueError("Assessment finding limit exceeded")

    ports = {}

    for finding in findings:

        if not isinstance(finding, dict):
            raise ValueError("Invalid finding")

        if finding.get("target") != target:
            raise ValueError("Finding target mismatch")

        if finding.get("protocol") != "tcp":
            raise ValueError("Expected TCP assessment evidence")

        if finding.get("state") != "open":
            raise ValueError("Expected reported open port")

        port = finding.get("port")

        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError("Invalid assessment port")

        if port in ports:
            raise ValueError("Duplicate assessment port")

        ports[port] = {
            "port": port,
            "source_packets": 0,
            "destination_packets": 0,
            "matching_packets": 0,
        }

    summary = summarize_capture(evidence)

    target_packets = 0
    eligible_tcp_packets = 0

    for packet in evidence["packets"]:

        source = packet["ipv4_source"]
        destination = packet["ipv4_destination"]

        if target not in (source, destination):
            continue

        target_packets += 1

        if source is None or destination is None:
            continue

        if (
            packet["ipv6_source"] is not None
            or packet["ipv6_destination"] is not None
            or packet["udp_source_port"] is not None
            or packet["udp_destination_port"] is not None
        ):
            continue

        source_port = packet["tcp_source_port"]
        destination_port = packet["tcp_destination_port"]

        if source_port is None or destination_port is None:
            continue

        eligible_tcp_packets += 1
        matched = set()

        if source == target and source_port in ports:
            ports[source_port]["source_packets"] += 1
            matched.add(source_port)

        if destination == target and destination_port in ports:
            ports[destination_port]["destination_packets"] += 1
            matched.add(destination_port)

        for port in matched:
            ports[port]["matching_packets"] += 1

    matches = [
        ports[port]
        for port in sorted(ports)
        if ports[port]["matching_packets"] > 0
    ]

    unmatched = [
        port
        for port in sorted(ports)
        if ports[port]["matching_packets"] == 0
    ]

    return {
        "analysis_type": "purple_team_evidence_correlation",
        "assessment_id": assessment_id,
        "target": target,
        "capture_sha256": summary["capture_sha256"],
        "capture_packet_count": summary["packet_count"],
        "target_packet_count": target_packets,
        "eligible_target_tcp_packets": eligible_tcp_packets,
        "nmap_reported_open_ports": sorted(ports),
        "metadata_matches": matches,
        "ports_without_observed_matches": unmatched,
        "matching_port_count": len(matches),
        "truncated": summary["truncated"],
        "confirmed_vulnerabilities": [],
        "limitations": [
            "Matches represent TCP endpoint metadata overlap.",
            "Observed traffic does not independently prove an open port.",
            "No match does not prove a port is closed.",
            "Capture and scan timing have not been correlated.",
            "First extracted fields may be ambiguous in tunneled traffic.",
            "No vulnerabilities are confirmed by this comparison.",
        ],
    }
