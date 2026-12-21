"""Execute Purple Team correlation in a managed worker."""

import json

from tools.purple_assessment import run_purple_assessment


def execute_purple(
    sink, report_filename, capture_filename, authorized
):

    result = run_purple_assessment(
        report_filename,
        capture_filename,
        authorized=authorized,
    )

    if not sink.put((
        "purple_result",
        json.dumps(result, allow_nan=False),
    )):
        raise RuntimeError("Purple worker event rejected")
