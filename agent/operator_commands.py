"""Recognize explicit commands for existing VERRAL workspaces."""

OPERATOR_COMMANDS = {
    "correlate selected report and capture": "operator_correlate_evidence",
    "correlate selected evidence": "operator_correlate_evidence",
    "scan selected target": "operator_scan_selected",
    "scan the selected target": "operator_scan_selected",
    "start security scan": "operator_scan_selected",
    "show my reports": "list_reports",
    "open reports": "list_reports",
    "show agent commands": "help",
    "explore selected capture": "operator_explore_capture",
    "explore the selected capture": "operator_explore_capture",
    "analyze selected capture": "operator_analyze_capture",
    "analyze the selected capture": "operator_analyze_capture",
}


def resolve_operator_command(message):
    if not isinstance(message, str):
        return None

    normalized = " ".join(message.casefold().split())
    return OPERATOR_COMMANDS.get(normalized)
