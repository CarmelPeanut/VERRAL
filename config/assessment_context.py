
from dataclasses import dataclass, replace
from ipaddress import IPv4Address
from datetime import datetime, timezone
from uuid import uuid4

from config.settings_manager import (
    load_settings_strict as load_settings,
    require_valid_settings
)

from config.authorization_manager import is_authorized
from config.target_validator import validate_scope


@dataclass(frozen=True, slots=True)
class AssessmentContext:

    assessment_id: str
    target: str
    model: str
    scanner_timeout: int
    started_at: str
    assessment_mode: str = "general"
    profile_name: str | None = None
    targeted_ports: tuple[int, ...] = ()



def assessment_scope_metadata(context):
    if type(context) is not AssessmentContext:
        raise TypeError("Invalid assessment context")

    if context.assessment_mode == "general":
        if context.profile_name is not None or context.targeted_ports != ():
            raise ValueError("Unexpected general assessment metadata")

        return {"assessment_mode": "general"}

    if context.assessment_mode == "operator_targeted":
        ports = context.targeted_ports

        if (
            context.profile_name is not None
            or type(ports) is not tuple
            or len(ports) != 1
            or type(ports[0]) is not int
            or not 1 <= ports[0] <= 65535
        ):
            raise ValueError("Invalid operator assessment scope")

        return {
            "assessment_mode": "operator_targeted",
            "targeted_tcp_ports": list(ports)
        }

    if context.assessment_mode != "profile_targeted":
        raise ValueError("Invalid assessment mode")

    from config.environment_profiles import EnvironmentProfile

    profile = EnvironmentProfile(
        context.profile_name,
        context.target,
        context.targeted_ports
    )

    if not 1 <= len(profile.expected_tcp_ports) <= 256:
        raise ValueError("Invalid targeted assessment scope")

    return {
        "assessment_mode": "profile_targeted",
        "profile_name": profile.name,
        "targeted_tcp_ports": list(profile.expected_tcp_ports)
    }


def create_assessment_context(settings=None, *, mode="general"):
    """Capture validated assessment configuration."""

    if settings is None:
        settings = load_settings()

    require_valid_settings(settings)

    target = settings["security"]["authorized_target"]

    valid, reason = validate_scope(target)

    if not valid:
        raise PermissionError(reason)

    if not is_authorized(target):
        raise PermissionError(
            "Target is not authorized"
        )

    profile_name = None
    targeted_ports = ()

    if mode not in ("general", "profile_targeted"):
        raise ValueError("Invalid assessment mode")

    if mode == "profile_targeted":
        from config.environment_profile_store import load_profiles

        profile = next(
            (
                profile for profile in load_profiles()
                if profile.address == target
            ),
            None
        )

        if profile is None:
            raise ValueError("Target has no saved environment profile")

        if not 1 <= len(profile.expected_tcp_ports) <= 256:
            raise ValueError("Profile has no valid targeted port scope")

        profile_name = profile.name
        targeted_ports = profile.expected_tcp_ports

    return AssessmentContext(
        assessment_id=str(uuid4()),
        target=target,
        model=settings["ai"]["model"],
        scanner_timeout=settings["scanner"]["timeout"],
        assessment_mode=mode,
        profile_name=profile_name,
        targeted_ports=targeted_ports,
        started_at=datetime.now(
            timezone.utc
        ).isoformat()
    )


def create_operator_assessment_context(target, port, settings=None):
    """Create an assessment for an explicit operator request."""

    if type(target) is not str or str(IPv4Address(target)) != target:
        raise ValueError("Invalid IPv4 target")

    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("Invalid TCP port")

    context = create_assessment_context(settings)

    if context.target != target:
        raise PermissionError(
            "Requested target differs from the configured assessment target"
        )

    context = replace(
        context,
        assessment_mode="operator_targeted",
        targeted_ports=(port,)
    )

    assessment_scope_metadata(context)
    return context
