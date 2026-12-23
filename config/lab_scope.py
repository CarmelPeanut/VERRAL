"""Laboratory network scope validation."""

from ipaddress import IPv4Address, IPv4Network

from config.target_validator import validate_target
from config.lab_policy import DEFAULT_POLICY, load_lab_policy


LAB_NETWORK = DEFAULT_POLICY.network
LOCALHOST = IPv4Address("127.0.0.1")


def _validate_scope(
    target, *, policy=None, include_environments=True
):
    valid, reason = validate_target(target)

    if not valid:
        return False, reason

    address = IPv4Address(target)

    if address == LOCALHOST:
        return True, "Localhost is eligible"

    if policy is None:
        try:
            policy = load_lab_policy()
        except (OSError, ValueError):
            return False, "Laboratory policy unavailable"

    networks = [policy.network]

    if include_environments:
        networks.extend(
            environment.policy.network
            for environment in policy.environments
        )

    matches = [
        network for network in networks
        if address in network
    ]

    if not matches:
        return False, "Address is outside the lab network"

    if len(matches) != 1:
        return False, "Ambiguous laboratory network"

    network = matches[0]

    if address == network.network_address:
        return False, "Network address is not allowed"

    if address == network.broadcast_address:
        return False, "Broadcast address is not allowed"

    return True, "Address is eligible for lab enrollment"


def validate_lab_scope(target, *, policy=None):
    return _validate_scope(
        target, policy=policy, include_environments=True
    )


def validate_primary_lab_scope(target, *, policy=None):
    return _validate_scope(
        target, policy=policy, include_environments=False
    )


def find_additional_environment(target, policy):
    valid, reason = validate_target(target)

    if not valid:
        raise ValueError(reason)

    address = IPv4Address(target)

    matches = tuple(
        environment
        for environment in policy.environments
        if address in environment.policy.network
    )

    if len(matches) > 1:
        raise PermissionError("Ambiguous network environment")

    return matches[0] if matches else None
