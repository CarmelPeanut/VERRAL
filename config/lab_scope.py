
from ipaddress import IPv4Address, IPv4Network

from config.target_validator import validate_target


LAB_NETWORK = IPv4Network("192.168.56.0/24")
LOCALHOST = IPv4Address("127.0.0.1")


def validate_lab_scope(target):
    """Determine whether an address is eligible for enrollment."""

    valid, reason = validate_target(target)

    if not valid:
        return False, reason

    address = IPv4Address(target)

    if address == LOCALHOST:
        return True, "Localhost is eligible"

    if address not in LAB_NETWORK:
        return False, "Address is outside the lab network"

    if address == LAB_NETWORK.network_address:
        return False, "Network address is not allowed"

    if address == LAB_NETWORK.broadcast_address:
        return False, "Broadcast address is not allowed"

    return True, "Address is eligible for lab enrollment"
