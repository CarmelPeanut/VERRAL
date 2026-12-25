"""Preserve operator-selected offline evidence across workspaces."""

from pathlib import Path


def remember_active_capture(window):
    if getattr(window, "current_page", None) != "Blue Team":
        return False

    tabs = getattr(window, "traffic_tabs", None)

    if tabs is None:
        return False

    tab = tabs.get()

    if tab == "Offline Analysis":
        page = getattr(window, "traffic_page", None)
    elif tab == "Packet Explorer":
        page = getattr(window, "explorer_page", None)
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
