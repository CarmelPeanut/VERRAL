"""Discover locally assigned IPv4 addresses."""

import json
import subprocess

from ipaddress import IPv4Address


def parse_interfaces(data):

    if not isinstance(data, list):
        raise ValueError("Invalid interface inventory")

    interfaces = []

    for interface in data:

        if not isinstance(interface, dict):
            raise ValueError("Invalid interface record")

        name = interface.get("ifname")

        if not isinstance(name, str) or not name:
            raise ValueError("Invalid interface name")

        for entry in interface.get("addr_info", []):

            if entry.get("family") != "inet":
                continue

            address = str(IPv4Address(entry["local"]))

            interfaces.append((name, address))

    return tuple(dict.fromkeys(interfaces))


def discover_local_interfaces():

    result = subprocess.run(
        ["ip", "-j", "-4", "addr", "show"],
        capture_output=True,
        text=True,
        timeout=5,
        check=True
    )

    return parse_interfaces(json.loads(result.stdout))
