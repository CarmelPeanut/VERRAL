"""Suggest capture settings from saved endpoint profiles."""


def suggest_profile_port(target, profiles):
    profile = next(
        (
            profile for profile in profiles
            if profile.address == target
        ),
        None
    )

    if (
        profile is not None
        and len(profile.expected_tcp_ports) == 1
    ):
        return profile.expected_tcp_ports[0]

    return None


def suggest_capture_endpoint(options, target, profiles):
    matches = [
        label
        for label, endpoint in options.items()
        if endpoint.peer_address == target
    ]

    if len(matches) != 1:
        return None, None

    return matches[0], suggest_profile_port(target, profiles)
