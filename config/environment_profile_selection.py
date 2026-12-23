"""Integration between profiles and authorized target selection."""

from dataclasses import dataclass

from config.environment_profiles import EnvironmentProfile

from config.environment_profile_store import (
    PROFILE_PATH,
    load_profiles
)

from config.target_selection import (
    selectable_targets,
    select_authorized_target
)


@dataclass(frozen=True, slots=True)
class ProfileAvailability:
    profile: EnvironmentProfile
    available: bool


def list_profile_availability(path=PROFILE_PATH):
    """Describe profiles and their current selectability."""

    profiles = load_profiles(path)

    addresses = {
        record.address
        for record in selectable_targets()
    }

    return tuple(
        ProfileAvailability(
            profile=profile,
            available=profile.address in addresses
        )
        for profile in profiles
    )


def select_environment_profile(
    expected_profile,
    expected_current,
    *,
    confirmed,
    scanning=False,
    chat_busy=False,
    load_error=None,
    path=PROFILE_PATH
):
    """Delegate profile selection to the authorized workflow."""

    if type(expected_profile) is not EnvironmentProfile:
        raise ValueError("Invalid environment profile")

    if confirmed is not True:
        raise PermissionError(
            "Explicit profile selection confirmation required"
        )

    profiles = load_profiles(path)

    current_profile = next(
        (
            profile for profile in profiles
            if profile.address == expected_profile.address
        ),
        None
    )

    if current_profile != expected_profile:
        raise RuntimeError(
            "Environment profile changed. Refresh profiles."
        )

    record = next(
        (
            target for target in selectable_targets()
            if target.address == expected_profile.address
        ),
        None
    )

    if record is None:
        raise PermissionError(
            "Profile target is not currently authorized"
        )

    return select_authorized_target(
        record,
        expected_current,
        confirmed=confirmed,
        scanning=scanning,
        chat_busy=chat_busy,
        load_error=load_error
    )
