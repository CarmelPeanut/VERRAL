"""Execute offline traffic analysis outside the GUI thread."""

import json

from tools.traffic_assessment import run_offline_assessment


def execute_traffic(sink, filename, authorized):

    result = run_offline_assessment(
        filename,
        authorized=authorized,
    )

    published = sink.put((
        "traffic_result",
        json.dumps(result, allow_nan=False),
    ))

    if not published:
        raise RuntimeError("Traffic worker event rejected")
