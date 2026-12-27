"""Conversational access to managed live packet capture."""

from agent.operator_tasks import LiveCaptureRequest
from tools.capture_endpoints import CaptureEndpoints
from tools.capture_options import load_capture_options
from tools.capture_access import validate_capture_file
from gui.operation_guard import protected_flags


def remember_live_endpoint(window):
    page = getattr(window, "live_capture_page", None)

    if page is None:
        return False

    endpoint = page.endpoint_options.get(
        page.endpoint_menu.get()
    )

    window._operator_live_endpoint = (
        endpoint
        if type(endpoint) is CaptureEndpoints
        else None
    )

    return window._operator_live_endpoint is not None


def selected_live_endpoint(window):
    endpoint = getattr(
        window, "_operator_live_endpoint", None
    )

    if type(endpoint) is not CaptureEndpoints:
        return None

    available = load_capture_options()

    if endpoint not in available.values():
        return None

    return endpoint


def restore_live_endpoint(window):
    endpoint = getattr(
        window, "_operator_live_endpoint", None
    )

    if type(endpoint) is not CaptureEndpoints:
        return False

    page = window.live_capture_page

    for label, candidate in page.endpoint_options.items():
        if candidate == endpoint:
            page.endpoint_menu.set(label)
            page.handle_endpoint_selection(label)
            return True

    page.endpoint_menu.set("Select authorized endpoints")

    return False


def start_operator_live_capture(window, request):
    if type(request) is not LiveCaptureRequest:
        raise ValueError("Invalid capture request")

    if window.agent_mode != "Agent":
        return False

    if any(protected_flags(window)):
        window.record_agent_response(
            "Another operation is active."
        )
        return False

    endpoint = selected_live_endpoint(window)

    if endpoint is None:
        window.record_agent_response(
            "Select an authorized endpoint in Blue Team > "
            "Live Capture, then return to Agent mode. "
            "No capture was started."
        )
        return False

    if not window.save_memory():
        return False

    window._operator_live_task = (request, endpoint)

    try:
        window.show_page("Blue Team")
        window.traffic_tabs.set("Live Capture")

        page = window.live_capture_page

        if not restore_live_endpoint(window):
            raise PermissionError(
                "Selected capture endpoint is unavailable"
            )

        page.port.delete(0, "end")
        page.port.insert(0, str(request.port))
        page.protocol.set(request.protocol)

        page.duration.delete(0, "end")
        page.duration.insert(0, str(request.duration))

        page.packet_limit.delete(0, "end")
        page.packet_limit.insert(
            0, str(request.packet_limit)
        )

        window.launch_live_capture(
            request.port,
            request.protocol,
            request.duration,
            authorized=True,
            packet_limit=request.packet_limit,
            endpoints=endpoint
        )

    except Exception:
        window._operator_live_task = None
        raise

    return True


def complete_operator_live_capture(window, result, error):
    pending = getattr(window, "_operator_live_task", None)

    if pending is None:
        return False

    window._operator_live_task = None

    if window.agent_mode != "Agent":
        return False

    request, endpoint = pending
    capture_path = None

    if error is not None or result is None:
        response = (
            "Live capture failed. "
            "No completed capture result was received."
        )

    else:
        try:
            scope = result["scope"]

            expected = {
                "target": endpoint.local_address,
                "interface": endpoint.interface,
                "peer_address": endpoint.peer_address,
                "protocol": request.protocol,
                "port": request.port,
                "duration": request.duration,
                "packet_limit": request.packet_limit
            }

            if any(
                scope.get(key) != value
                for key, value in expected.items()
            ):
                raise ValueError("Capture scope mismatch")

            if result["raw_packet_data_preserved"] is not True:
                raise ValueError("Raw evidence unavailable")

            capture_path = str(validate_capture_file(result))

            response = "\n".join([
                "LIVE PACKET CAPTURE COMPLETE",
                "",
                f"Operation ID: {result['operation_id']}",
                f"Interface: {endpoint.interface}",
                f"Local endpoint: {endpoint.local_address}",
                f"Peer endpoint: {endpoint.peer_address}",
                f"Protocol: {request.protocol.upper()}",
                f"Port: {request.port}",
                f"Requested duration: {request.duration}s",
                f"Packets captured: {result['packet_count']}",
                f"Evidence size: {result['capture_size']} bytes",
                f"SHA256: {result['capture_sha256']}",
                "",
                f"PCAP saved: {capture_path}",
                (
                    "Completion audit: verified"
                    if result["completion_audited"] is True
                    else "Warning: completion audit failed"
                ),
                "",
                "Raw packet evidence preserved locally.",
                *(
                    ["Automatic traffic analysis requested."]
                    if request.analyze_after_capture
                    else [
                        "Next commands:",
                        "- Analyze selected capture",
                        "- Explore selected capture"
                    ]
                )
            ])

        except Exception:
            capture_path = None
            response = (
                "Capture result could not be verified. "
                "Review Blue Team and the activity history."
            )

    if capture_path is not None and request.analyze_after_capture:
        from gui.operator_capture import start_captured_analysis

        window._investigation_capture = capture_path

        try:
            start_captured_analysis(
                window,
                capture_path,
                response,
                result["capture_sha256"]
            )
            return True

        except Exception as error:
            response += (
                "\n\nCapture saved, but automatic analysis "
                f"could not start: {type(error).__name__}"
            )

    window.record_agent_response(response)

    if (
        window.current_page == "Blue Team"
        and window.traffic_tabs.get() == "Live Capture"
    ):
        window.show_page("AI Chat")

    if capture_path is not None:
        window._investigation_capture = capture_path

    return True
