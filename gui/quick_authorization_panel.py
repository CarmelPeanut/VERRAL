"""In-workspace target authorization controls."""

import customtkinter as ctk
from tkinter import messagebox

from config.quick_authorization import quick_authorize
from config.local_authorization import (
    eligible_local_targets,
    authorize_local_interfaces
)


class QuickAuthorizationPanel(ctk.CTkFrame):

    def __init__(
        self,
        master,
        state_provider,
        on_complete,
        *,
        select_target=False
    ):

        super().__init__(master)

        self.state_provider = state_provider
        self.on_complete = on_complete
        self.select_target = select_target

        controls = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        controls.pack(fill="x", padx=10, pady=5)

        self.address = ctk.CTkEntry(
            controls,
            placeholder_text="Laboratory target IP"
        )
        self.address.pack(
            side="left", fill="x", expand=True, padx=5
        )

        ctk.CTkButton(
            controls,
            text=(
                "Authorize & Select"
                if select_target
                else "Quick Authorize"
            ),
            command=self.authorize_target
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            self,
            text="Authorize My Local Interfaces",
            command=self.authorize_local
        ).pack(anchor="w", padx=15, pady=5)

        self.status = ctk.CTkLabel(
            self,
            text="",
            wraplength=600
        )
        self.status.pack(anchor="w", padx=15, pady=5)

    def set_status(self, text, color="gray"):

        self.status.configure(
            text=text,
            text_color=color
        )

    def get_state(self):

        scanning, chat_busy = self.state_provider()

        if scanning or chat_busy:
            raise RuntimeError("Application is busy")

        return scanning, chat_busy

    def authorize_target(self):

        try:

            scanning, chat_busy = self.get_state()

            address = self.address.get().strip()

            if not address:
                raise ValueError("Enter a laboratory IPv4 address")

            confirmed = messagebox.askyesno(
                "Authorize Target",
                f"Confirm permission to assess {address}?",
                parent=self
            )

            if not confirmed:
                return False

            result = quick_authorize(
                address,
                f"Lab target {address}",
                confirmed=True,
                reason="Direct workspace authorization",
                select=self.select_target,
                scanning=scanning,
                chat_busy=chat_busy
            )

            if result.error:

                self.set_status(result.error, "#d97706")

            else:

                suffix = (
                    " and selected"
                    if result.selected else ""
                )

                self.set_status(
                    f"{address} authorized{suffix}.",
                    "#22c55e"
                )

            self.on_complete()

            return (
                result.authorized
                and result.completion_audited
                and result.error is None
            )

        except (OSError, ValueError, RuntimeError, TypeError) as error:

            self.set_status(str(error), "#ef4444")

            return False

    def authorize_local(self):

        try:

            scanning, chat_busy = self.get_state()

            targets = eligible_local_targets()

            if not targets:
                raise ValueError("No eligible local addresses")

            listing = "\n".join(
                f"{interface}: {address}"
                for interface, address in targets
            )

            confirmed = messagebox.askyesno(
                "Authorize Local Interfaces",
                "Confirm permission for these local addresses:\n\n"
                + listing,
                parent=self
            )

            if not confirmed:
                return False

            result = authorize_local_interfaces(
                targets,
                confirmed=True,
                scanning=scanning,
                chat_busy=chat_busy
            )

            message = (
                f"Newly authorized: {len(result.authorized)} | "
                f"Already authorized: {len(result.already_authorized)}"
            )

            if result.error:
                message += f" | {result.error}"

            self.set_status(
                message,
                "#d97706" if result.error else "#22c55e"
            )

            self.on_complete()

            return result.error is None

        except (OSError, ValueError, RuntimeError, TypeError) as error:

            self.set_status(str(error), "#ef4444")

            return False
