"""Supervised live capture controls."""

import json
import customtkinter as ctk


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
            text="Authorized scope: 127.0.0.1 | Interface: lo",
        ).pack(anchor="w", padx=20, pady=5)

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
            controls, text="Duration (1–15s)"
        ).grid(row=0, column=2, padx=10, pady=5)

        self.duration = ctk.CTkEntry(
            controls, width=100
        )

        self.duration.insert(0, "5")

        self.duration.grid(
            row=1, column=2, padx=10, pady=10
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


    def submit(self):

        if self.busy:
            return

        if self.permission.get() != 1:
            self.show_error("Explicit authorization required.")
            return

        try:
            port = int(self.port.get())
            duration = int(self.duration.get())

            self.launch_callback(
                port,
                self.protocol.get(),
                duration,
                authorized=True,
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
            self.permission,
            self.start_button,
        ):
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
