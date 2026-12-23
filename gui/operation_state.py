"""Thread-safe application operation state."""

from enum import Enum
from threading import RLock
from uuid import uuid4


class Operation(str, Enum):

    IDLE = "idle"
    AUTHORIZING = "authorizing"
    SCANNING = "scanning"
    TRAFFIC_ANALYSIS = "traffic_analysis"
    PACKET_EXPLORATION = "packet_exploration"
    PURPLE_CORRELATION = "purple_correlation"
    LIVE_CAPTURE = "live_capture"
    CHATTING = "chatting"
    SELECTING = "selecting"
    CLEARING = "clearing"
    CLOSING = "closing"


STARTABLE = frozenset({
    Operation.AUTHORIZING,
    Operation.TRAFFIC_ANALYSIS,
    Operation.PACKET_EXPLORATION,
    Operation.PURPLE_CORRELATION,
    Operation.LIVE_CAPTURE,
    Operation.CHATTING,
    Operation.SELECTING,
    Operation.CLEARING,
    Operation.CLOSING
})


TRANSITIONS = {
    Operation.AUTHORIZING: {
        Operation.SCANNING
    },
    Operation.SELECTING: {
        Operation.CHATTING,
        Operation.AUTHORIZING
    }
}


class OperationState:

    def __init__(self):

        self._lock = RLock()
        self._state = Operation.IDLE
        self._token = None

    @property
    def state(self):

        with self._lock:
            return self._state

    @property
    def busy(self):

        with self._lock:
            return self._state is not Operation.IDLE

    def snapshot(self):

        with self._lock:
            return self._state, self._token

    def begin(self, operation):

        if type(operation) is not Operation:
            raise TypeError("Invalid operation type")

        if operation not in STARTABLE:
            raise ValueError("Operation cannot start directly")

        with self._lock:

            if self._state is not Operation.IDLE:
                return None

            token = uuid4().hex

            self._state = operation
            self._token = token

            return token

    def transition(self, token, operation):

        if type(operation) is not Operation:
            raise TypeError("Invalid operation type")

        with self._lock:

            if not self._owns(token):
                return False

            allowed = TRANSITIONS.get(
                self._state, ()
            )

            if operation not in allowed:
                return False

            self._state = operation

            return True

    def finish(self, token):

        with self._lock:

            if not self._owns(token):
                return False

            self._state = Operation.IDLE
            self._token = None

            return True

    def owns(self, token):

        with self._lock:
            return self._owns(token)

    def _owns(self, token):

        return (
            type(token) is str
            and self._token is not None
            and token == self._token
            and self._state is not Operation.IDLE
        )

    def legacy_flags(self):

        with self._lock:

            scanning = self._state in (
                Operation.AUTHORIZING,
                Operation.SCANNING,
                Operation.TRAFFIC_ANALYSIS,
                Operation.PACKET_EXPLORATION,
                Operation.PURPLE_CORRELATION,
                Operation.LIVE_CAPTURE,
                Operation.CLOSING
            )

            chat_busy = self._state in (
                Operation.CHATTING,
                Operation.SELECTING,
                Operation.CLEARING
            )

            return scanning, chat_busy
