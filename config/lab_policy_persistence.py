"""Validated laboratory policy persistence."""

import json
import os
import tempfile

from dataclasses import dataclass

from config import lab_policy
from config import authorization_manager as auth
from config import pending_enrollment as pending
from config import settings_manager as settings

from config.lab_policy_preview import preview_policy_change
from config.policy_lock import policy_lock
from config.registry_lock import registry_lock_path
from config.authorization_review_service import write_review_audit


@dataclass(frozen=True, slots=True)
class PolicySaveResult:
    policy: lab_policy.LabPolicy
    changed: bool
    completion_audited: bool | None


def save_lab_policy(
    data,
    expected,
    *,
    confirmed,
    reason,
    scanning=False,
    chat_busy=False
):
    if confirmed is not True:
        raise PermissionError("Explicit confirmation required")

    if type(scanning) is not bool or type(chat_busy) is not bool:
        raise ValueError("Invalid application state")

    if scanning or chat_busy:
        raise RuntimeError("Cannot change policy during processing")

    if (
        not isinstance(reason, str)
        or not reason.strip()
        or len(reason.strip()) > 500
    ):
        raise ValueError("Valid policy change reason required")

    candidate = lab_policy.validate_lab_policy(data)

    path = lab_policy.POLICY_FILE
    directory = path.parent.resolve()

    if (
        auth.AUTHORIZATION_FILE.parent.resolve() != directory
        or settings.SETTINGS_FILE.parent.resolve() != directory
    ):
        raise RuntimeError("Configuration directories do not match")

    with policy_lock(
        registry_lock_path(directory),
        settings.SETTINGS_FILE.with_suffix(".lock")
    ):
        with pending.pending_registry_transaction():

            current = lab_policy.load_lab_policy()

            if current != expected:
                raise RuntimeError(
                    "Laboratory policy changed. Refresh configuration."
                )

            preview = preview_policy_change(
                data,
                auth.load_registry(),
                pending.load_pending(),
                settings.load_settings_strict()
            )

            if not preview.compatible:
                conflicts = ", ".join(
                    f"{label}: {address}"
                    for label, address in preview.conflicts
                )

                raise PermissionError(
                    f"Resolve incompatible targets first: {conflicts}"
                )

            if current == candidate:
                return PolicySaveResult(current, False, None)

            details = {
                "previous_network": str(current.network),
                "previous_interface": current.interface,
                "requested_network": str(candidate.network),
                "requested_interface": candidate.interface,
                "reason": reason.strip()
            }

            if current.environments or candidate.environments:
                details["previous_environments"] = (
                    lab_policy.serialize_lab_policy(current)
                    .get("environments", [])
                )
                details["requested_environments"] = (
                    lab_policy.serialize_lab_policy(candidate)
                    .get("environments", [])
                )

            if not write_review_audit(
                "lab_policy_change_requested",
                details
            ):
                raise RuntimeError("Required policy audit failed")

            content = lab_policy.serialize_lab_policy(candidate)

            temporary = None

            try:
                with tempfile.NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    dir=directory,
                    prefix="lab_policy_",
                    suffix=".tmp",
                    delete=False
                ) as handle:

                    from pathlib import Path

                    temporary = Path(handle.name)

                    json.dump(content, handle, indent=4)
                    handle.write("\n")
                    handle.flush()
                    os.fsync(handle.fileno())

                temporary.replace(path)

            finally:
                if temporary is not None:
                    temporary.unlink(missing_ok=True)

            audited = write_review_audit(
                "lab_policy_change_committed",
                details
            )

            return PolicySaveResult(candidate, True, audited)
