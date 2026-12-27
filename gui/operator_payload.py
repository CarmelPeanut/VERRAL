"""Managed local packet inspection from VERRAL Workspace."""

from agent.operator_tasks import PacketPayloadRequest
from gui.operation_state import Operation
from gui.operation_guard import protected_flags
from gui.operator_capture import selected_operator_capture
from tools.packet_payload import inspect_packet_payload


def format_payload_result(result):
    lines = [
        "LOCAL PACKET EVIDENCE",
        "Raw content retained locally; excluded from automatic AI requests.",
        "",
        f"Capture: {result['capture_name']}",
        f"SHA256: {result['capture_sha256']}",
        f"Packet: {result['packet_number']}",
        f"Operation ID: {result['operation_id']}"
    ]

    if not result["payloads"]:
        lines.append("\nNo supported payload field was present.")

    for item in result["payloads"]:
        raw = bytes.fromhex(item["preview_hex"])

        lines.extend([
            "",
            f"Field: {item['field']}",
            f"Showing {len(raw)} of {item['total_bytes']} bytes",
            "OFFSET   HEX                                              ASCII"
        ])

        for offset in range(0, len(raw), 16):
            chunk = raw[offset:offset + 16]

            printable = "".join(
                chr(byte) if 32 <= byte <= 126 else "."
                for byte in chunk
            )

            lines.append(
                f"{offset:04x}     {chunk.hex(' '):47}  |{printable}|"
            )

        if item["truncated"]:
            lines.append("Preview limit reached.")

    lines.append(
        "\nFields may overlap. Original capture remains unchanged."
    )

    return "\n".join(lines)


def execute_payload_worker(sink, filename, number, checksum):
    result = inspect_packet_payload(
        filename,
        number,
        authorized=True,
        expected_sha256=checksum
    )

    if not sink.put(("payload_result", format_payload_result(result))):
        raise RuntimeError("Payload result event rejected")


def start_operator_payload(window, request):
    if type(request) is not PacketPayloadRequest:
        raise TypeError("Invalid packet inspection request")

    if window.agent_mode != "Agent" or any(protected_flags(window)):
        return False

    filename = selected_operator_capture(window)

    if filename is None:
        window.record_agent_response(
            "Select a saved capture in Blue Team first."
        )
        return False

    checksum = None

    previous = getattr(window, "_explorer_result", None)
    previous_path = getattr(window, "_explorer_capture", None)

    if str(previous_path) == filename and isinstance(previous, dict):
        checksum = previous.get("capture_sha256")

    if not window.save_memory():
        return False

    window._operator_payload_task = request
    window._operator_payload_result = None
    window._operator_payload_error = None

    try:
        window.launch_worker(
            Operation.PACKET_EXPLORATION,
            target=execute_payload_worker,
            args=(
                window.events,
                filename,
                request.packet_number,
                checksum
            ),
            daemon=True
        )

        window.chat_busy = True

    except Exception:
        window._operator_payload_task = None
        window.chat_busy = False
        raise

    return True


def apply_operator_payload_event(window, event, value):
    if getattr(window, "_operator_payload_task", None) is None:
        return False

    if event == "payload_result":
        window._operator_payload_result = value

    elif event == "explorer_error":
        window._operator_payload_result = None
        window._operator_payload_error = value

    elif event == "explorer_finished":
        result = window._operator_payload_result
        error = window._operator_payload_error

        window._operator_payload_task = None
        window._operator_payload_result = None
        window._operator_payload_error = None
        window._chat_generation_started = None
        window.chat_busy = False

        if window.agent_mode == "Agent":
            if result is not None and error is None:
                window.record_agent_response(result, local_only=True)
            else:
                window.record_agent_response(
                    f"Packet inspection failed: "
                    f"{error or 'No result returned'}"
                )

    return True
