"""Descriptive environment profiles for VERRAL."""

from dataclasses import dataclass
from ipaddress import IPv4Address


@dataclass(frozen=True, slots=True)
class EnvironmentProfile:
    name: str
    address: str
    expected_tcp_ports: tuple[int, ...] = ()

    def __post_init__(self):
        if (
            type(self.name) is not str
            or not self.name.strip()
            or len(self.name) > 80
            or not self.name.isprintable()
            or self.name != self.name.strip()
        ):
            raise ValueError("Invalid profile name")

        if type(self.address) is not str:
            raise ValueError("Invalid target address")

        try:
            address = IPv4Address(self.address)
        except ValueError as error:
            raise ValueError(
                "Profile requires a valid IPv4 address"
            ) from error

        if str(address) != self.address:
            raise ValueError("Noncanonical IPv4 address")

        ports = self.expected_tcp_ports

        if type(ports) is not tuple:
            raise ValueError("Expected ports must be a tuple")

        if any(
            type(port) is not int or not 1 <= port <= 65535
            for port in ports
        ):
            raise ValueError("Invalid TCP port")

        if len(set(ports)) != len(ports):
            raise ValueError("Duplicate TCP ports")

    @property
    def perspective(self) -> str:
        """Describe the endpoint relative to this system."""
        if IPv4Address(self.address).is_loopback:
            return "local"
        return "remote"


DEFAULT_LOCAL_PROFILE = EnvironmentProfile(
    name="Localhost",
    address="127.0.0.1"
)
