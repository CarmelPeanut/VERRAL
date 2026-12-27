"""Persistent ownership of background operations."""

from threading import RLock, Thread

from gui.operation_state import (
    Operation,
    OperationState
)

from gui.worker_events import WorkerEvents


class WorkerLifecycle:

    def __init__(self):

        self.state = OperationState()
        self.events = WorkerEvents(self.state)

        self._lock = RLock()
        self._thread = None
        self._worker_token = None

    @property
    def busy(self):

        return self.state.busy

    def begin(self, operation):

        with self._lock:

            if self._thread is not None:
                return None

            return self.state.begin(operation)

    def transition(self, token, operation):

        with self._lock:

            if self._thread is not None:
                return False

            return self.state.transition(
                token, operation
            )

    def start(self, token, target, args=()):

        with self._lock:

            operation, active_token = (
                self.state.snapshot()
            )

            if type(token) is not str:
                return False

            if token != active_token:
                return False

            if self._thread is not None:
                return False

            if operation not in (
                Operation.SCANNING,
                Operation.CHATTING,
                Operation.SELECTING,
                Operation.TRAFFIC_ANALYSIS,
                Operation.PACKET_EXPLORATION,
                Operation.PURPLE_CORRELATION,
                Operation.LIVE_CAPTURE
            ):
                return False

            if not callable(target):
                raise TypeError("Invalid worker target")

            if type(args) is not tuple:
                raise TypeError("Invalid worker arguments")

            try:

                worker = Thread(
                    target=self._execute,
                    args=(token, operation, target, args),
                    daemon=True
                )

                self._thread = worker
                self._worker_token = token

                worker.start()

            except Exception:

                if (
                    self._thread is not None
                    and self._thread.is_alive()
                ):
                    raise

                self._thread = None
                self._worker_token = None
                self.state.finish(token)

                raise

            return True

    def _execute(
        self, token, operation, target, args
    ):

        terminal = {
            Operation.SCANNING: "finished",
            Operation.TRAFFIC_ANALYSIS: "traffic_finished",
            Operation.PACKET_EXPLORATION: "explorer_finished",
            Operation.PURPLE_CORRELATION: "purple_finished",
            Operation.LIVE_CAPTURE: "live_finished",
        }.get(operation, "chat_finished")

        def publish(event, value=None):

            if event in (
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
            ):
                return False

            return self.events.publish(
                token, event, value
            )

        try:

            target(publish, *args)

        except BaseException as error:

            reason = (
                f"Worker failed: "
                f"{type(error).__name__}"
            )

            if operation is Operation.SCANNING:

                publish("output", reason)
                publish("status", "Worker failed")

            elif operation is Operation.TRAFFIC_ANALYSIS:
                publish("traffic_error", reason)

            elif operation is Operation.PACKET_EXPLORATION:
                publish("explorer_error", reason)

            elif operation is Operation.PURPLE_CORRELATION:
                publish("purple_error", reason)

            elif operation is Operation.LIVE_CAPTURE:
                publish("live_error", reason)

            else:
                publish("chat_error", reason)

        finally:

            self.events.publish(token, terminal)

    def worker_alive(self):

        with self._lock:

            return (
                self._thread is not None
                and self._thread.is_alive()
            )

    def complete(self, item):

        with self._lock:

            if not self.events.accepts(item):
                return False

            if item.token != self._worker_token:
                return False

            if self._thread is None:
                return False

            if self._thread.is_alive():
                return False

            if not self.events.complete(item):
                return False

            self._thread = None
            self._worker_token = None

            return True

    def cancel(self, token):

        with self._lock:

            if self._thread is not None:
                return False

            return self.state.finish(token)
