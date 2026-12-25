"""Cooperative cancellation for a dedicated assessment process."""

import subprocess

from threading import Event, Lock
from time import monotonic


class ScanCancelled(Exception):
    """An operator requested cancellation."""


class ScanCancellation:

    def __init__(self):
        self.event = Event()
        self._lock = Lock()
        self._accepting = True

    @property
    def can_cancel(self):
        with self._lock:
            return self._accepting and not self.event.is_set()

    def request(self):
        with self._lock:
            if not self._accepting or self.event.is_set():
                return False

            self.event.set()
            return True

    def checkpoint(self):
        if self.event.is_set():
            raise ScanCancelled("Assessment cancelled by operator")

    def seal(self):
        """Prevent cancellation once report saving begins."""
        with self._lock:
            self.checkpoint()
            self._accepting = False


def run_cancellable(command, timeout, cancel_event):

    if cancel_event.is_set():
        raise ScanCancelled("Scan cancelled before launch")

    deadline = monotonic() + timeout

    with subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    ) as process:

        try:
            while True:

                if cancel_event.is_set():
                    raise ScanCancelled("Scan cancelled by operator")

                remaining = deadline - monotonic()

                if remaining <= 0:
                    raise subprocess.TimeoutExpired(command, timeout)

                try:
                    stdout, stderr = process.communicate(
                        timeout=min(0.1, remaining)
                    )

                except subprocess.TimeoutExpired:
                    continue

                if cancel_event.is_set():
                    raise ScanCancelled("Scan cancelled by operator")

                return subprocess.CompletedProcess(
                    command,
                    process.returncode,
                    stdout,
                    stderr
                )

        finally:
            if process.poll() is None:
                process.terminate()

                try:
                    process.communicate(timeout=2)

                except subprocess.TimeoutExpired:
                    process.kill()
                    process.communicate()
