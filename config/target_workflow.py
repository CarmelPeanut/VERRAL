"""Simplified authorization workflow for approved targets."""

from dataclasses import dataclass

from config.authorization_review import TargetRecord
from config.target_activation import set_target_enabled
from config.target_selection import select_authorized_target
from config.settings_manager import load_settings_strict


@dataclass(frozen=True, slots=True)
class WorkflowResult:
    activation: object
    selection: object = None
    error: str | None = None

    @property
    def ready(self):
        return (
            self.selection is not None
            and self.selection.still_authorized
            and self.selection.completion_audited is not False
            and self.error is None
        )


def enable_and_select(
    expected,
    expected_current,
    *,
    confirmed,
    reason
):
    """Enable an approved target and select it."""

    if type(expected) is not TargetRecord:
        raise ValueError("Invalid target")

    if expected.enabled:
        raise ValueError("Target is already enabled")

    if confirmed is not True:
        raise PermissionError("Confirmation required")

    current = load_settings_strict()

    if (
        current["security"]["authorized_target"]
        != expected_current
    ):
        raise RuntimeError(
            "Configured target changed. Refresh targets."
        )

    activation = set_target_enabled(
        expected,
        True,
        confirmed=True,
        reason=reason
    )

    if activation.completion_audited is not True:
        return WorkflowResult(
            activation,
            error="Activation saved; completion audit failed."
        )

    try:
        selection = select_authorized_target(
            activation.after,
            expected_current,
            confirmed=True
        )

    except (OSError, ValueError, RuntimeError, TypeError) as error:
        return WorkflowResult(
            activation,
            error=f"Target enabled; selection failed: {error}"
        )

    return WorkflowResult(
        activation,
        selection
    )
