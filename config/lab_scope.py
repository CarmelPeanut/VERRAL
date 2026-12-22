
from ipaddress import IPv4Address, IPv4Network

from config.target_validator import validate_target
from config.lab_policy import DEFAULT_POLICY, load_lab_policy


LAB_NETWORK = DEFAULT_POLICY.network
LOCALHOST = IPv4Address("127.0.0.1")


def validate_lab_scope(target, *, policy=None):
    """Determine whether an address is eligible for enrollment."""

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

    network = policy.network

    if address not in network:
        return False, "Address is outside the lab network"

    if address == network.network_address:
        return False, "Network address is not allowed"

    if address == network.broadcast_address:
        return False, "Broadcast address is not allowed"

    return True, "Address is eligible for lab enrollment"
