
from collections import Counter
from math import isfinite


def calculate_statistics(records):

    severity = Counter(
        record["level"] for record in records
    )

    events = Counter(
        record["event"] for record in records
    )

    components = Counter(
        record["component"] for record in records
    )

    completed = 0
    limited = 0
    unknown_status = 0
    durations = []

    for record in records:

        if record["event"] != "assessment_completed":
            continue

        details = record["details"]
        status = details.get("status")

        if status == "Assessment complete":
            completed += 1

        elif status == "Complete with limitations":
            limited += 1

        else:
            unknown_status += 1

        duration = details.get("duration_seconds")

        if (
            type(duration) in (int, float)
            and isfinite(duration)
            and duration >= 0
        ):
            durations.append(duration)

    average_duration = (
        round(sum(durations) / len(durations), 2)
        if durations else None
    )

    ai_completed = events["analysis_completed"]
    ai_failed = events["analysis_failed"]

    ai_outcomes = ai_completed + ai_failed

    ai_success_rate = (
        round(ai_completed / ai_outcomes * 100, 2)
        if ai_outcomes else None
    )

    return {
        "total_events": len(records),
        "info_count": severity["INFO"],
        "warning_count": severity["WARNING"],
        "error_count": severity["ERROR"],
        "assessments_started": events["assessment_started"],
        "assessments_completed": events["assessment_completed"],
        "assessments_normal": completed,
        "assessments_limited": limited,
        "assessments_unknown_status": unknown_status,
        "assessments_failed": events["assessment_failed"],
        "ai_completed": ai_completed,
        "ai_failed": ai_failed,
        "ai_success_rate": ai_success_rate,
        "average_assessment_duration": average_duration,
        "duration_sample_count": len(durations),
        "reports_saved": events["reports_saved"],
        "authorization_granted": events["scan_authorization_granted"],
        "authorization_denied": events["scan_authorization_denied"],
        "requests_rejected": events["request_rejected"],
        "severity_counts": dict(severity),
        "component_counts": dict(components),
        "event_counts": dict(events)
    }


if __name__ == "__main__":

    import json
    from activity_reader import read_activity

    records, invalid = read_activity()

    statistics = calculate_statistics(records)
    statistics["invalid_records"] = invalid

    print("Activity statistics initialized")
    print(json.dumps(statistics, indent=4))
