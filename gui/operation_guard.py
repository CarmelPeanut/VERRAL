"""GUI callback reentrancy protection."""

from functools import wraps

from gui.operation_state import (
    Operation,
    OperationState
)


def get_operation_state(gui):

    state = getattr(gui, "_operation_state", None)

    if state is None:
        state = OperationState()
        gui._operation_state = state

    return state


def operation_pending(gui):

    return get_operation_state(gui).busy


def guarded_operation(operation):

    def decorate(callback):

        @wraps(callback)
        def guarded(gui, *args, **kwargs):

            state = get_operation_state(gui)
            token = state.begin(operation)

            if token is None:
                return None

            try:
                return callback(gui, *args, **kwargs)

            finally:
                if state.snapshot() != (
                    Operation.SCANNING, token
                ):
                    state.finish(token)

        return guarded

    return decorate


def block_during_operation(callback):

    @wraps(callback)
    def guarded(gui, *args, **kwargs):

        if operation_pending(gui):
            return None

        return callback(gui, *args, **kwargs)

    return guarded


def protected_flags(gui):

    scanning, chat_busy = (
        get_operation_state(gui).legacy_flags()
    )

    return (
        scanning or gui.scanning,
        chat_busy or gui.chat_busy
    )
