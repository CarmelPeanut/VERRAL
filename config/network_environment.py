"""Descriptive configuration for direct and routed lab networks."""

from dataclasses import dataclass
from ipaddress import IPv4Address

from config.lab_policy import validate_lab_policy


@dataclass(frozen=True, slots=True)
class NetworkEnvironment:
    name: str
    network: str
    interface: str
    source_network: str | None = None
    gateway: str | None = None

    def __post_init__(self):
        if (
            type(self.name) is not str
            or not self.name.strip()
            or len(self.name) > 80
            or not self.name.isprintable()
            or self.name != self.name.strip()
        ):
            raise ValueError("Invalid environment name")

        policy = self.policy

        if str(policy.network) != self.network:
            raise ValueError("Noncanonical destination network")

        if self.gateway is None:
            if self.source_network is not None:
                raise ValueError(
                    "Direct environments do not require "
                    "a separate source network"
                )
            return

        if (
            type(self.gateway) is not str
            or type(self.source_network) is not str
        ):
            raise ValueError(
                "Routed environments require a gateway "
                "and source network"
            )

        source_policy = validate_lab_policy({
            "version": 1,
            "network": self.source_network,
            "interface": self.interface
        })

        source = source_policy.network
        gateway = IPv4Address(self.gateway)

        if str(source) != self.source_network:
            raise ValueError("Noncanonical source network")

        if source.overlaps(policy.network):
            raise ValueError(
                "Routed source and destination networks overlap"
            )

        if (
            gateway not in source
            or gateway == source.network_address
            or gateway == source.broadcast_address
        ):
            raise ValueError("Invalid environment gateway")

    @property
    def mode(self):
        return "direct" if self.gateway is None else "routed"

    @property
    def policy(self):
        return validate_lab_policy({
            "version": 1,
            "network": self.network,
            "interface": self.interface
        })
