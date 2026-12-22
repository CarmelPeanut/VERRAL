import customtkinter as ctk

from config.authorization_manager import load_registry
from gui.target_review_panel import TargetReviewPanel
from gui.target_management_panel import TargetManagementPanel
from gui.lab_policy_panel import LabPolicyPanel
from config.pending_enrollment import (
    load_pending,
    enroll_pending
)


def existing_target_guidance(address, active, pending):

    approved = next((
        entry for entry in active["targets"]
        if entry["address"] == address
    ), None)

    waiting = any(
        entry["address"] == address
        for entry in pending["targets"]
    )

    if approved is not None and waiting:
        return "Refresh targets and review approval recovery."

    if approved is not None:
        if approved["enabled"]:
            return (
                "Target already authorized. "
                "Use Approved Target Management to select it."
            )

        return (
            "Target already approved but disabled. "
            "Use Enable and Select Target."
        )

    if waiting:
        return (
            "Target already enrolled. "
            "Use Pending Target Review to approve it."
        )

    return None


class TargetEnrollmentPanel(ctk.CTkFrame):

    def __init__(
        self,
        master,
        state_provider=None,
        load_error=None
    ):

        super().__init__(master)

        self.state_provider = state_provider
        self.load_error = load_error

        self.build_interface()
        self.refresh_registry()

    def require_idle(self):

        if self.load_error is not None:
            raise RuntimeError(
                "Configuration loading failed"
            )

        if not callable(self.state_provider):
            raise RuntimeError(
                "Application state unavailable"
            )

        scanning, chat_busy = self.state_provider()

        if (
            type(scanning) is not bool
            or type(chat_busy) is not bool
        ):
            raise ValueError(
                "Invalid application state"
            )

        if scanning or chat_busy:
            raise RuntimeError(
                "Enrollment unavailable during active processing"
            )

    def build_interface(self):

        ctk.CTkLabel(
            self,
            text="Laboratory Target Enrollment",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=15, pady=10)

        ctk.CTkLabel(
            self,
            text=(
                "Enrollment does not authorize "
                "scanning or packet capture."
            ),
            wraplength=450,
            text_color="gray"
        ).pack(anchor="w", padx=15, pady=5)

        self.lab_policy_panel = LabPolicyPanel(
            self,
            require_idle=self.require_idle,
            refresh_registry=self.refresh_registry
        )

        self.lab_policy_panel.pack(
            fill="x", padx=15, pady=10
        )

        self.name_entry = ctk.CTkEntry(
            self,
            placeholder_text="Target name"
        )

        self.name_entry.pack(
            fill="x", padx=15, pady=5
        )

        self.address_entry = ctk.CTkEntry(
            self,
            placeholder_text="IPv4 address"
        )

        self.address_entry.pack(
            fill="x", padx=15, pady=5
        )

        self.permission_checkbox = ctk.CTkCheckBox(
            self,
            text="I have explicit assessment permission",
            onvalue=1,
            offvalue=0
        )

        self.permission_checkbox.pack(
            anchor="w", padx=15, pady=10
        )

        self.enroll_button = ctk.CTkButton(
            self,
            text="Enroll Target",
            command=self.enroll_target
        )

        self.enroll_button.pack(
            fill="x", padx=15, pady=5
        )

        self.refresh_button = ctk.CTkButton(
            self,
            text="Refresh Target Registry",
            command=self.refresh_registry
        )

        self.refresh_button.pack(
            fill="x", padx=15, pady=5
        )

        self.registry_output = ctk.CTkTextbox(
            self,
            height=160
        )

        self.registry_output.pack(
            fill="x", padx=15, pady=10
        )

        self.registry_output.configure(
            state="disabled"
        )

        self.status = ctk.CTkLabel(
            self,
            text="Enrollment panel ready.",
            wraplength=450
        )

        self.status.pack(
            padx=15, pady=10
        )

        self.review_panel = TargetReviewPanel(
            self,
            require_idle=self.require_idle,
            refresh_registry=self.refresh_registry
        )

        self.review_panel.pack(
            fill="x", padx=15, pady=10
        )

        self.management_panel = TargetManagementPanel(
            self,
            require_idle=self.require_idle,
            refresh_registry=self.refresh_registry
        )

        self.management_panel.pack(
            fill="x", padx=15, pady=10
        )



    def display_registry(self, content):

        self.registry_output.configure(
            state="normal"
        )

        self.registry_output.delete("1.0", "end")
        self.registry_output.insert("1.0", content)

        self.registry_output.configure(
            state="disabled"
        )

    def refresh_registry(self):

        try:

            active = load_registry()
            pending = load_pending()

            review = getattr(self, "review_panel", None)
            if review is not None:
                review.populate(active, pending)

            management = getattr(self, "management_panel", None)
            if management is not None:
                management.populate(active, pending)

            lines = ["ACTIVE AUTHORIZATION", ""]

            for entry in active["targets"]:

                status = (
                    "Authorized"
                    if entry["enabled"]
                    else "Disabled"
                )

                lines.append(
                    f"{entry['name']} | "
                    f"{entry['address']} | {status}"
                )

            lines.extend(["", "PENDING ENROLLMENT", ""])

            if not pending["targets"]:
                lines.append("No pending targets.")

            for entry in pending["targets"]:

                lines.append(
                    f"{entry['name']} | "
                    f"{entry['address']} | Pending"
                )

            self.display_registry("\n".join(lines))

        except (OSError, ValueError) as error:

            review = getattr(self, "review_panel", None)
            if review is not None:
                review.invalidate()

            management = getattr(self, "management_panel", None)
            if management is not None:
                management.invalidate()

            self.display_registry(
                "Registry unavailable."
            )

            self.enroll_button.configure(
                state="disabled"
            )

            self.status.configure(
                text=f"Registry loading failed: {error}",
                text_color="#ef4444"
            )

            return False

        enabled = (
            self.load_error is None
            and callable(self.state_provider)
        )

        self.enroll_button.configure(
            state="normal" if enabled else "disabled"
        )

        self.status.configure(
            text="Target registry loaded.",
            text_color="#22c55e"
        )

        return True

    def enroll_target(self):

        address = None
        permitted = False

        try:

            self.require_idle()

            address = self.address_entry.get()
            permitted = self.permission_checkbox.get() == 1

            entry = enroll_pending(
                address,
                self.name_entry.get(),
                permitted
            )

        except (
            OSError,
            ValueError,
            RuntimeError,
            TypeError
        ) as error:

            self.permission_checkbox.deselect()

            guidance = None

            if permitted and isinstance(error, ValueError):
                try:
                    guidance = existing_target_guidance(
                        address,
                        load_registry(),
                        load_pending()
                    )
                except (OSError, ValueError, RuntimeError):
                    pass

            self.status.configure(
                text=f"Enrollment failed: {guidance or error}",
                text_color="#d97706" if guidance else "#ef4444"
            )

            return False

        self.name_entry.delete(0, "end")
        self.address_entry.delete(0, "end")
        self.permission_checkbox.deselect()

        refreshed = self.refresh_registry()

        if refreshed:

            self.status.configure(
                text=(
                    f"Target enrolled: {entry['address']}. "
                    "Active authorization remains unchanged."
                ),
                text_color="#22c55e"
            )

        else:

            self.status.configure(
                text=(
                    "Enrollment saved, but registry "
                    "refresh failed."
                ),
                text_color="#d97706"
            )

        return True
