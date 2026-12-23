"""Session-local evidence sharing between investigation workspaces."""

from pathlib import Path


def apply_capture(page, filename):
    if not isinstance(filename, (str, Path)) or not filename:
        return False

    page.capture_path = str(filename)
    page.permission.deselect()
    page.update_filenames()

    return True


def remember_capture(window, filename):
    if not isinstance(filename, (str, Path)) or not filename:
        return False

    window._investigation_capture = str(filename)

    if getattr(window, "current_page", None) == "Blue Team":
        page = getattr(window, "purple_page", None)

        if page is not None and page.winfo_exists():
            apply_capture(page, filename)

    return True


def transfer_selected_capture(window, *, busy):
    if busy:
        return False

    filename = window.traffic_page.capture_path

    if not filename:
        window.traffic_page.show_error("Select a capture first.")
        return False

    if not remember_capture(window, filename):
        return False

    window.traffic_tabs.set("Evidence Correlation")
    return True


def transfer_explorer_capture(window, *, busy):
    if busy:
        return False

    from hashlib import sha256
    from tools.packet_explorer import read_evidence

    page = window.explorer_page

    if page.result is None or not page.capture_path:
        page.show_error("Explore a capture first.")
        return False

    try:
        _, content = read_evidence(page.capture_path)

        if sha256(content).hexdigest() != page.result["capture_sha256"]:
            raise ValueError("Capture changed after exploration")

    except (OSError, ValueError) as error:
        page.show_error(str(error))
        return False

    if not remember_capture(window, page.capture_path):
        return False

    window.traffic_tabs.set("Evidence Correlation")

    return True
