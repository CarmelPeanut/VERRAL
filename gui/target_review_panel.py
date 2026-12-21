import customtkinter as ctk

from config.authorization_manager import validate_registry
from config.pending_enrollment import validate_pending

from config.authorization_review import (
    Decision,
    TargetRecord
)

from config.authorization_review_service import (
    commit_pending_review,
    recover_pending_approval,
    ReviewCommitIncomplete
)


PLACEHOLDER = "Select a pending target"


class TargetReviewPanel(ctk.CTkFrame):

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
        self.recoverable = set()
        self.review_busy = False

        ctk.CTkLabel(
            self,
            text="Pending Target Review",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=15, pady=10)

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
            placeholder_text="Reason for review decision"
        )

        self.reason_entry.pack(
            fill="x", padx=15, pady=5
        )

        self.confirmation = ctk.CTkCheckBox(
            self,
            text="I confirm this decision",
            onvalue=1,
            offvalue=0
        )

        self.confirmation.pack(
            anchor="w", padx=15, pady=10
        )

        self.approve_button = ctk.CTkButton(
            self,
            text="Approve as Disabled",
            command=lambda: self.apply_decision(
                Decision.APPROVE
            )
        )

        self.reject_button = ctk.CTkButton(
            self,
            text="Reject Enrollment",
            command=lambda: self.apply_decision(
                Decision.REJECT
            )
        )

        self.recover_button = ctk.CTkButton(
            self,
            text="Recover Interrupted Approval",
            command=self.recover_selected
        )

        for button in (
            self.approve_button,
            self.reject_button,
            self.recover_button
        ):

            button.pack(
                fill="x", padx=15, pady=5
            )

        self.status = ctk.CTkLabel(
            self,
            text="Approval does not enable assessments.",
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
        self.recoverable = set()

        self.target_menu.configure(
            values=[PLACEHOLDER],
            state="disabled"
        )

        self.target_menu.set(PLACEHOLDER)
        self.confirmation.deselect()

        self.update_buttons()

    def populate(self, active, pending):

        self.invalidate()

        if (
            not validate_registry(active)
            or not validate_pending(pending)
        ):

            self.set_status(
                "Registry review unavailable.",
                "#ef4444"
            )

            return False

        active_records = {
            entry["address"]: TargetRecord(**entry)
            for entry in active["targets"]
        }

        records = {}
        recoverable = set()

        for entry in pending["targets"]:

            record = TargetRecord(**entry)
            existing = active_records.get(record.address)

            if existing is not None:

                if (
                    existing != record
                    or record.enabled is not False
                ):

                    self.set_status(
                        "Conflicting registry entries.",
                        "#ef4444"
                    )

                    return False

                recoverable.add(record.address)

            records[record.address] = record

        self.records = records
        self.recoverable = recoverable

        self.target_menu.configure(
            values=[PLACEHOLDER] + list(records),
            state="normal" if records else "disabled"
        )

        self.reason_entry.delete(0, "end")

        self.update_buttons()

        self.set_status(
            "Select a target for review."
            if records
            else "No pending targets."
        )

        return True

    def update_buttons(self, selection=None):

        address = self.target_menu.get()

        allowed = (
            not self.review_busy
            and address in self.records
        )

        if allowed:

            try:
                self.require_idle()

            except (RuntimeError, ValueError, TypeError, OSError):
                allowed = False

        recovering = address in self.recoverable

        self.approve_button.configure(
            state="normal"
            if allowed and not recovering
            else "disabled"
        )

        self.reject_button.configure(
            state="normal"
            if allowed and not recovering
            else "disabled"
        )

        self.recover_button.configure(
            state="normal"
            if allowed and recovering
            else "disabled"
        )

    def apply_decision(self, decision):

        return self.perform_review(decision)

    def recover_selected(self):

        return self.perform_review(None)

    def refresh_safely(self):

        try:
            return self.refresh_registry() is True

        except Exception:
            return False

    def perform_review(self, decision):

        if self.review_busy:
            return False

        self.review_busy = True

        try:

            self.require_idle()

            address = self.target_menu.get()
            record = self.records.get(address)

            if record is None:
                raise ValueError("Select a pending target")

            if self.confirmation.get() != 1:
                raise PermissionError(
                    "Explicit confirmation required"
                )

            reason = self.reason_entry.get()

            recovering = address in self.recoverable

            if decision is None:

                if not recovering:
                    raise ValueError(
                        "Target does not require recovery"
                    )

                result = recover_pending_approval(
                    record,
                    confirmed=True,
                    reason=reason
                )

                message = (
                    "Recovery completed. "
                    "Target remains disabled."
                )

            else:

                if recovering:
                    raise RuntimeError(
                        "Interrupted approval requires recovery"
                    )

                result = commit_pending_review(
                    record,
                    decision,
                    confirmed=True,
                    reason=reason
                )

                if decision is Decision.APPROVE:

                    message = (
                        "Target approved as disabled. "
                        "Assessment authorization unchanged."
                    )

                else:
                    message = "Pending enrollment rejected."

            refreshed = self.refresh_safely()

            warnings = []

            if not result.completion_audited:
                warnings.append("Completion audit failed.")

            if not refreshed:
                warnings.append("Registry refresh failed.")

            self.set_status(
                " ".join([message] + warnings),
                "#d97706" if warnings else "#22c55e"
            )

            return True

        except ReviewCommitIncomplete as error:

            self.refresh_safely()

            self.set_status(
                f"{error}. Use recovery after reviewing the registry.",
                "#d97706"
            )

            return False

        except (
            RuntimeError,
            ValueError,
            TypeError,
            OSError
        ) as error:

            self.set_status(
                f"Review failed: {error}",
                "#ef4444"
            )

            return False

        finally:

            self.confirmation.deselect()
            self.review_busy = False

            self.update_buttons()
