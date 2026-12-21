"""Bounded GUI worker event processing."""

from queue import Empty

from gui.worker_events import TERMINAL_EVENTS


class WorkerDispatcher:

    def __init__(self, lifecycle):

        self.lifecycle = lifecycle
        self.pending_completion = None

    def drain(self, handler, limit=100):

        if not callable(handler):
            raise TypeError("Invalid event handler")

        if type(limit) is not int or not 1 <= limit <= 1000:
            raise ValueError("Invalid event limit")

        processed = 0

        while processed < limit:

            item = self.pending_completion

            if item is None:

                try:
                    item = self.lifecycle.events.get_nowait()

                except Empty:
                    break

            if not self.lifecycle.events.accepts(item):

                self.pending_completion = None
                processed += 1
                continue

            if item.event in TERMINAL_EVENTS:

                if not self.lifecycle.complete(item):

                    self.pending_completion = item
                    break

                self.pending_completion = None

            processed += 1

            handler(item.event, item.value)

        return processed
