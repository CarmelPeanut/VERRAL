"""Shared transaction locking for authorization registries."""

from pathlib import Path

from config.configuration_lock import (
    configuration_lock,
    DEFAULT_LOCK_TIMEOUT,
    validate_timeout
)


REGISTRY_LOCK_NAME = "registry.lock"


def registry_lock_path(directory):
    """Return the shared lock path for a registry directory."""

    if not isinstance(directory, (str, Path)):
        raise TypeError("Invalid registry directory")

    if isinstance(directory, str) and not directory.strip():
        raise ValueError("Registry directory cannot be empty")

    return Path(directory).resolve() / REGISTRY_LOCK_NAME


def registry_transaction(
    directory,
    timeout=DEFAULT_LOCK_TIMEOUT
):
    """Return an exclusive registry transaction context."""

    timeout = validate_timeout(timeout)

    lock_path = registry_lock_path(directory)

    return configuration_lock(
        lock_path,
        timeout=timeout
    )
