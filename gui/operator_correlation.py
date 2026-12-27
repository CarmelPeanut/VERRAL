"""Preserve explicitly selected Purple Team evidence."""

from pathlib import Path


def normalize_selection(value):
    if isinstance(value, (str, Path)) and value:
        return str(Path(value))
    return None


def remember_correlation_selection(window):
    page = getattr(window, "purple_page", None)

    if page is None:
        return False

    report = normalize_selection(
        getattr(page, "report_path", None)
    )

    capture = normalize_selection(
        getattr(page, "capture_path", None)
    )

    window._operator_correlation_sources = (
        report, capture
    )

    if capture is not None:
        window._investigation_capture = capture

    return report is not None and capture is not None


def selected_operator_correlation(window):
    pair = getattr(
        window, "_operator_correlation_sources", None
    )

    if not isinstance(pair, tuple) or len(pair) != 2:
        return None

    report, capture = pair

    if not report or not capture:
        return None

    try:
        report_path = Path(report)
        capture_path = Path(capture)

        if (
            report_path.suffix != ".json"
            or not report_path.name.startswith("assessment_")
            or capture_path.suffix.lower() not in (
                ".pcap", ".pcapng"
            )
            or report_path.is_symlink()
            or capture_path.is_symlink()
            or not report_path.is_file()
            or not capture_path.is_file()
        ):
            return None

    except (OSError, TypeError, ValueError):
        return None

    return str(report_path), str(capture_path)


def restore_operator_correlation(window, page):
    pair = getattr(
        window, "_operator_correlation_sources", None
    )

    if not isinstance(pair, tuple) or len(pair) != 2:
        return False

    page.report_path, page.capture_path = pair
    page.update_filenames()

    return True


def start_operator_correlation(window):
    from gui.operation_guard import protected_flags

    if getattr(window, "agent_mode", None) != "Agent":
        return False

    if any(protected_flags(window)):
        window.record_agent_response(
            "Another operation is active."
        )
        return False

    sources = selected_operator_correlation(window)

    if sources is None:
        window.record_agent_response(
            "Select a valid Nmap JSON report and packet capture "
            "in Purple Team, then return to Agent mode."
        )
        return False

    if not window.save_memory():
        return False

    window._operator_correlation_task = sources

    try:
        window.show_page("Purple Team")

        window.purple_page.report_path = sources[0]
        window.purple_page.capture_path = sources[1]
        window.purple_page.update_filenames()

        window.launch_purple(
            *sources,
            authorized=True
        )

    except Exception:
        window._operator_correlation_task = None
        raise

    return True


def complete_operator_correlation(window, result, error):
    from agent.operator_results import format_purple_result

    sources = getattr(
        window, "_operator_correlation_task", None
    )

    if sources is None:
        return False

    window._operator_correlation_task = None

    if getattr(window, "agent_mode", None) != "Agent":
        return False

    if error or result is None:
        response = (
            "Purple Team correlation failed. "
            "No completed correlation result was received."
        )

    else:
        try:
            response = format_purple_result(result, sources)

        except (KeyError, TypeError, ValueError, AttributeError):
            response = (
                "Purple Team correlation returned an invalid result. "
                "Review the investigation and audit history."
            )

    window.record_agent_response(response)

    if getattr(window, "current_page", None) == "Purple Team":
        window.show_page("AI Chat")

    return True
