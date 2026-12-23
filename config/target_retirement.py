"""Audited retirement of disabled assessment targets."""

from dataclasses import dataclass
from uuid import uuid4

from config import authorization_manager as auth
from config import pending_enrollment as pending

from config.authorization_review import TargetRecord, build_review
from config.authorization_review_service import write_review_audit
from config.settings_manager import load_settings_strict
from config.target_validator import DEFAULT_TARGET


@dataclass(frozen=True, slots=True)
class RetirementResult:
    address: str
    completion_audited: bool


def retire_disabled_target(
    expected,
    *,
    confirmed,
    reason,
    scanning=False,
    chat_busy=False
):
    if type(expected) is not TargetRecord:
        raise ValueError("Invalid selected target")

    if confirmed is not True:
        raise PermissionError("Explicit retirement confirmation required")

    if type(scanning) is not bool or type(chat_busy) is not bool:
        raise ValueError("Invalid application state")

    if scanning or chat_busy:
        raise RuntimeError("Cannot retire targets during processing")

    if (
        type(reason) is not str
        or not reason.strip()
        or len(reason.strip()) > 500
    ):
        raise ValueError("Valid retirement reason required")

    if expected.address == DEFAULT_TARGET:
        raise PermissionError("Default localhost target is protected")

    with pending.pending_registry_transaction():
        review = build_review(
            auth.load_registry(),
            pending.load_pending()
        )

        record = next(
            (
                item for item in review.active
                if item.address == expected.address
            ),
            None
        )

        if record != expected:
            raise RuntimeError(
                "Target changed. Refresh the registry."
            )

        if record.enabled:
            raise PermissionError(
                "Disable the target before retiring it"
            )

        settings = load_settings_strict()

        if (
            settings["security"]["authorized_target"]
            == record.address
        ):
            raise PermissionError(
                "Select another authorized target first"
            )

        candidate = review.active_registry()

        candidate["targets"] = [
            entry for entry in candidate["targets"]
            if entry["address"] != record.address
        ]

        if not auth.validate_registry(candidate):
            raise ValueError("Invalid retirement registry")

        details = {
            "operation_id": str(uuid4()),
            "address": record.address,
            "name": record.name,
            "reason": reason.strip()
        }

        if not write_review_audit(
            "target_retirement_requested",
            details
        ):
            raise RuntimeError("Required retirement audit failed")

        try:
            auth.save_registry(candidate)

        except Exception as error:
            write_review_audit(
                "target_retirement_failed",
                {
                    **details,
                    "error_type": type(error).__name__
                },
                level="ERROR"
            )

            raise

        audited = write_review_audit(
            "target_retirement_committed",
            details
        )

        return RetirementResult(
            address=record.address,
            completion_audited=audited
        )
