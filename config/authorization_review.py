"""Authorization registry review and decision planning."""

from dataclasses import dataclass
from enum import Enum

from config.authorization_manager import validate_registry
from config.pending_enrollment import validate_pending


class Decision(str, Enum):

    APPROVE = "approve"
    REJECT = "reject"


@dataclass(frozen=True, slots=True)
class TargetRecord:

    address: str
    name: str
    enabled: bool


@dataclass(frozen=True, slots=True)
class RegistryReview:

    active: tuple
    pending: tuple

    def active_registry(self):

        return make_registry(self.active)

    def pending_registry(self):

        return make_registry(self.pending)


@dataclass(frozen=True, slots=True)
class ReviewPlan:

    decision: Decision
    target: TargetRecord
    reason: str
    before: RegistryReview
    after: RegistryReview


def make_registry(records):

    return {
        "version": 1,
        "targets": [
            {
                "address": record.address,
                "name": record.name,
                "enabled": record.enabled
            }
            for record in records
        ]
    }


def build_review(active, pending):

    if not validate_registry(active):
        raise ValueError("Invalid active registry")

    if not validate_pending(pending):
        raise ValueError("Invalid pending registry")

    active_records = tuple(
        TargetRecord(**entry)
        for entry in active["targets"]
    )

    pending_records = tuple(
        TargetRecord(**entry)
        for entry in pending["targets"]
    )

    active_addresses = {
        record.address for record in active_records
    }

    pending_addresses = {
        record.address for record in pending_records
    }

    if active_addresses & pending_addresses:
        raise ValueError(
            "Duplicate address across registries"
        )

    return RegistryReview(
        active=active_records,
        pending=pending_records
    )


def plan_pending_decision(
    active,
    pending,
    expected,
    decision,
    *,
    confirmed,
    reason
):

    if confirmed is not True:
        raise PermissionError(
            "Explicit review confirmation required"
        )

    if type(decision) is not Decision:
        raise ValueError("Invalid review decision")

    if type(expected) is not TargetRecord:
        raise ValueError("Invalid selected target")

    if (
        not isinstance(reason, str)
        or not reason.strip()
        or len(reason.strip()) > 500
    ):
        raise ValueError("Invalid review reason")

    before = build_review(active, pending)

    selected = next(
        (
            record for record in before.pending
            if record.address == expected.address
        ),
        None
    )

    if selected is None:
        raise ValueError("Pending target not found")

    if selected != expected:
        raise RuntimeError(
            "Pending target changed. Refresh review."
        )

    active_records = before.active

    pending_records = tuple(
        record for record in before.pending
        if record.address != selected.address
    )

    if decision is Decision.APPROVE:

        approved = TargetRecord(
            address=selected.address,
            name=selected.name,
            enabled=False
        )

        active_records += (approved,)

    proposed = RegistryReview(
        active=active_records,
        pending=pending_records
    )

    # Existing registry scope restrictions remain authoritative.

    if not validate_registry(
        proposed.active_registry()
    ):
        raise PermissionError(
            "Approval blocked by current authorization policy"
        )

    after = build_review(
        proposed.active_registry(),
        proposed.pending_registry()
    )

    return ReviewPlan(
        decision=decision,
        target=selected,
        reason=reason.strip(),
        before=before,
        after=after
    )
