"""Supervised live capture controls."""

import json
import customtkinter as ctk
from tools.capture_options import load_capture_options
from tools.capture_suggestions import (
    suggest_capture_endpoint,
    suggest_profile_port
)
from config.environment_profile_store import load_profiles
from config.settings_manager import load_settings_strict



class LiveCapturePage(ctk.CTkFrame):

    def __init__(
        self,
        master,
        launch_callback,
        analyze_callback,
        inspect_callback,
    ):
        super().__init__(master)

        self.launch_callback = launch_callback
        self.analyze_callback = analyze_callback
        self.inspect_callback = inspect_callback

        self.busy = False
        self.result = None

        ctk.CTkLabel(
            self,
            text="Live Packet Capture",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).pack(anchor="w", padx=20, pady=(15, 5))

        ctk.CTkLabel(
            self,
            text="Select an authorized capture endpoint pair.",
        ).pack(anchor="w", padx=20, pady=5)

        endpoints = ctk.CTkFrame(self)

        endpoints.pack(fill="x", padx=20, pady=5)

        self.endpoint_options = {}

        self.endpoint_menu = ctk.CTkOptionMenu(
            endpoints,
            values=["Select authorized endpoints"],
            command=self.handle_endpoint_selection
        )

        self.endpoint_menu.pack(
            side="left", fill="x", expand=True, padx=5, pady=8
        )

        self.endpoint_refresh = ctk.CTkButton(
            endpoints,
            text="Refresh",
            width=100,
            command=self.refresh_endpoints
        )

        self.endpoint_refresh.pack(side="left", padx=5)

        controls = ctk.CTkFrame(self)
        controls.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            controls, text="Port"
        ).grid(row=0, column=0, padx=10, pady=5)

        self.port = ctk.CTkEntry(
            controls, placeholder_text="8000"
        )

        self.port.grid(
            row=1, column=0, padx=10, pady=10
        )

        ctk.CTkLabel(
            controls, text="Protocol"
        ).grid(row=0, column=1, padx=10, pady=5)

        self.protocol = ctk.CTkOptionMenu(
            controls, values=["tcp", "udp"]
        )

        self.protocol.grid(
            row=1, column=1, padx=10, pady=10
        )

        ctk.CTkLabel(
            controls, text="Duration (1–120s)"
        ).grid(row=0, column=2, padx=10, pady=5)

        self.duration = ctk.CTkEntry(
            controls, width=100
        )

        self.duration.insert(0, "5")

        self.duration.grid(
            row=1, column=2, padx=10, pady=10
        )

        ctk.CTkLabel(
            controls, text="Packets (1–2000)"
        ).grid(row=0, column=3, padx=10, pady=5)

        self.packet_limit = ctk.CTkEntry(
            controls, width=100
        )

        self.packet_limit.insert(0, "500")

        self.packet_limit.grid(
            row=1, column=3, padx=10, pady=10
        )

        self.permission = ctk.CTkCheckBox(
            self,
            text="I authorize capture and retention of this raw packet evidence.",
        )

        self.permission.pack(
            anchor="w", padx=20, pady=10
        )

        buttons = ctk.CTkFrame(
            self, fg_color="transparent"
        )

        buttons.pack(fill="x", padx=20, pady=10)

        self.start_button = ctk.CTkButton(
            buttons,
            text="Start Capture",
            command=self.submit,
        )

        self.start_button.pack(side="left", padx=5)

        self.analyze_button = ctk.CTkButton(
            buttons,
            text="Analyze PCAP",
            command=lambda: self.perform(
                self.analyze_callback
            ),
            state="disabled",
        )

        self.analyze_button.pack(side="left", padx=5)

        self.inspect_button = ctk.CTkButton(
            buttons,
            text="Inspect in Wireshark",
            command=lambda: self.perform(
                self.inspect_callback
            ),
            state="disabled",
        )

        self.inspect_button.pack(side="left", padx=5)

        self.status = ctk.CTkLabel(
            self,
            text="Ready — full packet evidence",
        )

        self.status.pack(anchor="w", padx=20, pady=5)

        self.output = ctk.CTkTextbox(
            self, wrap="word"
        )

        self.output.pack(
            fill="both", expand=True, padx=20, pady=(5, 15)
        )

        self.output.configure(state="disabled")
        self.refresh_endpoints()


    def handle_endpoint_selection(self, label):
        if self.busy:
            return

        self.permission.deselect()

        endpoint = self.endpoint_options.get(label)

        if endpoint is None:
            return

        port = suggest_profile_port(
            endpoint.peer_address,
            getattr(self, "capture_profiles", ())
        )

        self.port.delete(0, "end")

        if port is not None:
            self.port.insert(0, str(port))
            self.protocol.set("tcp")

    def refresh_endpoints(self):
        if self.busy:
            return False

        previous = self.endpoint_menu.get()
        previous_target = getattr(
            self, "_active_capture_target", None
        )

        placeholder = "Select authorized endpoints"

        try:
            self.endpoint_options = load_capture_options()
            settings = load_settings_strict()

            target = settings["security"]["authorized_target"]

            self.capture_profiles = load_profiles()

            suggested, port = suggest_capture_endpoint(
                self.endpoint_options,
                target,
                self.capture_profiles
            )

        except (OSError, ValueError, RuntimeError) as error:
            self.endpoint_options = {}
            self.capture_profiles = ()
            target = None
            suggested = None

            self.status.configure(
                text=f"Endpoint discovery failed: {error}",
                text_color="#ef4444"
            )

        choices = list(self.endpoint_options)

        self.endpoint_menu.configure(
            values=[placeholder] + choices,
            state="normal" if choices else "disabled"
        )

        if (
            target == previous_target
            and previous in self.endpoint_options
        ):
            self.endpoint_menu.set(previous)

        else:
            selection = suggested or placeholder
            self.endpoint_menu.set(selection)
            self.handle_endpoint_selection(selection)

        self._active_capture_target = target

        self.start_button.configure(
            state="normal" if choices else "disabled"
        )

        return bool(choices)

    def submit(self):

        if self.busy:
            return

        if self.permission.get() != 1:
            self.show_error("Explicit authorization required.")
            return

        try:
            port = int(self.port.get())
            duration = int(self.duration.get())

            field = getattr(self, "packet_limit", None)

            limit = int(field.get()) if field is not None else 500

            options = (
                {"packet_limit": limit}
                if limit != 500
                else {}
            )

            menu = getattr(self, "endpoint_menu", None)

            if menu is not None:

                endpoint = self.endpoint_options.get(menu.get())

                if endpoint is None:
                    raise ValueError("Select an authorized capture endpoint")

                options["endpoints"] = endpoint

            self.launch_callback(
                port,
                self.protocol.get(),
                duration,
                authorized=True,
                **options,
            )

        except Exception as error:
            self.show_error(
                f"Capture rejected: {type(error).__name__}"
            )
            return

        self.result = None
        self.permission.deselect()
        self.set_busy(True)


    def perform(self, callback):

        if self.busy or self.result is None:
            return

        try:
            callback(self.result)

        except Exception as error:
            self.show_error(
                f"Action failed: {type(error).__name__}"
            )


    def set_busy(self, busy):

        self.busy = bool(busy)

        state = "disabled" if busy else "normal"

        for widget in (
            self.port,
            self.protocol,
            self.duration,
            getattr(self, "packet_limit", None),
            getattr(self, "endpoint_menu", None),
            getattr(self, "endpoint_refresh", None),
            self.permission,
            self.start_button,
        ):
            if widget is not None:
                widget.configure(state=state)

        evidence_state = (
            "normal"
            if not busy and self.result is not None
            else "disabled"
        )

        self.analyze_button.configure(
            state=evidence_state
        )

        self.inspect_button.configure(
            state=evidence_state
        )

        if busy:
            self.status.configure(
                text="Collecting live packet evidence...",
                text_color="#eab308",
            )


    def show_error(self, message):

        self.set_busy(False)

        self.status.configure(
            text=message,
            text_color="#ef4444",
        )


    def show_result(self, result):

        self.result = result
        self.set_busy(False)

        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert(
            "1.0", json.dumps(result, indent=4)
        )
        self.output.configure(state="disabled")

        self.status.configure(
            text=(
                "Raw PCAP saved successfully"
                if result["completion_audited"]
                else "PCAP saved — completion audit failed"
            ),
            text_color=(
                "#22c55e"
                if result["completion_audited"]
                else "#eab308"
            ),
        )
