
import json
import os
import tempfile

from pathlib import Path

from config.strict_json import load_strict_json
from config.lab_scope import validate_lab_scope
from config.registry_lock import registry_transaction

from config.target_validator import (
    DEFAULT_TARGET,
    validate_scope,
    validate_target
)


CONFIG_DIR = Path(__file__).resolve().parent

AUTHORIZATION_FILE = (
    CONFIG_DIR / "authorized_targets.json"
)


def get_default_registry():
    """Return the initial authorization registry."""

    return {
        "version": 1,
        "targets": [
            {
                "address": DEFAULT_TARGET,
                "name": "Parrot localhost",
                "enabled": True
            }
        ]
    }


def validate_registry(registry):
    """Validate authorization registry structure."""

    if not isinstance(registry, dict):
        return False

    if set(registry) != {"version", "targets"}:
        return False

    if type(registry["version"]) is not int:
        return False

    if registry["version"] != 1:
        return False

    targets = registry["targets"]

    if not isinstance(targets, list):
        return False

    seen = set()

    for entry in targets:

        if not isinstance(entry, dict):
            return False

        if set(entry) != {"address", "name", "enabled"}:
            return False

        address = entry["address"]
        name = entry["name"]

        valid, _ = validate_target(address)

        if not valid:
            return False

        # All nonlocal entries must satisfy laboratory scope.
        if address != DEFAULT_TARGET:
            eligible, _ = validate_lab_scope(address)
            if not eligible:
                return False

        if address in seen:
            return False

        if (
            not isinstance(name, str)
            or not name.strip()
            or len(name) > 100
        ):
            return False

        if type(entry["enabled"]) is not bool:
            return False

        seen.add(address)

    return True


def active_registry_transaction():
    """Return the active registry transaction context."""

    directory = AUTHORIZATION_FILE.parent

    directory.mkdir(parents=True, exist_ok=True)

    return registry_transaction(directory)


def save_registry(registry):
    """Atomically save a validated registry."""

    with active_registry_transaction():
        if not validate_registry(registry):
            raise ValueError("Invalid authorization registry")

        content = json.dumps(
            registry,
            indent=4,
            allow_nan=False
        ) + "\n"

        CONFIG_DIR.mkdir(parents=True, exist_ok=True)

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=CONFIG_DIR,
                prefix="authorization_",
                suffix=".tmp",
                delete=False
            ) as file:

                temp_path = Path(file.name)

                file.write(content)
                file.flush()
                os.fsync(file.fileno())

            temp_path.replace(AUTHORIZATION_FILE)

        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

        return AUTHORIZATION_FILE


def load_registry():
    """Load and validate the authorization registry."""

    with AUTHORIZATION_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        registry = load_strict_json(file)

    if not validate_registry(registry):
        raise ValueError("Invalid authorization registry")

    return registry


def initialize_registry():
    """Create the default registry if missing."""

    with active_registry_transaction():
        if AUTHORIZATION_FILE.exists():
            return load_registry()

        registry = get_default_registry()

        save_registry(registry)

        return registry


def is_authorized(target):
    """Check whether a target is explicitly enabled."""

    valid, _ = validate_scope(target)

    if not valid:
        return False

    try:
        registry = load_registry()

    except (OSError, ValueError):
        return False

    return any(
        entry["address"] == target
        and entry["enabled"]
        for entry in registry["targets"]
    )


if __name__ == "__main__":

    registry = initialize_registry()

    print("[PASS] Authorization registry initialized")

    print(json.dumps(registry, indent=4))

    print("\nRegistry location:")
    print(AUTHORIZATION_FILE)

    print("\nLocalhost authorized:")
    print(is_authorized(DEFAULT_TARGET))
