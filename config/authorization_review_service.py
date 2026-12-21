"""Transactional authorization review operations."""

from dataclasses import dataclass
from uuid import uuid4

from config import authorization_manager as auth
from config import pending_enrollment as pending

from config.authorization_review import (
    Decision,
    ReviewPlan,
    TargetRecord,
    build_review,
    plan_pending_decision
)

from tools.activity_logger import log_event


@dataclass(frozen=True, slots=True)
class ReviewResult:

    review_id: str
    plan: ReviewPlan
    completion_audited: bool


def load_review():

    with pending.pending_registry_transaction():

        return build_review(
            auth.load_registry(),
            pending.load_pending()
        )


def write_review_audit(event, details, level="INFO"):

    try:

        return log_event(
            event,
            "authorization",
            level=level,
            details=details
        ) is True

    except Exception:
        return False


def commit_pending_review(
    expected,
    decision,
    *,
    confirmed,
    reason
):

    if type(decision) is not Decision:
        raise ValueError("Invalid review decision")

    with pending.pending_registry_transaction():

        active_registry = auth.load_registry()
        pending_registry = pending.load_pending()

        plan = plan_pending_decision(
            active_registry,
            pending_registry,
            expected,
            decision,
            confirmed=confirmed,
            reason=reason
        )

        review_id = str(uuid4())

        details = {
            "review_id": review_id,
            "address": plan.target.address,
            "name": plan.target.name,
            "decision": plan.decision.value,
            "reason": plan.reason
        }

        if not write_review_audit(
            "pending_review_requested",
            details
        ):
            raise RuntimeError(
                "Required review audit failed"
            )

        phase = "pending"

        try:

            if decision is Decision.APPROVE:

                phase = "active"

                auth.save_registry(
                    plan.after.active_registry()
                )

                phase = "pending"

            pending.save_pending(
                plan.after.pending_registry()
            )

        except Exception as error:

            write_review_audit(
                "pending_review_write_failed",
                {
                    **details,
                    "error_type": type(error).__name__,
                    "phase": phase
                },
                level="ERROR"
            )

            if (
                decision is Decision.APPROVE
                and phase == "pending"
            ):
                raise ReviewCommitIncomplete(
                    "Disabled approval requires recovery"
                ) from error

            raise

        audited = write_review_audit(
            "pending_review_committed",
            details
        )

        return ReviewResult(
            review_id=review_id,
            plan=plan,
            completion_audited=audited
        )



class ReviewCommitIncomplete(RuntimeError):
    """Approval may require registry reconciliation."""


@dataclass(frozen=True, slots=True)
class RecoveryResult:

    review_id: str
    target: TargetRecord
    completion_audited: bool


def recover_pending_approval(
    expected,
    *,
    confirmed,
    reason
):

    if confirmed is not True:
        raise PermissionError(
            "Explicit recovery confirmation required"
        )

    if (
        type(expected) is not TargetRecord
        or expected.enabled is not False
    ):
        raise ValueError("Invalid recovery target")

    if (
        not isinstance(reason, str)
        or not reason.strip()
        or len(reason.strip()) > 500
    ):
        raise ValueError("Invalid recovery reason")

    with pending.pending_registry_transaction():

        active_registry = auth.load_registry()
        pending_registry = pending.load_pending()

        active_entry = next(
            (
                TargetRecord(**entry)
                for entry in active_registry["targets"]
                if entry["address"] == expected.address
            ),
            None
        )

        pending_entry = next(
            (
                TargetRecord(**entry)
                for entry in pending_registry["targets"]
                if entry["address"] == expected.address
            ),
            None
        )

        if (
            active_entry != expected
            or pending_entry != expected
        ):
            raise RuntimeError(
                "Matching disabled registry entries required"
            )

        proposed = {
            "version": 1,
            "targets": [
                entry
                for entry in pending_registry["targets"]
                if entry["address"] != expected.address
            ]
        }

        build_review(active_registry, proposed)

        review_id = str(uuid4())

        details = {
            "review_id": review_id,
            "address": expected.address,
            "name": expected.name,
            "reason": reason.strip()
        }

        if not write_review_audit(
            "pending_review_recovery_requested",
            details
        ):
            raise RuntimeError("Required recovery audit failed")

        pending.save_pending(proposed)

        audited = write_review_audit(
            "pending_review_recovery_committed",
            details
        )

        return RecoveryResult(
            review_id=review_id,
            target=expected,
            completion_audited=audited
        )
