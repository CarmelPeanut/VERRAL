"""Independent thread-safe and process-safe audit locking."""

import errno
import fcntl
import math
import os
import stat
import threading
import time

from contextlib import contextmanager
from pathlib import Path


AUDIT_LOCK_NAME = "activity.lock"
DEFAULT_LOCK_TIMEOUT = 5.0
POLL_INTERVAL = 0.05

_THREAD_LOCK = threading.RLock()
_LOCAL_STATE = threading.local()


class AuditLockTimeout(TimeoutError):
    """Raised when an audit lock cannot be acquired."""


def validate_timeout(timeout):

    if type(timeout) not in (int, float):
        raise ValueError("Invalid audit lock timeout")

    if not 0 < timeout <= 300:
        raise ValueError("Invalid audit lock timeout")

    if not math.isfinite(timeout):
        raise ValueError("Invalid audit lock timeout")

    return float(timeout)


def audit_lock_path(directory):

    if not isinstance(directory, (str, Path)):
        raise TypeError("Invalid audit directory")

    if isinstance(directory, str) and not directory.strip():
        raise ValueError("Empty audit directory")

    return Path(directory).resolve() / AUDIT_LOCK_NAME


def acquire_file_lock(descriptor, deadline):

    while True:

        try:

            fcntl.flock(
                descriptor,
                fcntl.LOCK_EX | fcntl.LOCK_NB
            )

            return

        except OSError as error:

            if error.errno not in (
                errno.EACCES,
                errno.EAGAIN
            ):
                raise

            remaining = deadline - time.monotonic()

            if remaining <= 0:
                raise AuditLockTimeout(
                    "Audit file lock timed out"
                ) from error

            time.sleep(
                min(POLL_INTERVAL, remaining)
            )


def validate_lock_file(descriptor):

    metadata = os.fstat(descriptor)

    if not stat.S_ISREG(metadata.st_mode):
        raise PermissionError(
            "Audit lock is not a regular file"
        )

    if metadata.st_uid != os.geteuid():
        raise PermissionError(
            "Invalid audit lock ownership"
        )

    if stat.S_IMODE(metadata.st_mode) != 0o600:
        raise PermissionError(
            "Audit lock permissions must be 0600"
        )

    if metadata.st_nlink != 1:
        raise PermissionError(
            "Unexpected audit lock hard links"
        )


@contextmanager
def audit_transaction(
    directory,
    timeout=DEFAULT_LOCK_TIMEOUT
):

    timeout = validate_timeout(timeout)
    path = audit_lock_path(directory)
    deadline = time.monotonic() + timeout

    acquired = _THREAD_LOCK.acquire(
        timeout=timeout
    )

    if not acquired:
        raise AuditLockTimeout(
            "Audit thread lock timed out"
        )

    try:

        active_path = getattr(
            _LOCAL_STATE,
            "active_path",
            None
        )

        if active_path is not None:

            if active_path != path:
                raise RuntimeError(
                    "Nested audit locks must use the same path"
                )

            yield path
            return

        descriptor = None
        file_locked = False

        try:

            descriptor = os.open(
                path,
                os.O_CREAT
                | os.O_RDWR
                | os.O_CLOEXEC
                | os.O_NOFOLLOW
                | os.O_NONBLOCK,
                0o600
            )

            validate_lock_file(descriptor)

            if time.monotonic() >= deadline:
                raise AuditLockTimeout(
                    "Audit lock deadline exceeded"
                )

            acquire_file_lock(
                descriptor,
                deadline
            )

            file_locked = True
            _LOCAL_STATE.active_path = path

            yield path

        finally:

            _LOCAL_STATE.active_path = None

            if descriptor is not None:

                try:

                    if file_locked:

                        fcntl.flock(
                            descriptor,
                            fcntl.LOCK_UN
                        )

                finally:

                    os.close(descriptor)

    finally:

        _THREAD_LOCK.release()
