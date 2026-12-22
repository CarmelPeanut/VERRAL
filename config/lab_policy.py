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


DEFAULT_POLICY = LabPolicy(
    network=IPv4Network("192.168.56.0/24"),
    interface="enp0s8"
)


def validate_lab_policy(data):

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


def load_lab_policy():

    try:
        with POLICY_FILE.open("r", encoding="utf-8") as handle:
            data = load_strict_json(handle)

    except FileNotFoundError:
        return DEFAULT_POLICY

    return validate_lab_policy(data)
