"""Preserve operator-selected offline evidence across workspaces."""

from pathlib import Path


def remember_active_capture(window):
    from gui.operator_correlation import (
        remember_correlation_selection
    )

    current = getattr(window, "current_page", None)

    if current == "Purple Team":
        return remember_correlation_selection(window)

    if current != "Blue Team":
        return False

    tabs = getattr(window, "traffic_tabs", None)

    if tabs is None:
        return False

    tab = tabs.get()

    if tab == "Offline Analysis":
        page = getattr(window, "traffic_page", None)
    elif tab == "Packet Explorer":
        page = getattr(window, "explorer_page", None)
    elif tab == "Live Capture":
        from gui.operator_live_capture import (
            remember_live_endpoint
        )

        return remember_live_endpoint(window)

    elif tab == "Evidence Correlation":
        return remember_correlation_selection(window)
    else:
        return False

    filename = getattr(page, "capture_path", None)

    if not isinstance(filename, (str, Path)) or not filename:
        return False

    window._investigation_capture = str(filename)
    return True


def selected_operator_capture(window):
    filename = getattr(window, "_investigation_capture", None)

    if not isinstance(filename, (str, Path)) or not filename:
        return None

    try:
        if Path(filename).is_file():
            return str(filename)
    except OSError:
        pass

    return None



def complete_operator_capture(window, tool, result, error):
    pending = getattr(window, "_operator_capture_task", None)

    if pending is None or pending[0] != tool:
        return False

    window._operator_capture_task = None

    if window.agent_mode != "Agent":
        return False

    if result is None or error is not None:
        response = f"Capture investigation failed: {error or 'No result'}"

    else:
        from agent.operator_results import (
            format_traffic_result,
            format_explorer_result
        )

        try:
            if tool == "operator_analyze_capture":
                response = format_traffic_result(result, pending[1])
            else:
                response = format_explorer_result(result)

        except Exception:
            response = (
                "Evidence processing returned a result, "
                "but its conversational summary could not be generated. "
                "Open Blue Team to inspect the result."
            )

    if len(pending) == 4:
        prefix, checksum = pending[2:]

        if result is not None and error is None:
            if result.get("summary", {}).get(
                "capture_sha256"
            ) != checksum:
                response = (
                    "Analysis evidence checksum mismatch. "
                    "The report cannot be attributed to the "
                    "original capture."
                )

        response = prefix + "\n\n" + response

    window.record_agent_response(response)

    if window.current_page == "Blue Team":
        window.show_page("AI Chat")

    return True



def start_captured_analysis(window, filename, prefix, checksum):
    if getattr(window, "_operator_capture_task", None) is not None:
        raise RuntimeError("Another evidence task is pending")

    window._operator_capture_task = (
        "operator_analyze_capture",
        filename,
        prefix,
        checksum
    )

    try:
        if window.current_page == "Blue Team":
            window.restore_operator_traffic_capture(filename)

        window.launch_traffic(
            filename,
            authorized=True,
            expected_sha256=checksum
        )

    except Exception:
        window._operator_capture_task = None
        raise

    return True
