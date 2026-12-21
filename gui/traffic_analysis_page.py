"""Graphical interface for offline traffic assessments."""

import json
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk


class TrafficAnalysisPage(ctk.CTkFrame):

    def __init__(
        self, master, launch_callback, *,
        title="Blue Team — Traffic Analysis",
        description="Analyze authorized PCAP or PCAPNG evidence.",
        run_text="Analyze Traffic",
        permission_text="I am authorized to inspect this capture.",
    ):
        super().__init__(master)

        self.launch_callback = launch_callback
        self.capture_path = None
        self.busy = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(6, weight=1)

        ctk.CTkLabel(
            self,
            text=title,
            font=ctk.CTkFont(size=24, weight="bold"),
        ).grid(
            row=0, column=0,
            padx=24, pady=(20, 8),
            sticky="w",
        )

        ctk.CTkLabel(
            self,
            text=description,
        ).grid(
            row=1, column=0,
            padx=24, pady=5,
            sticky="w",
        )

        self.filename = ctk.CTkLabel(
            self,
            text="No capture selected",
        )

        self.filename.grid(
            row=2, column=0,
            padx=24, pady=10,
            sticky="w",
        )

        controls = ctk.CTkFrame(
            self, fg_color="transparent"
        )

        self.controls = controls

        controls.grid(
            row=3, column=0,
            padx=24, pady=8,
            sticky="w",
        )

        self.select_button = ctk.CTkButton(
            controls,
            text="Open Capture",
            command=self.choose_capture,
        )

        self.select_button.pack(
            side="left", padx=(0, 12)
        )

        self.run_button = ctk.CTkButton(
            controls,
            text=run_text,
            command=self.submit,
        )

        self.run_button.pack(side="left")

        self.permission = ctk.CTkCheckBox(
            self,
            text=permission_text,
        )

        self.permission.grid(
            row=4, column=0,
            padx=24, pady=12,
            sticky="w",
        )

        self.status = ctk.CTkLabel(
            self,
            text="Ready — offline analysis only",
        )

        self.status.grid(
            row=5, column=0,
            padx=24, pady=8,
            sticky="w",
        )

        self.output = ctk.CTkTextbox(
            self,
            wrap="word",
        )

        self.output.grid(
            row=6, column=0,
            padx=24, pady=(10, 24),
            sticky="nsew",
        )

        self.output.configure(state="disabled")


    def choose_capture(self):
        if self.busy:
            return

        filename = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Select authorized packet evidence",
            filetypes=[
                ("Packet captures", "*.pcap *.pcapng"),
                ("PCAP files", "*.pcap"),
                ("PCAPNG files", "*.pcapng"),
            ],
        )

        if filename:
            self.capture_path = filename
            self.filename.configure(
                text=Path(filename).name
            )
            self.permission.deselect()


    def submit(self):
        if self.busy:
            return

        if not self.capture_path:
            self.show_error("Select a capture first.")
            return

        if self.permission.get() != 1:
            self.show_error(
                "Explicit authorization is required."
            )
            return

        try:
            self.launch_callback(
                self.capture_path,
                authorized=True,
            )

        except Exception as error:
            self.show_error(
                f"Could not start: {type(error).__name__}"
            )
            return

        self.permission.deselect()
        self.set_busy(True)


    def set_busy(self, busy):
        self.busy = bool(busy)

        state = "disabled" if self.busy else "normal"

        for widget in (
            self.select_button,
            self.run_button,
            self.permission,
        ):
            widget.configure(state=state)

        if self.busy:
            self.status.configure(
                text="Analyzing packet metadata...",
                text_color="#eab308",
            )


    def show_error(self, message):
        self.set_busy(False)

        self.status.configure(
            text=message,
            text_color="#ef4444",
        )


    def show_result(self, result):
        self.set_busy(False)

        summary = result["summary"]

        report_name = Path(
            result["report_path"]
        ).name

        output = (
            "BLUE TEAM TRAFFIC ASSESSMENT\n\n"
            f"Operation ID: {result['operation_id']}\n"
            f"Report: {report_name}\n\n"
            + json.dumps(summary, indent=4)
        )

        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", output)
        self.output.configure(state="disabled")

        if result["completion_audited"]:
            self.status.configure(
                text="Traffic assessment complete",
                text_color="#22c55e",
            )
        else:
            self.status.configure(
                text="Report saved — completion audit failed",
                text_color="#eab308",
            )
