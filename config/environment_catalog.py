"""Group saved endpoint profiles by network environment."""

from dataclasses import dataclass
from ipaddress import IPv4Address

from config.lab_policy import DEFAULT_POLICY, load_lab_policy

from config.environment_profile_selection import (
    list_profile_availability
)


@dataclass(frozen=True, slots=True)
class EnvironmentGroup:
    label: str
    profiles: tuple


def build_environment_groups(policy, availability):
    localhost = []
    primary = []
    additional = [
        [] for _ in policy.environments
    ]
    unconfigured = []

    for entry in availability:
        address = IPv4Address(entry.profile.address)

        if address == IPv4Address("127.0.0.1"):
            localhost.append(entry)

        elif address in policy.network:
            primary.append(entry)

        else:
            for index, environment in enumerate(
                policy.environments
            ):
                if address in environment.policy.network:
                    additional[index].append(entry)
                    break
            else:
                unconfigured.append(entry)

    primary_name = (
        "VirtualBox Lab"
        if (
            policy.network == DEFAULT_POLICY.network
            and policy.interface == DEFAULT_POLICY.interface
        )
        else "Primary Lab"
    )

    groups = [
        EnvironmentGroup(
            "Localhost",
            tuple(localhost)
        ),
        EnvironmentGroup(
            f"{primary_name} ({policy.network})",
            tuple(primary)
        )
    ]

    for environment, entries in zip(
        policy.environments, additional
    ):
        groups.append(EnvironmentGroup(
            f"{environment.name} ({environment.network})",
            tuple(entries)
        ))

    if unconfigured:
        groups.append(EnvironmentGroup(
            "Unconfigured network",
            tuple(unconfigured)
        ))

    return tuple(groups)


def load_environment_groups():
    return build_environment_groups(
        load_lab_policy(),
        list_profile_availability()
    )
