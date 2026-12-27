"""Execute offline traffic analysis outside the GUI thread."""

import json

from tools.traffic_assessment import run_offline_assessment


def execute_traffic(
    sink, filename, authorized, expected_sha256=None
):

    result = run_offline_assessment(
        filename,
        authorized=authorized,
        **(
            {"expected_sha256": expected_sha256}
            if expected_sha256 is not None else {}
        ),
    )

    published = sink.put((
        "traffic_result",
        json.dumps(result, allow_nan=False),
    ))

    if not published:
        raise RuntimeError("Traffic worker event rejected")
