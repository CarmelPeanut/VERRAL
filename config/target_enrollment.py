
from config.lab_scope import validate_lab_scope


def prepare_enrollment(
    address,
    name,
    permission_confirmed,
    registry
):
    """Prepare an authorization entry without modifying storage."""

    if permission_confirmed is not True:
        raise PermissionError(
            "Explicit assessment permission is required"
        )

    valid, reason = validate_lab_scope(address)

    if not valid:
        raise ValueError(reason)

    if (
        not isinstance(name, str)
        or not name.strip()
        or len(name.strip()) > 100
    ):
        raise ValueError("Invalid target name")

    if not isinstance(registry, dict):
        raise ValueError("Invalid registry")

    targets = registry.get("targets")

    if not isinstance(targets, list):
        raise ValueError("Invalid target list")

    for entry in targets:

        if not isinstance(entry, dict):
            raise ValueError("Invalid registry entry")

        if entry.get("address") == address:
            raise ValueError("Target already registered")

    return {
        "address": address,
        "name": name.strip(),
        "enabled": False
    }
