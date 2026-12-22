"""Managed live capture execution."""

import json

from tools.live_capture import capture_packets


def execute_live_capture(
    sink, port, protocol, duration, authorized,
    packet_limit=500, endpoints=None
):

    result = capture_packets(
        port=port,
        protocol=protocol,
        duration=duration,
        authorized=authorized,
        **(
            {"endpoints": endpoints}
            if endpoints is not None
            else {}
        ),
        **(
            {"packet_limit": packet_limit}
            if packet_limit != 500
            else {}
        ),
    )

    if not sink.put((
        "live_result",
        json.dumps(result, allow_nan=False),
    )):
        raise RuntimeError("Live capture event rejected")
