"""Validated persistence for environment profile metadata."""

import json
import os
import stat
import tempfile
from dataclasses import asdict
from pathlib import Path

from config.configuration_lock import configuration_lock
from config.strict_json import load_strict_json
from config.environment_profiles import (
    EnvironmentProfile,
    DEFAULT_LOCAL_PROFILE
)


PROFILE_PATH = Path(__file__).resolve().with_name(
    "environment_profiles.json"
)


def validate_profiles(profiles):
    if type(profiles) is not tuple:
        raise ValueError("Profiles must be a tuple")

    if not 1 <= len(profiles) <= 256:
        raise ValueError("Invalid profile count")

    if any(
        type(profile) is not EnvironmentProfile
        for profile in profiles
    ):
        raise ValueError("Invalid profile record")

    addresses = [p.address for p in profiles]
    names = [p.name.casefold() for p in profiles]

    if len(set(addresses)) != len(addresses):
        raise ValueError("Duplicate profile address")

    if len(set(names)) != len(names):
        raise ValueError("Duplicate profile name")

    if DEFAULT_LOCAL_PROFILE not in profiles:
        raise ValueError("Default localhost profile is protected")


def _read_profiles(path):
    try:
        descriptor = os.open(
            path,
            os.O_RDONLY | os.O_NOFOLLOW |
            os.O_CLOEXEC | os.O_NONBLOCK
        )
    except FileNotFoundError:
        return (DEFAULT_LOCAL_PROFILE,)

    with os.fdopen(descriptor, "r", encoding="utf-8") as handle:
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
            raise ValueError("Profile store must be a regular file")

        data = load_strict_json(handle)

    if (
        type(data) is not dict
        or set(data) != {"version", "profiles"}
        or type(data["version"]) is not int
        or data["version"] != 1
        or type(data["profiles"]) is not list
    ):
        raise ValueError("Invalid profile storage format")

    profiles = []

    for entry in data["profiles"]:
        if (
            type(entry) is not dict
            or set(entry) != {
                "name", "address", "expected_tcp_ports"
            }
            or type(entry["expected_tcp_ports"]) is not list
        ):
            raise ValueError("Invalid saved profile")

        profiles.append(EnvironmentProfile(
            name=entry["name"],
            address=entry["address"],
            expected_tcp_ports=tuple(
                entry["expected_tcp_ports"]
            )
        ))

    result = tuple(profiles)
    validate_profiles(result)
    return result


def _lock_path(path):
    return path.with_name(path.name + ".lock")


def load_profiles(path=PROFILE_PATH):
    path = Path(path)

    with configuration_lock(_lock_path(path)):
        return _read_profiles(path)


def save_profiles(expected, profiles, path=PROFILE_PATH):
    """Save validated profiles without overwriting stale data."""

    path = Path(path)
    validate_profiles(expected)
    validate_profiles(profiles)

    with configuration_lock(_lock_path(path)):
        current = _read_profiles(path)

        if current != expected:
            raise RuntimeError(
                "Profiles changed externally. Reload before saving."
            )

        if current == profiles:
            return False

        data = {
            "version": 1,
            "profiles": [asdict(p) for p in profiles]
        }

        temporary = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=path.parent,
                delete=False
            ) as handle:
                temporary = Path(handle.name)

                json.dump(data, handle, indent=4)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())

            os.replace(temporary, path)

        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

        return True


def delete_profile(profile, *, confirmed, path=PROFILE_PATH):
    """Remove saved profile metadata."""

    if confirmed is not True:
        raise PermissionError("Profile deletion confirmation required")

    if type(profile) is not EnvironmentProfile:
        raise ValueError("Invalid environment profile")

    if profile.address == DEFAULT_LOCAL_PROFILE.address:
        raise PermissionError("Default localhost profile is protected")

    current = load_profiles(path)

    if profile not in current:
        raise RuntimeError(
            "Profile changed or no longer exists. Refresh profiles."
        )

    candidate = tuple(
        entry for entry in current
        if entry.address != profile.address
    )

    return save_profiles(current, candidate, path)
