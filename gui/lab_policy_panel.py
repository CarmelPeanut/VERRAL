"""Graphical laboratory policy configuration."""

import customtkinter as ctk

from config.lab_policy import load_lab_policy
from config.lab_policy_persistence import save_lab_policy
from config.environment_policy_draft import build_policy_draft
from gui.network_environment_editor import NetworkEnvironmentEditor



class LabPolicyPanel(ctk.CTkFrame):

    def __init__(self, master, require_idle, refresh_registry):

        super().__init__(master)

        self.require_idle = require_idle
        self.refresh_registry = refresh_registry
        self.current_policy = None

        ctk.CTkLabel(
            self,
            text="Laboratory Network Scope",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=15, pady=10)

        self.network_entry = ctk.CTkEntry(
            self,
            placeholder_text="Network CIDR"
        )
        self.network_entry.pack(fill="x", padx=15, pady=5)

        self.interface_entry = ctk.CTkEntry(
            self,
            placeholder_text="Network interface"
        )
        self.interface_entry.pack(fill="x", padx=15, pady=5)

        self.environment_editor = NetworkEnvironmentEditor(
            self,
            require_idle=self.require_idle,
            primary_provider=lambda: (
                self.network_entry.get().strip(),
                self.interface_entry.get().strip()
            ),
            status=self.set_status
        )

        self.environment_editor.pack(
            fill="x", padx=15, pady=8
        )

        self.reason_entry = ctk.CTkEntry(
            self,
            placeholder_text="Reason for scope change"
        )
        self.reason_entry.pack(fill="x", padx=15, pady=5)

        self.confirmation = ctk.CTkCheckBox(
            self,
            text="I have explicit permission for this laboratory"
        )
        self.confirmation.pack(anchor="w", padx=15, pady=10)

        self.save_button = ctk.CTkButton(
            self,
            text="Save Laboratory Scope",
            command=self.save
        )
        self.save_button.pack(fill="x", padx=15, pady=5)

        ctk.CTkButton(
            self,
            text="Reload Laboratory Scope",
            command=self.reload
        ).pack(fill="x", padx=15, pady=5)

        self.status = ctk.CTkLabel(
            self,
            text="",
            wraplength=450
        )
        self.status.pack(padx=15, pady=10)

        self.reload()

    def set_status(self, message, color="gray"):
        self.status.configure(
            text=message,
            text_color=color
        )

    def reload(self):

        try:
            self.current_policy = load_lab_policy()

            self.network_entry.delete(0, "end")
            self.network_entry.insert(
                0, str(self.current_policy.network)
            )

            self.interface_entry.delete(0, "end")
            self.interface_entry.insert(
                0, self.current_policy.interface
            )

            self.confirmation.deselect()

            self.environment_editor.set_environments(
                self.current_policy.environments
            )

            self.save_button.configure(state="normal")

            self.set_status("Laboratory policy loaded.", "#22c55e")

        except (OSError, ValueError) as error:

            self.current_policy = None
            self.save_button.configure(state="disabled")

            self.set_status(
                f"Policy unavailable: {error}",
                "#ef4444"
            )

    def save(self):

        try:
            self.require_idle()

            if self.current_policy is None:
                raise RuntimeError("Reload laboratory policy first")

            data = build_policy_draft(
                self.network_entry.get().strip(),
                self.interface_entry.get().strip(),
                self.environment_editor.environments
            )

            result = save_lab_policy(
                data,
                self.current_policy,
                confirmed=self.confirmation.get() == 1,
                reason=self.reason_entry.get()
            )

        except (OSError, ValueError, RuntimeError, TypeError) as error:

            self.set_status(
                f"Policy save failed: {error}",
                "#ef4444"
            )

            return False

        finally:
            self.confirmation.deselect()

        self.current_policy = result.policy

        if not result.changed:
            self.set_status("No changes required.", "#22c55e")
            return True

        self.reason_entry.delete(0, "end")

        warnings = []

        if result.completion_audited is False:
            warnings.append("Completion audit failed.")

        try:
            if self.refresh_registry() is not True:
                warnings.append("Registry refresh failed.")

        except Exception:
            warnings.append("Registry refresh failed.")

        self.set_status(
            "Laboratory scope saved. " + " ".join(warnings),
            "#d97706" if warnings else "#22c55e"
        )

        return not warnings
