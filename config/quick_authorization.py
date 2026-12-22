"""Single-confirmation authorization workflow."""

from dataclasses import dataclass
from uuid import uuid4

from config import authorization_manager as auth
from config import pending_enrollment as pending

from config.authorization_review import Decision, TargetRecord
from config.authorization_review_service import (
    commit_pending_review,
    write_review_audit
)

from config.target_activation import set_target_enabled
from config.target_selection import select_authorized_target
from config.settings_manager import load_settings_strict
from config.target_validator import validate_scope


@dataclass(frozen=True, slots=True)
class QuickAuthorizationResult:
    record: TargetRecord
    authorized: bool
    selected: bool
    completion_audited: bool
    error: str | None = None


def find_record(registry, address):

    return next(
        (
            TargetRecord(**entry)
            for entry in registry["targets"]
            if entry["address"] == address
        ),
        None
    )


def quick_authorize(
    address,
    name,
    *,
    confirmed,
    reason,
    select=False,
    scanning=False,
    chat_busy=False
):

    if confirmed is not True:
        raise PermissionError("Explicit assessment permission required")

    if any(
        type(flag) is not bool
        for flag in (select, scanning, chat_busy)
    ):
        raise ValueError("Invalid application state")

    if scanning or chat_busy:
        raise RuntimeError("Application is busy")

    if (
        not isinstance(name, str)
        or not name.strip()
        or len(name.strip()) > 100
    ):
        raise ValueError("Valid target name required")

    if (
        not isinstance(reason, str)
        or not reason.strip()
        or len(reason.strip()) > 500
    ):
        raise ValueError("Valid authorization reason required")

    valid, explanation = validate_scope(address)

    if not valid:
        raise PermissionError(explanation)

    current_settings = load_settings_strict()

    previous_target = current_settings["security"]["authorized_target"]

    details = {
        "operation_id": str(uuid4()),
        "address": address,
        "name": name.strip(),
        "reason": reason.strip(),
        "select_target": select
    }

    with pending.pending_registry_transaction():

        record = find_record(auth.load_registry(), address)
        waiting = find_record(pending.load_pending(), address)

        if record is not None and waiting is not None:
            raise RuntimeError("Interrupted approval requires recovery")

        if not write_review_audit(
            "quick_authorization_requested",
            details
        ):
            raise RuntimeError("Required authorization audit failed")

        if record is None:

            if waiting is None:

                waiting = TargetRecord(
                    **pending.enroll_pending(
                        address,
                        name.strip(),
                        True
                    )
                )

            reviewed = commit_pending_review(
                waiting,
                Decision.APPROVE,
                confirmed=True,
                reason=reason
            )

            record = find_record(auth.load_registry(), address)

            if record is None:
                raise RuntimeError("Approved target unavailable")

            if reviewed.completion_audited is not True:
                return QuickAuthorizationResult(
                    record, False, False, False,
                    "Approval saved; completion audit failed."
                )

        if not record.enabled:

            activation = set_target_enabled(
                record,
                True,
                confirmed=True,
                reason=reason
            )

            record = activation.after

            if activation.completion_audited is not True:
                return QuickAuthorizationResult(
                    record,
                    auth.is_authorized(address),
                    False,
                    False,
                    "Activation saved; completion audit failed."
                )

        authorized = auth.is_authorized(address)

    if not authorized:
        return QuickAuthorizationResult(
            record, False, False, False,
            "Target authorization unavailable."
        )

    selected = False

    if select:

        try:

            selection = select_authorized_target(
                record,
                previous_target,
                confirmed=True
            )

            if (
                not selection.still_authorized
                or selection.completion_audited is False
            ):
                return QuickAuthorizationResult(
                    record,
                    auth.is_authorized(address),
                    False,
                    False,
                    "Target selection requires attention."
                )

            selected = True

        except (OSError, ValueError, RuntimeError, TypeError) as error:
            return QuickAuthorizationResult(
                record,
                auth.is_authorized(address),
                False,
                False,
                f"Target authorized; selection failed: {error}"
            )

    authorized = auth.is_authorized(address)

    if not authorized:
        return QuickAuthorizationResult(
            record, False, False, False,
            "Authorization changed during the workflow."
        )

    audited = write_review_audit(
        "quick_authorization_completed",
        details
    )

    return QuickAuthorizationResult(
        record,
        authorized,
        selected,
        audited,
        None if audited else "Completion audit failed."
    )
