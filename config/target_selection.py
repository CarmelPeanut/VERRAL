"""Authorization-checked assessment target selection."""

from copy import deepcopy
from dataclasses import dataclass
from uuid import uuid4

from config import authorization_manager as auth
from config import pending_enrollment as pending

from config.authorization_review import (
    TargetRecord,
    build_review
)

from config.authorization_review_service import (
    write_review_audit
)

from config.settings_manager import (
    load_settings_strict,
    require_valid_settings,
    save_settings,
    settings_transaction
)

from config.target_validator import validate_scope


@dataclass(frozen=True, slots=True)
class SelectionResult:

    settings: dict
    changed: bool
    completion_audited: bool | None
    still_authorized: bool


def selectable_targets():

    review = build_review(
        auth.load_registry(),
        pending.load_pending()
    )

    return tuple(
        record
        for record in review.active
        if record.enabled
        and validate_scope(record.address)[0]
        and auth.is_authorized(record.address)
    )


def select_authorized_target(
    expected,
    expected_current,
    *,
    confirmed,
    scanning=False,
    chat_busy=False,
    load_error=None
):

    if type(expected) is not TargetRecord:
        raise ValueError("Invalid target selection")

    if type(expected_current) is not str:
        raise ValueError("Invalid current target")

    if confirmed is not True:
        raise PermissionError(
            "Explicit selection confirmation required"
        )

    if type(scanning) is not bool or type(chat_busy) is not bool:
        raise ValueError("Invalid application state")

    if scanning or chat_busy:
        raise RuntimeError(
            "Target selection unavailable during processing"
        )

    if load_error is not None:
        raise RuntimeError(
            "Configuration loading failed"
        )

    with settings_transaction():

        current = load_settings_strict()

        previous = current["security"]["authorized_target"]

        if previous != expected_current:
            raise RuntimeError(
                "Configured target changed. Reload Settings."
            )

        review = build_review(
            auth.load_registry(),
            pending.load_pending()
        )

        selected = next(
            (
                record for record in review.active
                if record.address == expected.address
            ),
            None
        )

        if selected != expected:
            raise RuntimeError(
                "Registry selection changed. Refresh targets."
            )

        if (
            not selected.enabled
            or not validate_scope(selected.address)[0]
            or not auth.is_authorized(selected.address)
        ):
            raise PermissionError(
                "Target is not currently authorized"
            )

        candidate = deepcopy(current)

        candidate["security"]["authorized_target"] = (
            selected.address
        )

        require_valid_settings(candidate)

        if candidate == current:

            return SelectionResult(
                settings=candidate,
                changed=False,
                completion_audited=None,
                still_authorized=True
            )

        details = {
            "operation_id": str(uuid4()),
            "previous_target": previous,
            "requested_target": selected.address
        }

        if not write_review_audit(
            "target_selection_requested",
            details
        ):
            raise RuntimeError(
                "Required selection audit failed"
            )

        if not auth.is_authorized(selected.address):

            write_review_audit(
                "target_selection_blocked",
                details,
                level="WARNING"
            )

            raise PermissionError(
                "Authorization changed before saving"
            )

        try:

            save_settings(candidate)

        except Exception as error:

            write_review_audit(
                "target_selection_write_failed",
                {
                    **details,
                    "error_type": type(error).__name__
                },
                level="ERROR"
            )

            raise

        authorized = auth.is_authorized(selected.address)

        audited = write_review_audit(
            "target_selection_committed",
            {
                **details,
                "still_authorized": authorized
            }
        )

        return SelectionResult(
            settings=candidate,
            changed=True,
            completion_audited=audited,
            still_authorized=authorized
        )



def configured_target_label():

    try:

        target = load_settings_strict()["security"]["authorized_target"]

        if auth.is_authorized(target):
            return target

        return f"{target} (not authorized)"

    except (OSError, ValueError):
        return "Unavailable"
