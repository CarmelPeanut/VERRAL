"""Verify that a selected lab target uses the expected route."""

import json
import subprocess

from ipaddress import IPv4Address

from config.lab_scope import LAB_NETWORK, validate_lab_scope
from config.lab_policy import DEFAULT_POLICY, load_lab_policy


from config.lab_scope import find_additional_environment
from config.environment_route import require_environment_route


LAB_INTERFACE = DEFAULT_POLICY.interface


def require_lab_route(target):

    try:
        policy = (
            DEFAULT_POLICY
            if target == "127.0.0.1"
            else load_lab_policy()
        )
    except (OSError, ValueError) as error:
        raise PermissionError(
            "Laboratory policy unavailable"
        ) from error

    valid, reason = validate_lab_scope(target, policy=policy)

    if not valid:
        raise PermissionError(reason)

    if target == "127.0.0.1":
        return

    environment = find_additional_environment(target, policy)

    if environment is not None:
        require_environment_route(environment, target)
        return environment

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

        if not isinstance(routes, list) or len(routes) != 1:
            raise ValueError("Ambiguous route")

        route = routes[0]

        source = route.get(
            "prefsrc",
            route.get("src", "")
        )

        # A locally assigned address does not leave the VM.

        if (
            route.get("type") == "local"
            and route.get("dev") == "lo"
            and source == target
        ):
            return

        if (
            route.get("dev") != policy.interface
            or route.get("gateway") is not None
            or IPv4Address(source) not in policy.network
        ):
            raise ValueError("Unexpected laboratory route")

    except (
        OSError,
        ValueError,
        TypeError,
        AttributeError,
        subprocess.SubprocessError
    ) as error:

        raise PermissionError(
            "Expected host-only laboratory route unavailable"
        ) from error
