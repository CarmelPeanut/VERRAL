"""Protected target activation and deactivation."""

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

from config.settings_manager import load_settings_strict
from config.target_validator import DEFAULT_TARGET


@dataclass(frozen=True, slots=True)
class ActivationResult:

    operation_id: str
    before: TargetRecord
    after: TargetRecord
    completion_audited: bool


def set_target_enabled(
    expected,
    enabled,
    *,
    confirmed,
    reason
):

    if type(expected) is not TargetRecord:
        raise ValueError("Invalid selected target")

    if type(enabled) is not bool:
        raise ValueError("Invalid activation state")

    if confirmed is not True:
        raise PermissionError(
            "Explicit activation confirmation required"
        )

    if (
        not isinstance(reason, str)
        or not reason.strip()
        or len(reason.strip()) > 500
    ):
        raise ValueError("Invalid activation reason")

    with pending.pending_registry_transaction():

        active_registry = auth.load_registry()

        review = build_review(
            active_registry,
            pending.load_pending()
        )

        selected = next(
            (
                record for record in review.active
                if record.address == expected.address
            ),
            None
        )

        if selected is None:
            raise ValueError("Approved target not found")

        if selected != expected:
            raise RuntimeError(
                "Target changed. Refresh registry."
            )

        if selected.enabled is enabled:
            raise ValueError("Target already in requested state")

        if not enabled:

            if selected.address == DEFAULT_TARGET:
                raise PermissionError(
                    "Localhost recovery target is protected"
                )

            settings = load_settings_strict()

            if (
                settings["security"]["authorized_target"]
                == selected.address
            ):
                raise PermissionError(
                    "Select another authorized target first"
                )

        updated = TargetRecord(
            address=selected.address,
            name=selected.name,
            enabled=enabled
        )

        candidate = review.active_registry()

        for entry in candidate["targets"]:

            if entry["address"] == selected.address:
                entry["enabled"] = enabled

        if not auth.validate_registry(candidate):
            raise PermissionError(
                "Activation blocked by current scope policy"
            )

        operation_id = str(uuid4())

        details = {
            "operation_id": operation_id,
            "address": selected.address,
            "name": selected.name,
            "previous_enabled": selected.enabled,
            "requested_enabled": enabled,
            "reason": reason.strip()
        }

        if not write_review_audit(
            "target_activation_requested",
            details
        ):
            raise RuntimeError(
                "Required activation audit failed"
            )

        try:

            auth.save_registry(candidate)

        except Exception as error:

            write_review_audit(
                "target_activation_write_failed",
                {
                    **details,
                    "error_type": type(error).__name__
                },
                level="ERROR"
            )

            raise

        audited = write_review_audit(
            "target_activation_committed",
            details
        )

        return ActivationResult(
            operation_id=operation_id,
            before=selected,
            after=updated,
            completion_audited=audited
        )
