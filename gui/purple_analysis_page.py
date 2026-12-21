"""Graphical Purple Team evidence correlation."""

import json

from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk

from gui.traffic_analysis_page import TrafficAnalysisPage


class PurpleAnalysisPage(TrafficAnalysisPage):

    def __init__(self, master, launch_callback):

        super().__init__(
            master,
            launch_callback,
            title="Purple Team — Evidence Correlation",
            description="Compare an Nmap report with offline packet evidence.",
            run_text="Correlate Evidence",
            permission_text="I am authorized to inspect both evidence sources.",
        )

        self.report_path = None

        self.report_button = ctk.CTkButton(
            self.controls,
            text="Open Nmap Report",
            command=self.choose_report,
        )

        self.report_button.pack(
            side="left",
            before=self.select_button,
            padx=(0, 12),
        )

        self.update_filenames()


    def update_filenames(self):

        report = (
            Path(self.report_path).name
            if self.report_path else "Not selected"
        )

        capture = (
            Path(self.capture_path).name
            if self.capture_path else "Not selected"
        )

        self.filename.configure(
            text=f"Nmap report: {report}\nCapture: {capture}",
            justify="left",
        )


    def choose_report(self):

        if self.busy:
            return

        filename = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Select authorized Nmap assessment",
            initialdir=str(
                Path(__file__).resolve().parents[1] / "reports"
            ),
            filetypes=[
                ("Nmap JSON reports", "assessment_*.json")
            ],
        )

        if filename:
            self.report_path = filename
            self.permission.deselect()
            self.update_filenames()


    def choose_capture(self):
        super().choose_capture()
        self.update_filenames()


    def submit(self):

        if self.busy:
            return

        if not self.report_path or not self.capture_path:
            self.show_error("Select both evidence sources.")
            return

        if self.permission.get() != 1:
            self.show_error("Explicit authorization required.")
            return

        try:
            self.launch_callback(
                self.report_path,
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

        super().set_busy(busy)

        self.report_button.configure(
            state="disabled" if busy else "normal"
        )

        if busy:
            self.status.configure(
                text="Correlating evidence..."
            )


    def show_result(self, result):

        self.set_busy(False)

        output = (
            "PURPLE TEAM EVIDENCE CORRELATION\n\n"
            f"Operation ID: {result['operation_id']}\n"
            f"Report: {Path(result['report_path']).name}\n\n"
            + json.dumps(
                result["correlation"], indent=4
            )
        )

        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", output)
        self.output.configure(state="disabled")

        if result["completion_audited"]:
            self.status.configure(
                text="Purple Team correlation complete",
                text_color="#22c55e",
            )
        else:
            self.status.configure(
                text="Report saved — completion audit failed",
                text_color="#eab308",
            )
