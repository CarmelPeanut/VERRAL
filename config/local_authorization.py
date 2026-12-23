"""Single-action authorization of eligible local interfaces."""

from dataclasses import dataclass

from config.lab_policy import load_lab_policy
from config.lab_scope import validate_primary_lab_scope as validate_lab_scope
from config.authorization_manager import is_authorized
from config.quick_authorization import quick_authorize
from tools.local_interfaces import discover_local_interfaces


@dataclass(frozen=True, slots=True)
class LocalAuthorizationResult:
    authorized: tuple
    already_authorized: tuple
    error: str | None = None


def eligible_local_targets():

    policy = load_lab_policy()

    targets = []

    for interface, address in discover_local_interfaces():

        if interface == "lo" and address == "127.0.0.1":
            targets.append((interface, address))
            continue

        if (
            interface == policy.interface
            and validate_lab_scope(address, policy=policy)[0]
        ):
            targets.append((interface, address))

    return tuple(sorted(set(targets)))


def authorize_local_interfaces(
    expected,
    *,
    confirmed,
    scanning=False,
    chat_busy=False
):

    if confirmed is not True:
        raise PermissionError("Local interface permission required")

    if type(scanning) is not bool or type(chat_busy) is not bool:
        raise ValueError("Invalid application state")

    if scanning or chat_busy:
        raise RuntimeError("Application is busy")

    current = eligible_local_targets()

    if tuple(expected) != current:
        raise RuntimeError("Local addresses changed. Refresh the list.")

    approved = []
    existing = []

    for interface, address in current:

        if is_authorized(address):
            existing.append(address)
            continue

        try:

            if (interface, address) not in eligible_local_targets():
                raise RuntimeError("Local interface changed")

            result = quick_authorize(
                address,
                f"Local interface {interface}",
                confirmed=True,
                reason="Operator authorized locally assigned interface",
                select=False,
                scanning=scanning,
                chat_busy=chat_busy
            )

            if not result.authorized or not result.completion_audited:
                raise RuntimeError(
                    result.error or "Authorization incomplete"
                )

            approved.append(address)

        except (OSError, ValueError, RuntimeError, TypeError) as error:

            return LocalAuthorizationResult(
                tuple(approved),
                tuple(existing),
                f"{address}: {error}"
            )

    return LocalAuthorizationResult(
        tuple(approved),
        tuple(existing)
    )
