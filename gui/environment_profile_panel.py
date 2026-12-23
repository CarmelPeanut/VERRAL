"""GUI controls for assessment environment profiles."""

import customtkinter as ctk

from tkinter import messagebox

from config.environment_catalog import load_environment_groups

from config.environment_profiles import EnvironmentProfile

from config.environment_profile_store import (
    load_profiles,
    save_profiles,
    delete_profile
)

from config.environment_profile_selection import (
    select_environment_profile
)

from config.settings_manager import load_settings_strict


EMPTY = "No saved profiles"


class EnvironmentProfilePanel(ctk.CTkFrame):

    def __init__(self, master, state_provider, on_complete):
        super().__init__(master)

        self.state_provider = state_provider
        self.on_complete = on_complete
        self.groups = {}
        self.entries = {}
        self.current_target = None

        ctk.CTkLabel(
            self,
            text="Assessment Environment",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=12, pady=(8, 4))

        self.environment_menu = ctk.CTkOptionMenu(
            self,
            values=["Localhost"],
            command=self.change_environment
        )
        self.environment_menu.pack(
            fill="x", padx=12, pady=4
        )

        self.profile_menu = ctk.CTkOptionMenu(
            self,
            values=[EMPTY],
            command=self.update_selection
        )
        self.profile_menu.pack(
            fill="x", padx=12, pady=4
        )

        self.status = ctk.CTkLabel(
            self,
            text="",
            wraplength=450
        )
        self.status.pack(
            anchor="w", padx=12, pady=4
        )

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", padx=12, pady=(4, 8))

        self.select_button = ctk.CTkButton(
            actions,
            text="Select Profile",
            command=self.select_profile
        )
        self.select_button.pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            actions,
            text="Refresh",
            width=90,
            command=self.refresh
        ).pack(side="left", padx=6)

        self.save_button = ctk.CTkButton(
            actions,
            text="Save/Edit Active Profile",
            command=self.save_active_profile
        )
        self.save_button.pack(side="left", padx=6)

        self.delete_button = ctk.CTkButton(
            actions,
            text="Delete Profile",
            width=100,
            fg_color="#991b1b",
            command=self.delete_selected_profile
        )

        self.delete_button.pack(side="left", padx=6)

        self.refresh()

    def refresh(self):
        self.groups = {}
        self.entries = {}
        self.current_target = None

        try:
            settings = load_settings_strict()

            self.current_target = (
                settings["security"]["authorized_target"]
            )

            self.groups = {
                group.label: group
                for group in load_environment_groups()
            }

            selected = next(
                (
                    group.label
                    for group in self.groups.values()
                    if any(
                        entry.profile.address == self.current_target
                        for entry in group.profiles
                    )
                ),
                next(iter(self.groups))
            )

            self.environment_menu.configure(
                values=list(self.groups),
                state="normal"
            )

            self.environment_menu.set(selected)
            self.change_environment(selected)

            self.save_button.configure(
                state="disabled"
                if self.current_target == "127.0.0.1"
                else "normal"
            )

        except (OSError, ValueError, RuntimeError) as error:
            self.environment_menu.configure(
                state="disabled"
            )

            self.profile_menu.configure(
                values=[EMPTY], state="disabled"
            )
            self.profile_menu.set(EMPTY)

            self.select_button.configure(state="disabled")
            self.save_button.configure(state="disabled")
            self.delete_button.configure(state="disabled")

            self.status.configure(
                text=f"Profiles unavailable: {error}",
                text_color="#ef4444"
            )

    def change_environment(self, label):
        group = self.groups.get(label)

        self.entries = {
            f"{entry.profile.name} | {entry.profile.address}": entry
            for entry in group.profiles
        } if group else {}

        values = list(self.entries) or [EMPTY]

        self.profile_menu.configure(
            values=values,
            state="normal" if self.entries else "disabled"
        )

        selected = next(
            (
                label for label, entry in self.entries.items()
                if entry.profile.address == self.current_target
            ),
            values[0]
        )

        self.profile_menu.set(selected)
        self.update_selection()

    def update_selection(self, selection=None):
        entry = self.entries.get(
            self.profile_menu.get()
        )

        if entry is None:
            self.status.configure(
                text=EMPTY,
                text_color="gray"
            )
            self.select_button.configure(state="disabled")
            self.delete_button.configure(state="disabled")
            return

        profile = entry.profile

        ports = ", ".join(
            str(port)
            for port in profile.expected_tcp_ports[:10]
        ) or "Not specified"

        if len(profile.expected_tcp_ports) > 10:
            ports += " ..."

        active = profile.address == self.current_target

        status = (
            "Active" if active and entry.available
            else "Authorized" if entry.available
            else "Not authorized"
        )

        self.status.configure(
            text=f"{status} | Expected TCP ports: {ports}",
            text_color="#22c55e"
            if entry.available else "#d97706"
        )

        self.select_button.configure(
            state="normal"
            if entry.available and not active
            else "disabled"
        )

        self.delete_button.configure(
            state="normal"
            if not active and profile.address != "127.0.0.1"
            else "disabled"
        )

    def select_profile(self):
        entry = self.entries.get(
            self.profile_menu.get()
        )

        if entry is None or not entry.available:
            return

        try:
            scanning, chat_busy = self.state_provider()

            if scanning or chat_busy:
                raise RuntimeError("Application is busy")

            profile = entry.profile

            if not messagebox.askyesno(
                "Select Environment Profile",
                f"Select {profile.name} ({profile.address})?"
            ):
                return

            scanning, chat_busy = self.state_provider()

            result = select_environment_profile(
                profile,
                self.current_target,
                confirmed=True,
                scanning=scanning,
                chat_busy=chat_busy
            )

            self.refresh()
            self.on_complete()

            if (
                not result.still_authorized
                or result.completion_audited is False
            ):
                self.status.configure(
                    text="Review authorization and audit status.",
                    text_color="#d97706"
                )

        except (OSError, ValueError, RuntimeError) as error:
            self.status.configure(
                text=str(error),
                text_color="#ef4444"
            )

    def save_active_profile(self):
        try:
            scanning, chat_busy = self.state_provider()

            if scanning or chat_busy:
                raise RuntimeError("Application is busy")

            target = self.current_target

            if target is None or target == "127.0.0.1":
                raise ValueError("Select a remote target first")

            profiles = load_profiles()

            name = ctk.CTkInputDialog(
                title="Environment Profile",
                text=f"Profile name for {target}:"
            ).get_input()

            if name is None:
                return

            ports_text = ctk.CTkInputDialog(
                title="Expected TCP Ports",
                text="Enter comma-separated ports, or leave blank:"
            ).get_input()

            if ports_text is None:
                return

            ports = tuple(
                int(port.strip())
                for port in ports_text.split(",")
                if port.strip()
            )

            profile = EnvironmentProfile(
                name.strip(), target, ports
            )

            scanning, chat_busy = self.state_provider()

            if scanning or chat_busy:
                raise RuntimeError("Application is busy")

            current = load_settings_strict()

            if current["security"]["authorized_target"] != target:
                raise RuntimeError("Active target changed")

            candidate = tuple(
                old for old in profiles
                if old.address != target
            ) + (profile,)

            save_profiles(profiles, candidate)

            self.refresh()

        except (OSError, ValueError, RuntimeError) as error:
            self.status.configure(
                text=str(error),
                text_color="#ef4444"
            )



    def delete_selected_profile(self):
        entry = self.entries.get(self.profile_menu.get())

        if entry is None:
            return

        try:
            scanning, chat_busy = self.state_provider()

            if scanning or chat_busy:
                raise RuntimeError("Application is busy")

            profile = entry.profile

            if not messagebox.askyesno(
                "Delete Environment Profile",
                f"Remove saved profile {profile.name}? "
                "Target authorization and historical evidence "
                "will remain unchanged."
            ):
                return

            scanning, chat_busy = self.state_provider()

            if scanning or chat_busy:
                raise RuntimeError("Application is busy")

            current = load_settings_strict()

            if (
                current["security"]["authorized_target"]
                == profile.address
            ):
                raise PermissionError(
                    "Select another assessment target first"
                )

            delete_profile(profile, confirmed=True)

            self.refresh()

        except (OSError, ValueError, RuntimeError) as error:
            self.status.configure(
                text=str(error), text_color="#ef4444"
            )
