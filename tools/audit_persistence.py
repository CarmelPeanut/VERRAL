"""Durable audit record persistence."""

import os
import stat

from pathlib import Path


class AuditPersistenceError(OSError):
    """Raised when audit persistence cannot be verified."""


def validate_directory(directory):

    metadata = directory.lstat()

    if not stat.S_ISDIR(metadata.st_mode):
        raise PermissionError(
            "Audit directory is not a regular directory"
        )

    if metadata.st_uid != os.geteuid():
        raise PermissionError(
            "Invalid audit directory ownership"
        )

    if stat.S_IMODE(metadata.st_mode) != 0o700:
        raise PermissionError(
            "Audit directory permissions must be 0700"
        )


def validate_file(descriptor):

    metadata = os.fstat(descriptor)

    if not stat.S_ISREG(metadata.st_mode):
        raise PermissionError(
            "Audit file is not a regular file"
        )

    if metadata.st_uid != os.geteuid():
        raise PermissionError(
            "Invalid audit file ownership"
        )

    if stat.S_IMODE(metadata.st_mode) != 0o600:
        raise PermissionError(
            "Audit file permissions must be 0600"
        )

    if metadata.st_nlink != 1:
        raise PermissionError(
            "Unexpected audit file hard links"
        )


def write_all(descriptor, payload):

    remaining = memoryview(payload)

    while remaining:

        written = os.write(
            descriptor,
            remaining
        )

        if written <= 0 or written > len(remaining):
            raise AuditPersistenceError(
                "Incomplete audit write"
            )

        remaining = remaining[written:]


def sync_directory(directory):

    descriptor = os.open(
        directory,
        os.O_RDONLY
        | os.O_DIRECTORY
        | os.O_CLOEXEC
        | os.O_NOFOLLOW
    )

    try:

        os.fsync(descriptor)

    finally:

        os.close(descriptor)


def append_record(log_file, serialized):

    path = Path(log_file)

    if type(serialized) is not str:
        raise TypeError(
            "Serialized record must be a string"
        )

    if not serialized.strip():
        raise ValueError(
            "Empty audit record"
        )

    if "\n" in serialized or "\r" in serialized:
        raise ValueError(
            "Audit record must occupy one line"
        )

    payload = (serialized + "\n").encode("utf-8")

    validate_directory(path.parent)

    descriptor = os.open(
        path,
        os.O_CREAT
        | os.O_RDWR
        | os.O_APPEND
        | os.O_CLOEXEC
        | os.O_NOFOLLOW
        | os.O_NONBLOCK,
        0o600
    )

    try:

        validate_file(descriptor)

        original_size = os.fstat(descriptor).st_size

        if original_size:

            last_byte = os.pread(
                descriptor,
                1,
                original_size - 1
            )

            if last_byte != b"\n":
                raise AuditPersistenceError(
                    "Existing audit record is incomplete"
                )

        try:

            write_all(descriptor, payload)

            expected_size = (
                original_size + len(payload)
            )

            actual_size = os.fstat(
                descriptor
            ).st_size

            if actual_size != expected_size:
                raise AuditPersistenceError(
                    "Audit file size mismatch"
                )

            os.fsync(descriptor)

        except OSError:

            try:

                os.ftruncate(
                    descriptor,
                    original_size
                )

                os.fsync(descriptor)

            except OSError as rollback_error:

                raise AuditPersistenceError(
                    "Audit rollback failed"
                ) from rollback_error

            raise

    finally:

        os.close(descriptor)

    sync_directory(path.parent)

    return True
