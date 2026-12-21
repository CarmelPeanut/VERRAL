
from ipaddress import IPv4Address


DEFAULT_TARGET = "127.0.0.1"


def validate_target(target):
    """Validate a single IPv4 target address."""

    if not isinstance(target, str):
        return False, "Target must be a string"

    if not target or target != target.strip():
        return False, "Invalid target formatting"

    try:
        address = IPv4Address(target)

    except ValueError:
        return False, "Target must be a single IPv4 address"

    if address.is_unspecified:
        return False, "Unspecified addresses are not allowed"

    if address.is_multicast:
        return False, "Multicast addresses are not allowed"

    if address.is_reserved:
        return False, "Reserved addresses are not allowed"

    if address.is_link_local:
        return False, "Link-local addresses are not allowed"

    return True, "Valid IPv4 address"


def validate_scope(target):
    """Enforce the currently authorized testing scope."""

    valid, reason = validate_target(target)

    if not valid:
        return False, reason

    from config.lab_scope import validate_lab_scope

    return validate_lab_scope(target)


if __name__ == "__main__":

    valid, reason = validate_scope(DEFAULT_TARGET)

    print("Default target:", DEFAULT_TARGET)
    print("Authorized:", valid)
    print("Result:", reason)
