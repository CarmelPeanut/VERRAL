"""Available capture endpoint choices for the GUI."""

from config.authorization_manager import load_registry
from config.lab_policy import load_lab_policy
from config.settings_manager import load_settings_strict

from tools.local_interfaces import discover_local_interfaces
from tools.capture_endpoints import validate_capture_endpoints


def build_capture_options(inventory, policy, registry):

    authorized = {
        entry["address"]
        for entry in registry["targets"]
        if entry["enabled"] is True
    }

    options = {}

    for interface, local in inventory:

        peers = (
            ("127.0.0.1",)
            if local == "127.0.0.1"
            else sorted(authorized - {local, "127.0.0.1"})
        )

        for peer in peers:

            try:
                endpoints = validate_capture_endpoints(
                    interface,
                    local,
                    peer,
                    inventory=inventory,
                    policy=policy,
                    authorization=lambda address: address in authorized
                )

            except (ValueError, PermissionError):
                continue

            label = (
                f"{interface} | {local}"
                if local == peer
                else f"{interface} | {local} <-> {peer}"
            )

            options[label] = endpoints

    return options


def load_capture_options():

    load_settings_strict()

    return build_capture_options(
        discover_local_interfaces(),
        load_lab_policy(),
        load_registry()
    )
