"""Validate dedicated local and private-network AI server endpoints."""

from ipaddress import ip_address, ip_network
from urllib.parse import urlsplit


PRIVATE_NETWORKS = (
    ip_network("10.0.0.0/8"),
    ip_network("172.16.0.0/12"),
    ip_network("192.168.0.0/16"),
    ip_network("127.0.0.0/8"),
    ip_network("fc00::/7"),
    ip_network("::1/128"),
)


def require_local_ai_endpoint(endpoint):
    if not isinstance(endpoint, str) or not endpoint:
        raise ValueError("AI endpoint is required")

    if any(
        c.isspace() or ord(c) < 32 or ord(c) == 127
        for c in endpoint
    ):
        raise ValueError("Invalid endpoint formatting")

    parsed = urlsplit(endpoint)

    if (
        parsed.scheme not in ("http", "https")
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.path not in ("", "/")
        or "?" in endpoint
        or "#" in endpoint
        or parsed.netloc.endswith(":")
    ):
        raise ValueError("Invalid AI server URL")

    if parsed.port is not None and not 1 <= parsed.port <= 65535:
        raise ValueError("Invalid AI server port")

    host = parsed.hostname

    if host == "localhost":
        return endpoint

    try:
        address = ip_address(host)

    except ValueError:
        raise ValueError(
            "Use localhost or a private IP address"
        ) from None

    if any(address in network for network in PRIVATE_NETWORKS):
        return endpoint

    raise ValueError("AI server must be local or private-network")
