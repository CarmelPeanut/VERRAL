"""Build a validated laboratory policy from GUI drafts."""

from dataclasses import asdict

from config.lab_policy import validate_lab_policy
from config.network_environment import NetworkEnvironment


def build_policy_draft(network, interface, environments=()):
    if type(environments) is not tuple:
        raise ValueError("Environments must be a tuple")

    if any(
        type(environment) is not NetworkEnvironment
        for environment in environments
    ):
        raise ValueError("Invalid network environment")

    data = {
        "version": 1,
        "network": network,
        "interface": interface
    }

    if environments:
        data["version"] = 2
        data["environments"] = [
            asdict(environment)
            for environment in environments
        ]

    validate_lab_policy(data)

    return data
