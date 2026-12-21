from config.strict_json import loads_strict_json
from tools.audit_validator import validate_record


import json
from pathlib import Path

LOG_FILE = (
    Path(__file__).resolve().parents[1]
    / "logs"
    / "activity.jsonl"
)

REQUIRED_FIELDS = {
    "timestamp",
    "level",
    "component",
    "event",
    "details"
}

ALLOWED_LEVELS = {"INFO", "WARNING", "ERROR"}


def read_activity(log_file=LOG_FILE):

    records = []
    invalid_records = 0

    log_file = Path(log_file)

    try:
        file = log_file.open("rb")

    except FileNotFoundError:
        return records, invalid_records

    with file:

        for raw_line in file:

            try:

                line = raw_line.decode("utf-8")

                if not line.strip():
                    continue

                record = loads_strict_json(line)

                validate_record(record)

                records.append(record)

            except (
                ValueError,
                TypeError,
                RecursionError,
                OverflowError
            ):

                invalid_records += 1

    records.reverse()

    return records, invalid_records


if __name__ == "__main__":
    records, invalid = read_activity()

    print("Activity reader initialized")
    print("Valid records:", len(records))
    print("Invalid records:", invalid)

    if records:
        print("\nMost recent activity:")
        print(json.dumps(records[0], indent=4))
