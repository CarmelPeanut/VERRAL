"""Managed GUI worker execution."""

from threading import local, Lock, get_ident

from gui.operation_state import Operation
from agent.operator_tasks import (
    ScanRequest,
    PacketPayloadRequest,
    LiveCaptureRequest
)
from gui.worker_lifecycle import WorkerLifecycle
from gui.worker_dispatcher import WorkerDispatcher


class WorkerEventSink:

    def __init__(self):
        self._local = local()

    def put(self, item):

        if not hasattr(self._local, "publish"):
            return False

        if type(item) is not tuple or len(item) != 2:
            raise ValueError("Invalid worker event")

        event, value = item

        if event in ("finished", "chat_finished", "traffic_finished", "explorer_finished", "purple_finished", "live_finished"):
            return value is None

        if event in (
            "agent_action",
            "operator_scan_request",
            "operator_payload_request",
            "operator_live_capture_request"
        ):

            expected_type = {
                "agent_action": str,
                "operator_scan_request": ScanRequest,
                "operator_payload_request": PacketPayloadRequest,
                "operator_live_capture_request": LiveCaptureRequest
            }[event]

            valid = (
                type(value) is expected_type
                and (event != "agent_action" or bool(value))
            )

            if (
                self._local.operation is not Operation.SELECTING
                or not valid
                or self._local.action is not None
            ):
                raise ValueError("Invalid agent action")

            self._local.action = (event, value)
            return True

        if self._local.action is not None:
            raise RuntimeError("Event follows agent action")

        return self._local.publish(event, value)


class WorkerRuntime:

    def __init__(self):

        self.lifecycle = WorkerLifecycle()
        self.dispatcher = WorkerDispatcher(self.lifecycle)
        self.sink = WorkerEventSink()

        self._owner = get_ident()
        self._lock = Lock()
        self._active_token = None
        self._pending_action = None

    def _require_owner(self):

        if get_ident() != self._owner:
            raise RuntimeError("GUI thread required")

    def launch(
        self, operation, *,
        target, args=(), daemon=True
    ):

        self._require_owner()

        if not callable(target):
            raise TypeError("Invalid worker target")

        if type(args) is not tuple or daemon is not True:
            raise ValueError("Invalid worker arguments")

        if operation is Operation.SCANNING:

            current, token = self.lifecycle.state.snapshot()

            if current is not Operation.AUTHORIZING:
                raise PermissionError(
                    "Assessment authorization required"
                )

            if not self.lifecycle.transition(token, operation):
                raise RuntimeError("Assessment transition failed")

        elif operation in (
            Operation.CHATTING,
            Operation.SELECTING,
            Operation.TRAFFIC_ANALYSIS,
            Operation.PACKET_EXPLORATION,
            Operation.PURPLE_CORRELATION,
            Operation.LIVE_CAPTURE
        ):

            token = self.lifecycle.begin(operation)

            if token is None:
                raise RuntimeError("Application worker busy")

        else:
            raise ValueError("Unsupported worker operation")

        try:

            with self._lock:
                self._active_token = token
                self._pending_action = None

            started = self.lifecycle.start(
                token,
                self._run,
                (token, operation, target, args)
            )

            if not started:
                raise RuntimeError("Worker startup rejected")

        except BaseException:

            if self.lifecycle.cancel(token):
                with self._lock:
                    self._active_token = None
                    self._pending_action = None

            raise

    def _run(
        self, publish, token,
        operation, target, args
    ):

        state = self.sink._local

        state.publish = publish
        state.operation = operation
        state.action = None

        try:

            target(*args)

            if state.action is not None:
                with self._lock:
                    if self._active_token == token:
                        self._pending_action = (
                            token, state.action
                        )

        finally:
            del state.publish
            del state.operation
            del state.action

    def drain(self, handler, limit=100):

        self._require_owner()

        def dispatch(event, value):

            action = None

            if event in ("finished", "chat_finished", "traffic_finished", "explorer_finished", "purple_finished", "live_finished"):

                with self._lock:

                    pending = self._pending_action

                    if (
                        event == "chat_finished"
                        and pending is not None
                        and pending[0] == self._active_token
                    ):
                        action = pending[1]

                    self._active_token = None
                    self._pending_action = None

            if action is not None:
                handler(*action)
            else:
                handler(event, value)

        return self.dispatcher.drain(
            dispatch, limit=limit
        )
