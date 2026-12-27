"""Operation-scoped worker event transport."""

from dataclasses import dataclass
from queue import Queue

from gui.operation_state import Operation
from agent.operator_tasks import (
    ScanRequest,
    PacketPayloadRequest,
    LiveCaptureRequest
)


SCAN_EVENTS = frozenset({
    "output",
    "status",
    "operator_scan_summary",
    "finished"
})

CHAT_EVENTS = frozenset({
    "chat_response",
    "chat_error",
    "chat_finished"
})

CHAT_STREAM_EVENTS = CHAT_EVENTS | {
    "chat_chunk",
    "chat_cancelled"
}

SELECTION_EVENTS = CHAT_EVENTS | {
    "agent_action",
    "operator_scan_request",
    "operator_payload_request",
    "operator_live_capture_request"
}

TRAFFIC_EVENTS = frozenset({
    "traffic_result",
    "traffic_error",
    "traffic_finished"
})

EXPLORER_EVENTS = frozenset({
    "explorer_result",
    "payload_result",
    "explorer_error",
    "explorer_finished"
})

PURPLE_EVENTS = frozenset({
    "purple_result",
    "purple_error",
    "purple_finished"
})

LIVE_EVENTS = frozenset({
    "live_result",
    "live_error",
    "live_finished"
})

ALLOWED_EVENTS = {
    Operation.SCANNING: SCAN_EVENTS,
    Operation.CHATTING: CHAT_STREAM_EVENTS,
    Operation.SELECTING: SELECTION_EVENTS,
    Operation.TRAFFIC_ANALYSIS: TRAFFIC_EVENTS,
    Operation.PACKET_EXPLORATION: EXPLORER_EVENTS,
    Operation.PURPLE_CORRELATION: PURPLE_EVENTS,
    Operation.LIVE_CAPTURE: LIVE_EVENTS
}

TERMINAL_EVENTS = frozenset({
    "finished",
    "chat_finished",
    "traffic_finished",
    "explorer_finished",
    "purple_finished",
    "live_finished",
    "agent_action",
    "operator_scan_request",
    "operator_payload_request",
    "operator_live_capture_request"
})


@dataclass(frozen=True, slots=True)
class WorkerEvent:

    token: str
    event: str
    value: object = None


class WorkerEvents:

    def __init__(self, state):

        self.state = state
        self.queue = Queue()

    def publish(self, token, event, value=None):

        operation, active_token = self.state.snapshot()

        if type(token) is not str:
            return False

        if token != active_token:
            return False

        if type(event) is not str:
            return False

        if event not in ALLOWED_EVENTS.get(operation, ()):
            return False

        if event in ("finished", "chat_finished", "traffic_finished", "explorer_finished", "purple_finished", "live_finished"):

            if value is not None:
                return False

        elif event == "operator_scan_request":
            if type(value) is not ScanRequest:
                return False
        elif event == "operator_payload_request":
            if type(value) is not PacketPayloadRequest:
                return False
        elif event == "operator_live_capture_request":
            if type(value) is not LiveCaptureRequest:
                return False
        elif type(value) is not str:
            return False

        self.queue.put(
            WorkerEvent(token, event, value)
        )

        return True

    def get_nowait(self):

        return self.queue.get_nowait()

    def accepts(self, item):

        if type(item) is not WorkerEvent:
            return False

        operation, active_token = self.state.snapshot()

        if type(item.token) is not str:
            return False

        if item.token != active_token:
            return False

        if type(item.event) is not str:
            return False

        if item.event not in ALLOWED_EVENTS.get(
            operation, ()
        ):
            return False

        if item.event in ("finished", "chat_finished", "traffic_finished", "explorer_finished", "purple_finished", "live_finished"):
            return item.value is None

        if item.event == "operator_scan_request":
            return type(item.value) is ScanRequest

        if item.event == "operator_payload_request":
            return type(item.value) is PacketPayloadRequest

        if item.event == "operator_live_capture_request":
            return type(item.value) is LiveCaptureRequest

        return type(item.value) is str

    def complete(self, item):

        if not self.accepts(item):
            return False

        if item.event not in TERMINAL_EVENTS:
            return False

        return self.state.finish(item.token)
