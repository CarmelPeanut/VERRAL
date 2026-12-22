"""Preview laboratory policy changes without modifying configuration."""

from dataclasses import dataclass

from config.lab_policy import LabPolicy, validate_lab_policy
from config.lab_scope import validate_lab_scope


@dataclass(frozen=True, slots=True)
class PolicyPreview:
    policy: LabPolicy
    conflicts: tuple

    @property
    def compatible(self):
        return not self.conflicts


def preview_policy_change(data, active, pending, settings):

    policy = validate_lab_policy(data)
    conflicts = []

    for label, registry in (
        ("Approved target", active),
        ("Pending target", pending)
    ):
        for entry in registry["targets"]:
            address = entry["address"]

            if not validate_lab_scope(address, policy=policy)[0]:
                conflicts.append((label, address))

    selected = settings["security"]["authorized_target"]

    if not validate_lab_scope(selected, policy=policy)[0]:
        conflicts.append(("Selected target", selected))

    return PolicyPreview(
        policy=policy,
        conflicts=tuple(conflicts)
    )
