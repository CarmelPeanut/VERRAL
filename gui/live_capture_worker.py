"""Managed live capture execution."""

import json

from tools.live_capture import capture_packets


def execute_live_capture(
    sink, port, protocol, duration, authorized
):

    result = capture_packets(
        port=port,
        protocol=protocol,
        duration=duration,
        authorized=authorized,
    )

    if not sink.put((
        "live_result",
        json.dumps(result, allow_nan=False),
    )):
        raise RuntimeError("Live capture event rejected")
