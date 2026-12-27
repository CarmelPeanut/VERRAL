
import customtkinter as ctk
from copy import deepcopy
from gui.team_theme import apply_team_theme
from gui.team_theme import (
    TEAM_LABELS,
    team_label,
    team_value
)
from gui.appearance import apply_appearance

from tkinter import messagebox

from config.settings_actions import (
    restore_editable_defaults,
    check_ollama_connection
)

from gui.target_enrollment_panel import TargetEnrollmentPanel

from config.settings_persistence import (
    persist_configuration
)

from config.settings_collector import (
    EDITABLE_FIELDS,
    collect_settings
)

from config.settings_manager import (
    get_default_settings,
    load_settings_strict as load_settings
)


STARTUP_VIEW_LABELS = {
    "workspace": "VERRAL Workspace",
    "dashboard": "Dashboard"
}

STARTUP_VIEW_VALUES = {
    label: key for key, label in STARTUP_VIEW_LABELS.items()
}


class SettingsPage(ctk.CTkScrollableFrame):

    def __init__(self, master, state_provider=None):

        super().__init__(master)

        self.state_provider = state_provider

        self.fields = {}
        self.settings = None
        self.load_error = None

        self.load_configuration()

        self.build_interface()

        self.update_configuration_status()

    def apply_hardware_profile(self, label):
        from config.ai_profiles import (
            recommended_generation_settings
        )

        if self.load_error is not None:
            return False

        values = recommended_generation_settings(
            label.lower()
        )

        for key, value in values.items():
            field = self.fields[("ai", key)]

            field.delete(0, "end")
            field.insert(0, str(value))

        self.status.configure(
            text=(
                f"{label} profile selected. "
                "Suggested generation limits applied to draft. "
                "Save configuration to activate."
            ),
            text_color="#60a5fa"
        )

        return True

    def select_team_color(self, label):

        if getattr(self, "_team_switching", False):
            return False

        self._team_switching = True

        previous = self.settings["appearance"].get(
            "color_scheme", "blue"
        )

        try:
            if self.load_error is not None:
                raise RuntimeError("Configuration unavailable")

            if not callable(self.state_provider):
                raise RuntimeError("Application state unavailable")

            team = team_value(label)

            scanning, chat_busy = self.state_provider()

            candidate = deepcopy(self.settings)
            candidate["appearance"]["color_scheme"] = team

            result, changed = persist_configuration(
                self.settings,
                candidate,
                scanning=scanning,
                chat_busy=chat_busy,
                load_error=self.load_error
            )

        except (OSError, ValueError, RuntimeError, TypeError) as error:

            self.color_scheme_menu.set(team_label(previous))

            self.status.configure(
                text=f"Color scheme not saved: {error}",
                text_color="#ef4444"
            )

            return False

        finally:
            self._team_switching = False

        self.settings = result

        try:
            apply_team_theme(
                team,
                root=self.winfo_toplevel()
            )

        except (OSError, ValueError, RuntimeError) as error:

            self.status.configure(
                text=f"Color saved, display update failed: {error}",
                text_color="#d97706"
            )

            return False

        self.status.configure(
            text=f"{label} color scheme saved.",
            text_color="#22c55e"
        )

        return True


    def load_configuration(self):
        """Load validated persistent settings."""

        try:
            self.settings = load_settings()
            self.load_error = None

        except (OSError, ValueError) as error:

            self.settings = get_default_settings()
            self.load_error = type(error).__name__

    def update_configuration_status(self):
        """Display the configuration loading result."""

        if self.load_error is not None:

            self.status.configure(
                text=(
                    "Configuration loading failed: "
                    + self.load_error
                    + ". Displaying defaults for reference only. "
                    "Saved configuration was not modified."
                ),
                text_color="#ef4444"
            )

        else:

            self.status.configure(
                text=(
                    "Configuration loaded successfully. "
                    "Draft editing enabled. Validate or save configuration."
                ),
                text_color="#22c55e"
            )

    def configuration_field_state(self, readonly=False):
        """Determine whether draft editing is permitted."""

        if readonly or self.load_error is not None:
            return "disabled"

        return "normal"

    def collect_configuration(self):
        """Collect and validate editable GUI values."""

        if self.load_error is not None:
            raise ValueError(
                "Configuration loading failed"
            )

        values = {}

        for section, key in EDITABLE_FIELDS:

            if (section, key) == ("appearance", "theme"):

                values[(section, key)] = (
                    self.theme_menu.get()
                )

            else:

                field = self.fields.get(
                    (section, key)
                )

                if field is None:
                    raise ValueError(
                        f"Missing configuration field: {key}"
                    )

                values[(section, key)] = field.get()

        menu = getattr(self, "color_scheme_menu", None)

        if menu is not None:
            values[("appearance", "color_scheme")] = (
                team_value(menu.get())
            )

        menu = getattr(self, "startup_view_menu", None)

        if menu is not None:
            value = STARTUP_VIEW_VALUES.get(menu.get())

            if value is None:
                raise ValueError("Invalid startup view")

            values[("appearance", "startup_view")] = value

        return collect_settings(
            self.settings,
            values
        )

    def validate_configuration(self):
        """Validate the current draft without saving."""

        try:

            self.collect_configuration()

        except ValueError as error:

            self.status.configure(
                text=f"Validation failed: {error}",
                text_color="#ef4444"
            )

            return False

        self.status.configure(
            text=(
                "Configuration draft is valid. "
                "No settings have been saved."
            ),
            text_color="#22c55e"
        )

        return True

    def save_configuration(self):
        """Validate and persist the current draft."""

        try:

            if not callable(self.state_provider):

                raise RuntimeError(
                    "Application state unavailable"
                )

            scanning, chat_busy = self.state_provider()

            candidate = self.collect_configuration()

            result, changed = persist_configuration(
                self.settings,
                candidate,
                scanning=scanning,
                chat_busy=chat_busy,
                load_error=self.load_error
            )

        except (OSError, ValueError, RuntimeError, TypeError) as error:

            self.status.configure(
                text=f"Save failed: {error}",
                text_color="#ef4444"
            )

            return False

        self.settings = result
        root_provider = getattr(self, "winfo_toplevel", None)

        apply_appearance(
            self.settings,
            root=root_provider() if callable(root_provider) else None
        )

        if changed:

            message = "Configuration saved successfully."

        else:

            message = "No configuration changes required."

        self.status.configure(
            text=message,
            text_color="#22c55e"
        )

        return True

    def require_idle(self):

        if not callable(self.state_provider):
            raise RuntimeError("Application state unavailable")

        scanning, chat_busy = self.state_provider()

        if (
            type(scanning) is not bool
            or type(chat_busy) is not bool
        ):
            raise ValueError("Invalid application state")

        if scanning or chat_busy:
            raise RuntimeError(
                "Operation unavailable during active processing"
            )

    def action_failed(self, action, error):

        self.status.configure(
            text=f"{action} failed: {type(error).__name__}",
            text_color="#ef4444"
        )

        return False

    def reload_configuration(self):

        try:
            self.require_idle()

            if not messagebox.askyesno(
                "Reload Settings",
                "Discard unsaved changes and reload saved settings?"
            ):
                return False

            self.require_idle()

        except (OSError, ValueError, RuntimeError, TypeError) as error:
            return self.action_failed("Reload", error)

        self.load_configuration()

        for child in self.winfo_children():
            child.destroy()

        self.fields.clear()

        self.build_interface()
        self.update_configuration_status()

        return self.load_error is None

    def restore_configuration_defaults(self):

        try:
            self.require_idle()

            if self.load_error is not None:
                raise RuntimeError("Configuration loading failed")

            if not messagebox.askyesno(
                "Restore Defaults",
                "Restore editable settings to defaults as an unsaved draft?"
            ):
                return False

            self.require_idle()

            draft = restore_editable_defaults(self.settings)

            for section, key in EDITABLE_FIELDS:

                value = str(draft[section][key])

                if (section, key) == ("appearance", "theme"):
                    self.theme_menu.set(value)

                else:
                    field = self.fields[(section, key)]
                    field.delete(0, "end")
                    field.insert(0, value)

            menu = getattr(self, "color_scheme_menu", None)
            if menu is not None:
                menu.set(team_label(
                    self.settings["appearance"].get("color_scheme", "blue")
                ))
                menu.configure(state=self.configuration_field_state())

            menu = getattr(self, "startup_view_menu", None)

            if menu is not None:
                menu.set(
                    STARTUP_VIEW_LABELS[
                        draft["appearance"]["startup_view"]
                    ]
                )
                menu.configure(
                    state=self.configuration_field_state()
                )

        except (OSError, ValueError, RuntimeError, TypeError) as error:
            return self.action_failed("Restore defaults", error)

        self.status.configure(
            text=(
                "Editable defaults restored as a draft. "
                "Save Settings to persist changes."
            ),
            text_color="#22c55e"
        )

        return True

    def test_connection(self):

        try:
            self.require_idle()

            candidate = self.collect_configuration()

            if not messagebox.askyesno(
                "Test Connection",
                "Check the configured Ollama server and model? "
                "No AI inference will be requested."
            ):
                return False

            self.require_idle()

            self.status.configure(
                text="Checking Ollama connection...",
                text_color="gray"
            )

            self.update_idletasks()

            result = check_ollama_connection(
                candidate,
                authorized=True
            )

        except (OSError, ValueError, RuntimeError, TypeError) as error:
            return self.action_failed("Connection test", error)

        available = result["model_available"]

        self.status.configure(
            text=(
                "Ollama reachable. Configured model available."
                if available else
                "Ollama reachable. Configured model not installed."
            ),
            text_color="#22c55e" if available else "#eab308"
        )

        return available

    def select_settings_tab(self, name):
        if name not in self.settings_tabs:
            raise ValueError("Unknown settings tab")

        for frame in self.settings_tabs.values():
            frame.pack_forget()

        self.settings_tabs[name].pack(fill="x", expand=True)
        self.settings_tab_menu.set(name)
        self.active_settings_tab = name

    def create_section(self, title, parent=None):

        section = ctk.CTkFrame(
            self if parent is None else parent
        )

        section.pack(
            fill="x",
            padx=10,
            pady=8
        )

        ctk.CTkLabel(
            section,
            text=title,
            font=("Arial", 18, "bold")
        ).pack(
            anchor="w",
            padx=15,
            pady=(15, 10)
        )

        return section

    def create_field(
        self,
        parent,
        label,
        section,
        key,
        readonly=False
    ):

        row = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        row.pack(
            fill="x",
            padx=15,
            pady=5
        )

        ctk.CTkLabel(
            row,
            text=label,
            anchor="w"
        ).pack(side="left")

        entry = ctk.CTkEntry(
            row,
            width=230
        )

        entry.pack(side="right")

        value = self.settings[section][key]

        entry.insert(0, str(value))

        entry.configure(
            state=self.configuration_field_state(readonly)
        )

        self.fields[(section, key)] = entry

        return entry

    def build_interface(self):

        ctk.CTkLabel(
            self,
            text="Application configuration",
            font=("Arial", 15),
            text_color="gray"
        ).pack(
            anchor="w",
            padx=15,
            pady=(5, 10)
        )

        tabs = (
            "General", "Red Team", "Blue Team", "Purple Team"
        )

        self.settings_tab_menu = ctk.CTkSegmentedButton(
            self,
            values=list(tabs),
            command=self.select_settings_tab
        )
        self.settings_tab_menu.pack(
            fill="x", padx=10, pady=(0, 15)
        )

        tab_body = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        tab_body.pack(fill="both", expand=True)

        self.settings_tabs = {
            name: ctk.CTkFrame(
                tab_body, fg_color="transparent"
            )
            for name in tabs
        }

        initial = getattr(
            self, "active_settings_tab", "General"
        )
        self.select_settings_tab(initial)

        general = self.settings_tabs["General"]
        red = self.settings_tabs["Red Team"]
        blue = self.settings_tabs["Blue Team"]
        purple = self.settings_tabs["Purple Team"]

        appearance = self.create_section(
            "Appearance", general
        )

        self.theme_menu = ctk.CTkOptionMenu(
            appearance,
            values=["dark", "light", "system"]
        )

        self.theme_menu.set(
            self.settings["appearance"]["theme"]
        )

        self.theme_menu.configure(
            state=self.configuration_field_state()
        )

        self.theme_menu.pack(
            anchor="w",
            padx=15,
            pady=(5, 15)
        )

        ctk.CTkLabel(
            appearance,
            text="Workstation Color Scheme"
        ).pack(anchor="w", padx=15, pady=5)

        self.color_scheme_menu = ctk.CTkOptionMenu(
            appearance,
            values=list(TEAM_LABELS.values()),
            command=self.select_team_color
        )

        self.color_scheme_menu.set(
            team_label(
                self.settings["appearance"].get(
                    "color_scheme", "blue"
                )
            )
        )

        self.color_scheme_menu.configure(
            state=self.configuration_field_state()
        )

        self.color_scheme_menu.pack(
            anchor="w", padx=15, pady=(5, 15)
        )


        ctk.CTkLabel(
            appearance,
            text="Application Startup"
        ).pack(anchor="w", padx=15, pady=5)

        self.startup_view_menu = ctk.CTkOptionMenu(
            appearance,
            values=list(STARTUP_VIEW_LABELS.values()),
            width=200
        )

        self.startup_view_menu.set(
            STARTUP_VIEW_LABELS[
                self.settings["appearance"].get(
                    "startup_view", "workspace"
                )
            ]
        )

        self.startup_view_menu.configure(
            state=self.configuration_field_state()
        )

        self.startup_view_menu.pack(
            anchor="w", padx=15, pady=5
        )

        ctk.CTkLabel(
            appearance,
            text="Workspace opens in Agent mode after 5 seconds. "
                 "Changes apply on the next launch.",
            wraplength=450,
            justify="left",
            text_color="gray"
        ).pack(anchor="w", padx=15, pady=(0, 15))

        ai = self.create_section(
            "AI Configuration", general
        )

        self.create_field(
            ai, "Provider",
            "ai", "provider", True
        )

        self.create_field(
            ai, "Server endpoint",
            "ai", "endpoint"
        )

        from gui.model_selector import ModelSelector

        ctk.CTkLabel(
            ai,
            text="AI model"
        ).pack(anchor="w", padx=15, pady=(10, 3))

        self.model_selector = ModelSelector(
            ai,
            self.settings["ai"]["model"],
            settings_provider=lambda: deepcopy(self.settings),
            state_provider=self.state_provider,
            state=self.configuration_field_state()
        )

        self.model_selector.pack(
            fill="x", padx=15, pady=(0, 15)
        )

        self.fields[("ai", "model")] = (
            self.model_selector.combo
        )

        from gui.ai_profile_selector import HardwareProfileField

        ctk.CTkLabel(
            ai,
            text="AI performance profile"
        ).pack(anchor="w", padx=15, pady=(10, 3))

        self.hardware_profile_menu = HardwareProfileField(
            ai,
            command=self.apply_hardware_profile,
            state=self.configuration_field_state()
        )

        self.hardware_profile_menu.set(
            self.settings["ai"].get(
                "hardware_profile", "balanced"
            )
        )

        self.hardware_profile_menu.pack(
            anchor="w", padx=15, pady=(0, 5)
        )

        self.fields[("ai", "hardware_profile")] = (
            self.hardware_profile_menu
        )

        ctk.CTkLabel(
            ai,
            text="Choose according to the computer running Ollama.",
            text_color="gray"
        ).pack(anchor="w", padx=15, pady=(0, 15))

        timeouts = self.create_section(
            "Connection Timeouts", general
        )

        for label, key in [
            ("Connection timeout (s)", "connection_timeout"),
            ("Read timeout (s)", "read_timeout"),
            ("Tool selection timeout (s)", "selection_read_timeout")
        ]:

            self.create_field(
                timeouts, label, "ai", key
            )

        generation = self.create_section(
            "Chat and Agent Generation", general
        )

        for label, key in [
            ("Chat token limit", "chat_token_limit"),
            ("Tool selection token limit", "tool_selection_token_limit"),
            ("Chat temperature", "chat_temperature"),
            ("Selection temperature", "selection_temperature")
        ]:

            self.create_field(
                generation, label, "ai", key
            )

        assessment = self.create_section(
            "AI Assessment Parameters", red
        )

        self.create_field(
            assessment, "Assessment token limit",
            "ai", "assessment_token_limit"
        )
        self.create_field(
            assessment, "Assessment temperature",
            "ai", "assessment_temperature"
        )

        scanner = self.create_section(
            "Scanner Configuration", red
        )

        self.create_field(
            scanner, "Scanner timeout (s)",
            "scanner", "timeout"
        )

        security = self.create_section(
            "Security and Authorization", general
        )

        self.create_field(
            security, "Authorized target",
            "security", "authorized_target", True
        )

        ctk.CTkLabel(
            security,
            text="Select an individually authorized laboratory target.",
            text_color="gray"
        ).pack(
            anchor="w",
            padx=15,
            pady=(5, 15)
        )

        self.enrollment_panel = TargetEnrollmentPanel(
            security,
            state_provider=self.state_provider,
            load_error=self.load_error
        )

        self.enrollment_panel.pack(
            fill="x",
            padx=15,
            pady=(5, 15)
        )

        red_scope = self.create_section(
            "Assessment Authorization", red
        )
        ctk.CTkButton(
            red_scope,
            text="Open Shared Authorization Settings",
            command=lambda: self.select_settings_tab("General")
        ).pack(fill="x", padx=15, pady=(5, 15))

        blue_capture = self.create_section(
            "Packet Capture and Analysis", blue
        )
        ctk.CTkLabel(
            blue_capture,
            text=(
                "Capture parameters are selected per investigation "
                "in the Blue Team workspace."
            ),
            wraplength=450,
            justify="left"
        ).pack(anchor="w", padx=15, pady=(5, 15))

        purple_correlation = self.create_section(
            "Evidence Correlation", purple
        )
        ctk.CTkLabel(
            purple_correlation,
            text=(
                "Assessment and packet evidence are selected "
                "in the Purple Team workspace."
            ),
            wraplength=450,
            justify="left"
        ).pack(anchor="w", padx=15, pady=(5, 15))

        controls = self.create_section(
            "Shared Configuration Management"
        )
        ctk.CTkLabel(
            controls,
            text="Validate and save changes across all settings tabs.",
            text_color="gray",
            wraplength=450,
            justify="left"
        ).pack(anchor="w", padx=15, pady=(0, 10))

        self.validate_button = ctk.CTkButton(
            controls,
            text="Validate Settings",
            command=self.validate_configuration,
            state=self.configuration_field_state()
        )

        self.validate_button.pack(
            fill="x",
            padx=15,
            pady=5
        )

        self.save_button = ctk.CTkButton(
            controls,
            text="Save Settings",
            command=self.save_configuration,
            state=(
                self.configuration_field_state()
                if callable(self.state_provider)
                else "disabled"
            )
        )

        self.save_button.pack(
            fill="x",
            padx=15,
            pady=5
        )

        for label, callback in [
            ("Reload Settings", self.reload_configuration),
            ("Restore Defaults", self.restore_configuration_defaults),
            ("Test Connection", self.test_connection)
        ]:

            enabled = callable(self.state_provider) and (
                label == "Reload Settings"
                or self.load_error is None
            )

            ctk.CTkButton(
                controls,
                text=label,
                command=callback,
                state="normal" if enabled else "disabled"
            ).pack(
                fill="x",
                padx=15,
                pady=5
            )

        self.status = ctk.CTkLabel(
            self,
            text="Configuration management ready.",
            text_color="gray",
            wraplength=450
        )

        self.status.pack(
            padx=15,
            pady=15
        )
