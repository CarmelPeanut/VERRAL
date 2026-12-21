
import json
import os
import tempfile

from pathlib import Path

from config.strict_json import load_strict_json

from config.lab_scope import validate_lab_scope
from config.target_enrollment import prepare_enrollment
from config.authorization_manager import load_registry
from config import authorization_manager as auth
from config.registry_lock import registry_transaction


CONFIG_DIR = Path(__file__).resolve().parent
PENDING_FILE = CONFIG_DIR / "pending_targets.json"


def validate_pending(registry):

    if not isinstance(registry, dict):
        return False

    if set(registry) != {"version", "targets"}:
        return False

    if type(registry["version"]) is not int:
        return False

    if registry["version"] != 1:
        return False

    if not isinstance(registry["targets"], list):
        return False

    seen = set()

    for entry in registry["targets"]:

        if not isinstance(entry, dict):
            return False

        if set(entry) != {"address", "name", "enabled"}:
            return False

        valid, _ = validate_lab_scope(entry["address"])

        if not valid:
            return False

        if entry["address"] in seen:
            return False

        name = entry["name"]

        if (
            not isinstance(name, str)
            or not name.strip()
            or len(name) > 100
        ):
            return False

        if entry["enabled"] is not False:
            return False

        seen.add(entry["address"])

    return True


def load_pending():

    if not PENDING_FILE.exists():
        return {"version": 1, "targets": []}

    with PENDING_FILE.open(
        "r", encoding="utf-8"
    ) as file:

        registry = load_strict_json(file)

    if not validate_pending(registry):
        raise ValueError("Invalid pending registry")

    return registry


def pending_registry_transaction():
    """Return the shared registry transaction context."""

    directory = PENDING_FILE.parent.resolve()

    active_directory = auth.AUTHORIZATION_FILE.parent.resolve()

    if directory != active_directory:
        raise RuntimeError(
            "Authorization registry directories differ"
        )

    directory.mkdir(parents=True, exist_ok=True)

    return registry_transaction(directory)


def save_pending(registry):

    with pending_registry_transaction():
        if not validate_pending(registry):
            raise ValueError("Invalid pending registry")

        CONFIG_DIR.mkdir(
            parents=True, exist_ok=True
        )

        temp_path = None

        try:

            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=CONFIG_DIR,
                prefix="pending_",
                suffix=".tmp",
                delete=False
            ) as file:

                temp_path = Path(file.name)

                json.dump(
                    registry,
                    file,
                    indent=4,
                    allow_nan=False
                )

                file.write("\n")
                file.flush()
                os.fsync(file.fileno())

            temp_path.replace(PENDING_FILE)

        finally:

            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

        return PENDING_FILE


def enroll_pending(
    address,
    name,
    permission_confirmed
):

    with pending_registry_transaction():
        active = load_registry()
        pending = load_pending()

        combined = {
            "version": 1,
            "targets": (
                active["targets"]
                + pending["targets"]
            )
        }

        entry = prepare_enrollment(
            address,
            name,
            permission_confirmed,
            combined
        )

        pending["targets"].append(entry)

        save_pending(pending)

        return entry
