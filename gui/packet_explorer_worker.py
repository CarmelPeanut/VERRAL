"""Background execution of authorized packet exploration."""

import json

from tools.packet_exploration import run_packet_exploration


def execute_packet_explorer(sink, filename, authorized):
    result = run_packet_exploration(
        filename,
        authorized=authorized
    )

    if not sink.put((
        "explorer_result",
        json.dumps(result, allow_nan=False)
    )):
        raise RuntimeError("Packet explorer event rejected")
