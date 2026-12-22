"""Coordinated locking for laboratory policy changes."""

import os
import stat
import time

from contextlib import contextmanager
from pathlib import Path

from config.configuration_lock import (
    configuration_lock,
    acquire_file_lock,
    validate_timeout,
    DEFAULT_LOCK_TIMEOUT
)


@contextmanager
def policy_lock(first, second, timeout=DEFAULT_LOCK_TIMEOUT):

    timeout = validate_timeout(timeout)

    paths = []

    for value in (first, second):
        path = Path(value).absolute()
        paths.append(path.parent.resolve() / path.name)

    first, second = sorted(paths)

    if first == second:
        raise ValueError("Two distinct locks required")

    if first.parent != second.parent:
        raise ValueError("Configuration directories must match")

    deadline = time.monotonic() + timeout

    with configuration_lock(first, timeout=timeout):

        descriptor = os.open(
            second,
            os.O_CREAT
            | os.O_RDWR
            | os.O_NOFOLLOW
            | os.O_CLOEXEC
            | os.O_NONBLOCK,
            0o600
        )

        try:
            metadata = os.fstat(descriptor)

            if (
                not stat.S_ISREG(metadata.st_mode)
                or metadata.st_uid != os.geteuid()
                or stat.S_IMODE(metadata.st_mode) != 0o600
                or metadata.st_nlink != 1
            ):
                raise PermissionError("Invalid policy lock file")

            acquire_file_lock(descriptor, deadline)

            yield first, second

        finally:
            os.close(descriptor)
