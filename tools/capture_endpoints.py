"""Validate locally assigned capture endpoints."""

from dataclasses import dataclass

from config.lab_scope import validate_primary_lab_scope as validate_lab_scope


from config.lab_scope import find_additional_environment
from config.environment_route import require_environment_route


@dataclass(frozen=True, slots=True)
class CaptureEndpoints:
    interface: str
    local_address: str
    peer_address: str


def validate_capture_endpoints(
    interface,
    local_address,
    peer_address,
    *,
    inventory,
    policy,
    authorization
):

    if type(interface) is not str or type(local_address) is not str:
        raise ValueError("Invalid capture endpoint")

    if (interface, local_address) not in inventory:
        raise PermissionError("Capture endpoint is not locally assigned")

    if policy.environments and type(peer_address) is str:
        environment = find_additional_environment(
            peer_address, policy
        )

        if environment is not None:
            if (
                interface != environment.interface
                or local_address == peer_address
                or local_address == "127.0.0.1"
            ):
                raise PermissionError(
                    "Invalid environment capture endpoint"
                )

            if authorization(peer_address) is not True:
                raise PermissionError(
                    "Peer endpoint is not authorized"
                )

            if (
                environment.mode == "direct"
                and authorization(local_address) is not True
            ):
                raise PermissionError(
                    "Local endpoint is not authorized"
                )

            route = require_environment_route(
                environment, peer_address
            )

            source = route.get(
                "prefsrc", route.get("src", "")
            )

            if source != local_address:
                raise PermissionError(
                    "Capture source differs from verified route"
                )

            return CaptureEndpoints(
                interface,
                local_address,
                peer_address
            )

    if authorization(local_address) is not True:
        raise PermissionError("Local endpoint is not authorized")

    if local_address == "127.0.0.1":

        if interface != "lo":
            raise PermissionError("Invalid loopback interface")

        if peer_address not in (None, "127.0.0.1"):
            raise PermissionError("Invalid loopback peer")

        return CaptureEndpoints(
            interface,
            local_address,
            "127.0.0.1"
        )

    if interface != policy.interface:
        raise PermissionError("Interface is outside configured lab scope")

    if not validate_lab_scope(local_address, policy=policy)[0]:
        raise PermissionError("Local endpoint outside laboratory scope")

    if (
        type(peer_address) is not str
        or peer_address in (local_address, "127.0.0.1")
    ):
        raise ValueError("Specify an authorized laboratory peer")

    if not validate_lab_scope(peer_address, policy=policy)[0]:
        raise PermissionError("Peer outside laboratory scope")

    if authorization(peer_address) is not True:
        raise PermissionError("Peer endpoint is not authorized")

    return CaptureEndpoints(
        interface,
        local_address,
        peer_address
    )
