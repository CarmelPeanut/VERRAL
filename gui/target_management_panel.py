import customtkinter as ctk

from config.authorization_manager import (
    validate_registry,
    is_authorized
)

from config.authorization_review import build_review
from config.target_activation import set_target_enabled
from config.target_retirement import retire_disabled_target
from config.target_selection import select_authorized_target
from config.target_workflow import enable_and_select
from config.settings_manager import load_settings_strict
from config.target_validator import (
    DEFAULT_TARGET,
    validate_scope
)


PLACEHOLDER = "Select an approved target"


class TargetManagementPanel(ctk.CTkFrame):

    def __init__(
        self,
        master,
        require_idle,
        refresh_registry
    ):

        super().__init__(master)

        self.require_idle = require_idle
        self.refresh_registry = refresh_registry

        self.records = {}
        self.review = None
        self.current_target = None
        self.busy = False

        ctk.CTkLabel(
            self,
            text="Approved Target Management",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=15, pady=10)

        self.current_label = ctk.CTkLabel(
            self,
            text="Assessment target unavailable"
        )

        self.current_label.pack(
            anchor="w", padx=15, pady=5
        )

        self.target_menu = ctk.CTkOptionMenu(
            self,
            values=[PLACEHOLDER],
            command=self.update_buttons
        )

        self.target_menu.pack(
            fill="x", padx=15, pady=5
        )

        self.target_menu.set(PLACEHOLDER)

        self.reason_entry = ctk.CTkEntry(
            self,
            placeholder_text="Reason for activation change"
        )

        self.reason_entry.pack(
            fill="x", padx=15, pady=5
        )

        self.confirmation = ctk.CTkCheckBox(
            self,
            text="I confirm and have explicit assessment permission",
            onvalue=1,
            offvalue=0
        )

        self.confirmation.pack(
            anchor="w", padx=15, pady=10
        )

        for action, label in (
            ("enable", "Enable Target"),
            ("enable_select", "Enable and Select Target"),
            ("disable", "Disable Target"),
            ("select", "Select Assessment Target"),
            ("retire", "Retire Disabled Target")
        ):

            button = ctk.CTkButton(
                self,
                text=label,
                command=lambda action=action: self.perform(action)
            )

            button.pack(
                fill="x", padx=15, pady=5
            )

            setattr(self, action + "_button", button)

        self.status = ctk.CTkLabel(
            self,
            text="Select an approved target.",
            wraplength=450
        )

        self.status.pack(padx=15, pady=10)

        self.update_buttons()

    def set_status(self, message, color="gray"):

        self.status.configure(
            text=message,
            text_color=color
        )

    def invalidate(self):

        self.records = {}
        self.review = None
        self.current_target = None

        self.current_label.configure(
            text="Assessment target unavailable"
        )

        self.target_menu.configure(
            values=[PLACEHOLDER],
            state="disabled"
        )

        self.target_menu.set(PLACEHOLDER)
        self.confirmation.deselect()

        self.update_buttons()

    def populate(self, active, pending):

        self.invalidate()

        try:

            review = build_review(active, pending)
            settings = load_settings_strict()

        except (OSError, ValueError) as error:

            self.set_status(
                f"Management unavailable: {error}",
                "#ef4444"
            )

            return False

        self.review = review

        self.current_target = (
            settings["security"]["authorized_target"]
        )

        self.records = {
            record.address: record
            for record in review.active
        }

        self.current_label.configure(
            text=f"Assessment target: {self.current_target}"
        )

        self.target_menu.configure(
            values=[PLACEHOLDER] + list(self.records),
            state="normal" if self.records else "disabled"
        )

        self.reason_entry.delete(0, "end")

        self.update_buttons()

        self.set_status("Select an approved target.")

        return True

    def update_buttons(self, selection=None):

        enable = False
        disable = False
        select = False

        record = self.records.get(
            self.target_menu.get()
        )

        if record is not None and not self.busy:

            try:

                self.require_idle()

                if not record.enabled:

                    candidate = self.review.active_registry()

                    for entry in candidate["targets"]:

                        if entry["address"] == record.address:
                            entry["enabled"] = True

                    enable = validate_registry(candidate)

                else:

                    disable = (
                        record.address != DEFAULT_TARGET
                        and record.address != self.current_target
                    )

                    select = (
                        record.address != self.current_target
                        and validate_scope(record.address)[0]
                        and is_authorized(record.address)
                    )

            except (OSError, ValueError, RuntimeError, TypeError):

                enable = disable = select = False

        buttons = [
            (self.enable_button, enable),
            (self.disable_button, disable),
            (self.select_button, select)
        ]

        combined = getattr(self, "enable_select_button", None)

        if combined is not None:
            buttons.append((
                combined,
                enable and record.address != self.current_target
            ))

        retirement = getattr(self, "retire_button", None)

        if retirement is not None:
            buttons.append((
                retirement,
                enable
                and record.address != DEFAULT_TARGET
                and record.address != self.current_target
            ))

        for button, allowed in buttons:

            button.configure(
                state="normal" if allowed else "disabled"
            )

    def perform(self, action):

        if self.busy:
            return False

        self.busy = True

        try:

            self.require_idle()

            record = self.records.get(
                self.target_menu.get()
            )

            if record is None:
                raise ValueError("Select an approved target")

            if self.confirmation.get() != 1:
                raise PermissionError(
                    "Explicit confirmation required"
                )

            warnings = []
            completed = True

            if action in ("enable", "disable"):

                result = set_target_enabled(
                    record,
                    action == "enable",
                    confirmed=True,
                    reason=self.reason_entry.get()
                )

                message = (
                    f"Target {action}d: {record.address}"
                )

            elif action == "enable_select":

                workflow = enable_and_select(
                    record,
                    self.current_target,
                    confirmed=True,
                    reason=self.reason_entry.get()
                )

                completed = workflow.ready

                result = (
                    workflow.selection
                    if workflow.selection is not None
                    else workflow.activation
                )

                if completed:
                    message = (
                        "Target enabled and selected: "
                        f"{record.address}. "
                        "Reopen Settings to refresh the target field."
                    )
                else:
                    message = (
                        "Target enabled; review selection status."
                    )

                    if workflow.error:
                        warnings.append(workflow.error)

                    if (
                        workflow.selection is not None
                        and not workflow.selection.still_authorized
                    ):
                        warnings.append(
                            "Authorization changed. Assessment blocked."
                        )

            elif action == "retire":
                result = retire_disabled_target(
                    record,
                    confirmed=True,
                    reason=self.reason_entry.get()
                )

                message = f"Target retired: {record.address}."

            elif action == "select":

                result = select_authorized_target(
                    record,
                    self.current_target,
                    confirmed=True
                )

                if result.changed:

                    message = (
                        "Assessment target selected. "
                        "Reopen Settings to refresh the protected field."
                    )

                else:
                    message = "Assessment target already selected."

                if not result.still_authorized:

                    warnings.append(
                        "Authorization changed. Assessment blocked."
                    )

            else:
                raise ValueError("Unsupported management action")

            if result.completion_audited is False:

                warnings.append(
                    "Completion audit failed."
                )

            try:

                refreshed = self.refresh_registry()

            except Exception:

                refreshed = False

            if refreshed is not True:

                self.invalidate()

                warnings.append(
                    "Registry refresh failed."
                )

            self.set_status(
                " ".join([message] + warnings),
                "#d97706" if warnings else "#22c55e"
            )

            return completed

        except (
            OSError,
            ValueError,
            RuntimeError,
            TypeError
        ) as error:

            self.set_status(
                f"Management failed: {error}",
                "#ef4444"
            )

            return False

        finally:

            self.confirmation.deselect()
            self.busy = False
            self.update_buttons()
