"""Route verification for configured network environments."""

import json
import subprocess

from ipaddress import IPv4Address, IPv4Network

from config.lab_scope import validate_lab_scope
from config.network_environment import NetworkEnvironment


def require_environment_target(environment, target):
    if type(environment) is not NetworkEnvironment:
        raise ValueError("Invalid network environment")

    valid, reason = validate_lab_scope(
        target, policy=environment.policy
    )

    if not valid:
        raise PermissionError(reason)

    if IPv4Address(target) not in environment.policy.network:
        raise PermissionError(
            "Target is outside the selected environment"
        )


def validate_environment_route(environment, target, routes):
    """Validate route evidence without initiating network traffic."""

    require_environment_target(environment, target)

    if (
        type(routes) is not list
        or len(routes) != 1
        or type(routes[0]) is not dict
    ):
        raise PermissionError("Ambiguous network route")

    route = routes[0]

    if (
        route.get("dst") != target
        or route.get("type", "unicast") != "unicast"
        or route.get("dev") != environment.interface
        or route.get("gateway") != environment.gateway
        or "multipath" in route
    ):
        raise PermissionError(
            "Route does not match selected environment"
        )

    source_network = (
        IPv4Network(environment.source_network)
        if environment.mode == "routed"
        else environment.policy.network
    )

    try:
        source = IPv4Address(
            route.get("prefsrc", route.get("src", ""))
        )
    except (ValueError, TypeError) as error:
        raise PermissionError(
            "Invalid route source address"
        ) from error

    if (
        source not in source_network
        or source == source_network.network_address
        or source == source_network.broadcast_address
        or str(source) == target
        or str(source) == environment.gateway
    ):
        raise PermissionError(
            "Unexpected route source address"
        )

    return route


def require_environment_route(environment, target):
    """Inspect the operating system route to a configured endpoint."""

    require_environment_target(environment, target)

    try:
        result = subprocess.run(
            ["ip", "-j", "route", "get", target],
            capture_output=True,
            text=True,
            timeout=5
        )

        if result.returncode != 0:
            raise ValueError("Route lookup failed")

        routes = json.loads(result.stdout)

    except (
        OSError,
        ValueError,
        subprocess.SubprocessError
    ) as error:
        raise PermissionError(
            "Environment route unavailable"
        ) from error

    return validate_environment_route(
        environment, target, routes
    )
