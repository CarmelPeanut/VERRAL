"""Draft editor for additional laboratory networks."""

import customtkinter as ctk

from config.network_environment import NetworkEnvironment
from config.environment_policy_draft import build_policy_draft


NEW = "Add new network environment"


class NetworkEnvironmentEditor(ctk.CTkFrame):

    def __init__(self, master, require_idle, primary_provider, status):
        super().__init__(master)

        self.require_idle = require_idle
        self.primary_provider = primary_provider
        self.status = status
        self.environments = ()
        self.records = {}

        ctk.CTkLabel(
            self,
            text="Additional Network Environments",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=12, pady=8)

        self.menu = ctk.CTkOptionMenu(
            self,
            values=[NEW],
            command=self.populate_fields
        )
        self.menu.pack(fill="x", padx=12, pady=5)
        self.menu.set(NEW)

        self.fields = {}

        for key, label in (
            ("name", "Environment name"),
            ("network", "Destination network CIDR"),
            ("interface", "Network interface"),
            ("source_network", "Source network CIDR (routed only)"),
            ("gateway", "Gateway (routed only)")
        ):
            entry = ctk.CTkEntry(
                self,
                placeholder_text=label
            )
            entry.pack(fill="x", padx=12, pady=4)
            self.fields[key] = entry

        ctk.CTkLabel(
            self,
            text=(
                "Direct network: leave source and gateway blank.\n"
                "Routed network: provide both values."
            ),
            wraplength=430
        ).pack(anchor="w", padx=12, pady=5)

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", padx=12, pady=8)

        ctk.CTkButton(
            actions,
            text="Stage Add / Update",
            command=self.stage_environment
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            actions,
            text="Stage Removal",
            command=self.stage_removal,
            fg_color="#991b1b"
        ).pack(side="left", padx=4)

    def set_environments(self, environments):
        self.environments = tuple(environments)

        self.records = {
            f"{entry.name} | {entry.network}": index
            for index, entry in enumerate(self.environments)
        }

        self.menu.configure(
            values=[NEW] + list(self.records)
        )

        self.menu.set(NEW)
        self.populate_fields(NEW)

    def populate_fields(self, selection):
        for entry in self.fields.values():
            entry.delete(0, "end")

        index = self.records.get(selection)

        if index is None:
            return

        environment = self.environments[index]

        for key, entry in self.fields.items():
            value = getattr(environment, key)

            if value is not None:
                entry.insert(0, str(value))

    def stage_environment(self):
        try:
            self.require_idle()

            values = {
                key: entry.get().strip()
                for key, entry in self.fields.items()
            }

            values["source_network"] = (
                values["source_network"] or None
            )
            values["gateway"] = (
                values["gateway"] or None
            )

            environment = NetworkEnvironment(**values)

            candidate = list(self.environments)
            index = self.records.get(self.menu.get())

            if index is None:
                candidate.append(environment)
            else:
                candidate[index] = environment

            network, interface = self.primary_provider()

            build_policy_draft(
                network,
                interface,
                tuple(candidate)
            )

            self.set_environments(tuple(candidate))

            self.status(
                "Environment staged. Confirm and save laboratory scope.",
                "#eab308"
            )

        except (OSError, ValueError, RuntimeError, TypeError) as error:
            self.status(str(error), "#ef4444")

    def stage_removal(self):
        try:
            self.require_idle()

            index = self.records.get(self.menu.get())

            if index is None:
                raise ValueError("Select an existing environment")

            candidate = list(self.environments)
            candidate.pop(index)

            network, interface = self.primary_provider()

            build_policy_draft(
                network,
                interface,
                tuple(candidate)
            )

            self.set_environments(tuple(candidate))

            self.status(
                "Removal staged. Confirm and save laboratory scope.",
                "#eab308"
            )

        except (OSError, ValueError, RuntimeError, TypeError) as error:
            self.status(str(error), "#ef4444")
