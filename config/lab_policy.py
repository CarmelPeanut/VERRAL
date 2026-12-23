"""Configurable laboratory network policy."""

import re

from dataclasses import dataclass
from ipaddress import IPv4Network
from pathlib import Path

from config.strict_json import load_strict_json


POLICY_FILE = Path(__file__).resolve().parent / "lab_policy.json"

PRIVATE_NETWORKS = (
    IPv4Network("10.0.0.0/8"),
    IPv4Network("172.16.0.0/12"),
    IPv4Network("192.168.0.0/16")
)


@dataclass(frozen=True, slots=True)
class LabPolicy:
    network: IPv4Network
    interface: str
    environments: tuple = ()


DEFAULT_POLICY = LabPolicy(
    network=IPv4Network("192.168.56.0/24"),
    interface="enp0s8"
)


def validate_lab_policy(data):
    if type(data) is dict and data.get("version") == 2:
        return validate_multi_environment_policy(data)

    return validate_legacy_lab_policy(data)


def validate_legacy_lab_policy(data):

    if type(data) is not dict:
        raise ValueError("Invalid laboratory policy")

    if set(data) != {"version", "network", "interface"}:
        raise ValueError("Invalid policy fields")

    if type(data["version"]) is not int or data["version"] != 1:
        raise ValueError("Unsupported policy version")

    if type(data["network"]) is not str or "/" not in data["network"]:
        raise ValueError("IPv4 network required")

    network = IPv4Network(data["network"], strict=True)

    if not any(
        network.subnet_of(private)
        for private in PRIVATE_NETWORKS
    ):
        raise ValueError("Private laboratory network required")

    if not 24 <= network.prefixlen <= 30:
        raise ValueError("Laboratory network must be /24 through /30")

    interface = data["interface"]

    if (
        type(interface) is not str
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,14}", interface)
        or interface in {"lo", "any"}
    ):
        raise ValueError("Invalid laboratory interface")

    return LabPolicy(network, interface)


def validate_multi_environment_policy(data):
    from config.network_environment import NetworkEnvironment

    if set(data) != {
        "version", "network", "interface", "environments"
    }:
        raise ValueError("Invalid multi-environment policy fields")

    if type(data["version"]) is not int or data["version"] != 2:
        raise ValueError("Unsupported policy version")

    primary = validate_legacy_lab_policy({
        "version": 1,
        "network": data["network"],
        "interface": data["interface"]
    })

    entries = data["environments"]

    if type(entries) is not list or not 1 <= len(entries) <= 16:
        raise ValueError("Invalid environment count")

    networks = [primary.network]
    names = set()
    environments = []

    for entry in entries:
        if type(entry) is not dict or set(entry) != {
            "name", "network", "interface",
            "source_network", "gateway"
        }:
            raise ValueError("Invalid environment fields")

        environment = NetworkEnvironment(**entry)
        network = environment.policy.network
        name = environment.name.casefold()

        if name in names:
            raise ValueError("Duplicate environment name")

        if any(network.overlaps(other) for other in networks):
            raise ValueError("Overlapping environment networks")

        names.add(name)
        networks.append(network)
        environments.append(environment)

    return LabPolicy(
        primary.network,
        primary.interface,
        tuple(environments)
    )


def serialize_lab_policy(policy):
    from dataclasses import asdict

    data = {
        "version": 1,
        "network": str(policy.network),
        "interface": policy.interface
    }

    if policy.environments:
        data["version"] = 2
        data["environments"] = [
            asdict(environment)
            for environment in policy.environments
        ]

    validate_lab_policy(data)
    return data


def load_lab_policy():

    try:
        with POLICY_FILE.open("r", encoding="utf-8") as handle:
            data = load_strict_json(handle)

    except FileNotFoundError:
        return DEFAULT_POLICY

    return validate_lab_policy(data)
