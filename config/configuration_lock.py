"""Thread-safe and process-safe configuration locking."""

import errno
import fcntl
import math
import os
import stat
import threading
import time

from contextlib import contextmanager
from pathlib import Path


DEFAULT_LOCK_TIMEOUT = 5.0
POLL_INTERVAL = 0.05

_THREAD_LOCK = threading.RLock()
_LOCAL_STATE = threading.local()


class ConfigurationLockTimeout(TimeoutError):
    """Raised when a configuration lock cannot be acquired."""


def validate_timeout(timeout):

    if type(timeout) not in (int, float):
        raise ValueError("Invalid lock timeout")

    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("Invalid lock timeout")

    return float(timeout)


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

                raise ConfigurationLockTimeout(
                    "Configuration file lock timed out"
                ) from error

            time.sleep(
                min(POLL_INTERVAL, remaining)
            )


@contextmanager
def configuration_lock(
    lock_path,
    timeout=DEFAULT_LOCK_TIMEOUT
):
    """Acquire an exclusive, reentrant configuration lock."""

    timeout = validate_timeout(timeout)

    path = Path(lock_path).absolute()

    path = path.parent.resolve() / path.name

    deadline = time.monotonic() + timeout

    acquired = _THREAD_LOCK.acquire(
        timeout=timeout
    )

    if not acquired:

        raise ConfigurationLockTimeout(
            "Configuration thread lock timed out"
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
                    "Nested locks must use the same path"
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

            metadata = os.fstat(descriptor)

            if not stat.S_ISREG(metadata.st_mode):

                raise PermissionError(
                    "Lock path is not a regular file"
                )

            if metadata.st_uid != os.geteuid():

                raise PermissionError(
                    "Lock file ownership is invalid"
                )

            if stat.S_IMODE(metadata.st_mode) != 0o600:

                raise PermissionError(
                    "Lock file permissions must be 0600"
                )

            if metadata.st_nlink != 1:

                raise PermissionError(
                    "Lock file has unexpected hard links"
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
