
import sys
import json
import queue
import threading
import requests
from pathlib import Path
from datetime import datetime, timezone
from tkinter import messagebox

import customtkinter as ctk

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config.app_info import (
    APP_NAME, CREATOR, application_title, about_text
)

from tools.network_scanner import scan_localhost
from config.target_selection import configured_target_label
from agent.pentest_agent import analyze_scan
from agent.tool_selector import select_tool
from tools.report_generator import save_report
from tools.activity_logger import log_event
from tools.activity_reader import read_activity
from tools.activity_statistics import calculate_statistics
from gui.settings_page import SettingsPage
from gui.traffic_analysis_page import TrafficAnalysisPage
from gui.traffic_worker import execute_traffic
from gui.packet_explorer_page import PacketExplorerPage
from gui.packet_explorer_worker import execute_packet_explorer
from gui.purple_worker import execute_purple
from gui.live_capture_page import LiveCapturePage
from gui.quick_authorization_panel import QuickAuthorizationPanel
from gui.environment_profile_panel import EnvironmentProfilePanel
from gui.live_capture_worker import execute_live_capture
from tools.live_capture import validate_request
from tools.capture_access import validate_capture_file, open_raw_capture
from gui.purple_analysis_page import PurpleAnalysisPage
from gui.evidence_handoff import (
    apply_capture, remember_capture,
    transfer_selected_capture
)
from tools.purple_report_view import render_purple_markdown
from tools.traffic_report_view import render_traffic_markdown
from tools.packet_explorer_report_view import render_packet_explorer_markdown
from config.assessment_context import create_assessment_context
from tools.assessment_logger import log_assessment_event
from agent.assessment_runner import critical_audit
from gui.operation_state import Operation
from gui.worker_runtime import WorkerRuntime
from gui.operation_guard import (
    guarded_operation,
    block_during_operation,
    protected_flags
)

from gui.appearance import apply_saved_appearance

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

OLLAMA_URL = "http://192.168.56.1:11434/api/chat"
MODEL = "qwen2.5:3b"
MEMORY_FILE = (
    Path(__file__).resolve().parents[1]
    / "memory"
    / "conversation.json"
)

MAX_HISTORY = 20

CHAT_SYSTEM_PROMPT = (
    "You are a defensive cybersecurity assistant. "
    "Provide accurate, educational information. "
    "Distinguish verified facts from assumptions. "
    "Do not invent vulnerabilities or CVE identifiers. "
    "You cannot execute terminal commands. "
    "Testing requires an individually authorized selected target."
)

from gui.guided_panel import mount_guidance


from gui.dashboard_art import mount_dashboard_art

from gui.learning_workspace import (
    mount_learning_entry, mount_learning_workspace
)


class PentesterGUI(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title(f"{application_title()} | Created by {CREATOR}")
        self.geometry("1100x700")
        self.minsize(850, 550)

        self.scanning = False
        self.chat_busy = False
        self.agent_mode = "Chat"
        self.chat_output = ""
        self.chat_messages = [
            {
                "role": "system",
                "content": CHAT_SYSTEM_PROMPT
            }
        ]
        self.load_memory()
        self.scan_output = ""
        self.scan_status = "Ready"
        self._worker_runtime = WorkerRuntime()
        self._operation_state = self._worker_runtime.lifecycle.state
        self.events = self._worker_runtime.sink
        self.launch_worker = self._worker_runtime.launch
        self.current_page = "Dashboard"
        self._traffic_result = None
        self._traffic_error = None
        self._explorer_result = None
        self._explorer_error = None
        self._explorer_capture = None
        self._purple_result = None
        self._purple_error = None
        self._live_result = None
        self._live_error = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self, width=200, corner_radius=0
        )
        self.sidebar.grid(
            row=0, column=0, sticky="nsew"
        )
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text=APP_NAME.upper(),
            font=("Arial", 22, "bold")
        ).pack(pady=(30, 10))

        ctk.CTkButton(
            self.sidebar,
            text=f"About {APP_NAME}",
            height=28,
            command=lambda: messagebox.showinfo(
                f"About {APP_NAME}",
                about_text(),
                parent=self
            )
        ).pack(padx=10, pady=5)

        ctk.CTkLabel(
            self.sidebar,
            text="Qwen 2.5 3B",
            text_color="gray"
        ).pack(pady=(0, 25))

        for name in [
            "Dashboard",
            "Scanner",
            "Blue Team",
            "Purple Team",
            "AI Chat",
            "Reports",
            "History",
            "Settings"
        ]:
            ctk.CTkButton(
                self.sidebar,
                text=("Red Team" if name == "Scanner" else name),
                height=40,
                command=lambda n=name: self.show_page(n)
            ).pack(padx=15, pady=6, fill="x")

        ctk.CTkButton(
            self.sidebar,
            text="Exit",
            fg_color="#992222",
            hover_color="#771111",
            command=self.close_app
        ).pack(
            side="bottom", padx=15, pady=20, fill="x"
        )

        # Main content
        self.content = ctk.CTkFrame(
            self, corner_radius=10
        )
        self.content.grid(
            row=0, column=1,
            padx=20, pady=20,
            sticky="nsew"
        )

        self.protocol("WM_DELETE_WINDOW", self.close_app)
        self.show_page("Dashboard")
        self.after(100, self.process_events)

    def show_page(self, name):

        self.current_page = name

        for widget in self.content.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.content,
            text=("Red Team" if name == "Scanner" else name),
            font=("Arial", 28, "bold")
        ).pack(anchor="w", padx=25, pady=25)

        if name == "Dashboard":

            mount_learning_entry(self)
            mount_dashboard_art(self)
            self.create_card(
                "Authorized Target", configured_target_label()
            )
            self.create_card(
                "AI Model", "Qwen 2.5 3B"
            )
            self.create_card(
                "Execution Mode", "Supervised"
            )
            self.create_card(
                "Scanner Status", self.scan_status
            )

        elif name == "Guided Investigation":
            mount_learning_workspace(self)
        elif name == "Scanner":
            self.show_scanner()
        elif name == "Blue Team":
            self.show_traffic()

        elif name == "Purple Team":
            self.show_purple()

        elif name == "AI Chat":
            self.show_chat()

        elif name == "Reports":
            self.show_reports()

        elif name == "History":
            self.show_history()

        elif name == "Settings":
            self.show_settings()

        else:
            ctk.CTkLabel(
                self.content,
                text=f"{name} module under development.",
                font=("Arial", 16),
                text_color="gray"
            ).pack(pady=30)

    def show_traffic(self):

        self.mount_team_settings_shortcut("Blue Team")

        self.traffic_tabs = ctk.CTkTabview(self.content)

        self.traffic_tabs.pack(
            fill="both", expand=True,
            padx=15, pady=(0, 15),
        )

        offline = self.traffic_tabs.add("Offline Analysis")
        live = self.traffic_tabs.add("Live Capture")
        explorer = self.traffic_tabs.add("Packet Explorer")

        self.explorer_page = PacketExplorerPage(
            explorer,
            self.launch_packet_explorer,
            self.select_explorer_capture
        )
        self.explorer_page.pack(fill="both", expand=True)

        if self._explorer_capture is not None:
            self.explorer_page.set_capture(
                self._explorer_capture, notify=False
            )

        self.refresh_explorer()

        mount_guidance(offline, "blue")

        self.traffic_page = TrafficAnalysisPage(
            offline, self.launch_traffic
        )

        self.traffic_page.pack(fill="both", expand=True)

        mount_guidance(live, "blue")

        self.live_capture_page = LiveCapturePage(
            live,
            self.launch_live_capture,
            self.use_live_capture,
            self.inspect_live_capture,
        )

        self.capture_authorization = QuickAuthorizationPanel(
            live,
            state_provider=lambda: protected_flags(self),
            on_complete=self.live_capture_page.refresh_endpoints
        )

        self.capture_authorization.pack(
            fill="x", padx=15, pady=5
        )

        self.live_capture_page.pack(
            fill="both", expand=True
        )

        self.refresh_traffic()
        self.refresh_live_capture()

        correlation = self.traffic_tabs.add("Evidence Correlation")

        mount_guidance(correlation, "purple")

        self.purple_page = PurpleAnalysisPage(
            correlation, self.launch_purple
        )

        self.purple_page.pack(fill="both", expand=True)

        apply_capture(
            self.purple_page,
            getattr(self, "_investigation_capture", None)
        )

        ctk.CTkButton(
            self.traffic_page.controls,
            text="Use in Correlation",
            command=lambda: transfer_selected_capture(
                self, busy=any(protected_flags(self))
            )
        ).pack(side="left", padx=(12, 0))

        ctk.CTkButton(
            self.traffic_page.controls,
            text="Explore Packets",
            command=self.open_selected_capture_in_explorer
        ).pack(side="left", padx=(12, 0))

        self.refresh_purple()


    def select_explorer_capture(self, filename):
        self._explorer_capture = filename
        self._explorer_result = None
        self._explorer_error = None

    def open_selected_capture_in_explorer(self):
        if any(protected_flags(self)):
            return False

        filename = self.traffic_page.capture_path

        if not filename:
            self.traffic_page.show_error("Select a capture first.")
            return False

        self.explorer_page.set_capture(filename)
        self.traffic_tabs.set("Packet Explorer")
        return True

    def launch_packet_explorer(self, filename, *, authorized=False):
        if authorized is not True:
            raise PermissionError("Capture exploration authorization required")

        if any(protected_flags(self)):
            raise RuntimeError("Application is busy")

        self.launch_worker(
            Operation.PACKET_EXPLORATION,
            target=execute_packet_explorer,
            args=(self.events, filename, True)
        )

        self.select_explorer_capture(filename)
        remember_capture(self, filename)

        return True

    def _apply_explorer_event(self, event, value):
        if event == "explorer_result":
            try:
                result = json.loads(value)

                if (
                    not isinstance(result, dict)
                    or not isinstance(result.get("packets"), list)
                    or result.get("packet_count") != len(result["packets"])
                    or not isinstance(result.get("capture_name"), str)
                    or type(result.get("truncated")) is not bool
                ):
                    raise ValueError("Invalid explorer result")

                self._explorer_result = result
                self._explorer_error = None

            except (TypeError, ValueError):
                self._explorer_result = None
                self._explorer_error = "Invalid explorer result"

        elif event == "explorer_error":
            self._explorer_result = None
            self._explorer_error = value

        elif event == "explorer_finished":
            if self._explorer_result is None and self._explorer_error is None:
                self._explorer_error = "Explorer completed without a result"

    def refresh_explorer(self):
        if self.current_page != "Blue Team":
            return

        page = self.explorer_page

        if any(protected_flags(self)):
            page.set_busy(True)

            if self._operation_state.state is not Operation.PACKET_EXPLORATION:
                page.status.configure(
                    text="Another application operation is active"
                )

            return

        if self._explorer_error is not None:
            page.show_error(self._explorer_error)

        elif self._explorer_result is not None:
            page.show_result(self._explorer_result)

        else:
            page.set_busy(False)
            page.status.configure(
                text="Ready — offline investigation",
                text_color="gray"
            )

    def launch_traffic(self, filename, *, authorized=False):

        if authorized is not True:
            raise PermissionError(
                "Capture analysis authorization required"
            )

        if any(protected_flags(self)):
            raise RuntimeError("Application is busy")

        self.launch_worker(
            Operation.TRAFFIC_ANALYSIS,
            target=execute_traffic,
            args=(self.events, filename, True),
        )

        self._traffic_result = None
        self._traffic_error = None

        remember_capture(self, filename)


    def _apply_traffic_event(self, event, value):

        if event == "traffic_result":
            try:
                result = json.loads(value)

                if not isinstance(result, dict):
                    raise ValueError("Invalid traffic result")

                if not isinstance(
                    result.get("summary"), dict
                ):
                    raise ValueError("Invalid traffic summary")

                self._traffic_result = result
                self._traffic_error = None

            except (TypeError, ValueError):
                self._traffic_result = None
                self._traffic_error = "Invalid traffic result"

        elif event == "traffic_error":
            self._traffic_result = None
            self._traffic_error = value

        elif event == "traffic_finished":
            if (
                self._traffic_result is None
                and self._traffic_error is None
            ):
                self._traffic_error = (
                    "Traffic worker completed without a result"
                )


    def refresh_traffic(self):

        if self.current_page != "Blue Team":
            return

        page = self.traffic_page

        if any(protected_flags(self)):
            page.set_busy(True)

            if (
                self._operation_state.state
                is not Operation.TRAFFIC_ANALYSIS
            ):
                page.status.configure(
                    text="Another application operation is active"
                )

            return

        if self._traffic_error is not None:
            page.show_error(self._traffic_error)

        elif self._traffic_result is not None:
            page.show_result(self._traffic_result)

        else:
            page.set_busy(False)
            page.status.configure(
                text="Ready - offline analysis only",
                text_color=("gray10", "gray90"),
            )


    def show_purple(self):

        self.mount_team_settings_shortcut("Purple Team")

        mount_guidance(self.content, "purple")

        self.purple_page = PurpleAnalysisPage(
            self.content,
            self.launch_purple,
        )

        self.purple_page.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15),
        )

        self.refresh_purple()

        apply_capture(
            self.purple_page,
            getattr(self, "_investigation_capture", None)
        )


    def launch_purple(self, report_filename, capture_filename, *, authorized=False):

        if authorized is not True:
            raise PermissionError(
                "Capture analysis authorization required"
            )

        if any(protected_flags(self)):
            raise RuntimeError("Application is busy")

        self.launch_worker(
            Operation.PURPLE_CORRELATION,
            target=execute_purple,
            args=(self.events, report_filename, capture_filename, True),
        )

        self._purple_result = None
        self._purple_error = None


    def _apply_purple_event(self, event, value):

        if event == "purple_result":
            try:
                result = json.loads(value)

                if not isinstance(result, dict):
                    raise ValueError("Invalid purple result")

                if not isinstance(
                    result.get("correlation"), dict
                ):
                    raise ValueError("Invalid purple summary")

                self._purple_result = result
                self._purple_error = None

            except (TypeError, ValueError):
                self._purple_result = None
                self._purple_error = "Invalid purple result"

        elif event == "purple_error":
            self._purple_result = None
            self._purple_error = value

        elif event == "purple_finished":
            if (
                self._purple_result is None
                and self._purple_error is None
            ):
                self._purple_error = (
                    "Traffic worker completed without a result"
                )


    def refresh_purple(self):

        if self.current_page not in ("Purple Team", "Blue Team"):
            return

        page = getattr(self, "purple_page", None)
        if page is None:
            return

        if any(protected_flags(self)):
            page.set_busy(True)

            if (
                self._operation_state.state
                is not Operation.PURPLE_CORRELATION
            ):
                page.status.configure(
                    text="Another application operation is active"
                )

            return

        if self._purple_error is not None:
            page.show_error(self._purple_error)

        elif self._purple_result is not None:
            page.show_result(self._purple_result)

        else:
            page.set_busy(False)
            page.status.configure(
                text="Ready - offline correlation only",
                text_color=("gray10", "gray90"),
            )


    def launch_live_capture(self, port, protocol, duration, *, authorized=False, packet_limit=500, endpoints=None):
        if authorized is not True:
            raise PermissionError('Capture approval required')
        if any(protected_flags(self)):
            raise RuntimeError('Application is busy')
        validate_request(port, protocol, duration, **{'packet_limit': packet_limit} if packet_limit != 500 else {})
        self.launch_worker(Operation.LIVE_CAPTURE, target=execute_live_capture, args=(self.events, port, protocol, duration, True) + ((packet_limit, endpoints) if endpoints is not None else (packet_limit,) if packet_limit != 500 else ()))
        self._live_result = None
        self._live_error = None


    def _apply_live_event(self, event, value):

        if event == "live_result":
            try:
                result = json.loads(value)

                if not isinstance(result, dict):
                    raise ValueError("Invalid capture result")

                self._live_result = result
                self._live_error = None

            except (TypeError, ValueError):
                self._live_result = None
                self._live_error = "Invalid capture result"

        elif event == "live_error":
            self._live_result = None
            self._live_error = value

        elif event == "live_finished":
            if (
                self._live_result is None
                and self._live_error is None
            ):
                self._live_error = "Capture completed without result"


    def refresh_live_capture(self):

        if self.current_page != "Blue Team":
            return

        page = self.live_capture_page

        if any(protected_flags(self)):
            page.set_busy(True)

            if self._operation_state.state is not Operation.LIVE_CAPTURE:
                page.status.configure(
                    text="Another application operation is active"
                )

            return

        if self._live_error is not None:
            page.show_error(self._live_error)

        elif self._live_result is not None:
            page.show_result(self._live_result)

        else:
            page.set_busy(False)
            page.status.configure(
                text="Ready - full packet evidence",
                text_color=("gray10", "gray90"),
            )


    def use_live_capture(self, result):

        if any(protected_flags(self)):
            raise RuntimeError("Application is busy")

        path = validate_capture_file(result)

        self.traffic_page.capture_path = str(path)
        self.traffic_page.filename.configure(text=path.name)
        self.traffic_page.permission.deselect()

        self.traffic_tabs.set("Offline Analysis")

        remember_capture(self, str(path))


    def inspect_live_capture(self, result):

        if any(protected_flags(self)):
            raise RuntimeError("Application is busy")

        approved = messagebox.askyesno(
            "Inspect Raw Evidence",
            "Open the full packet capture locally in Wireshark? "
            "Packet contents may contain sensitive information.",
            parent=self,
        )

        if not approved:
            return

        audited = open_raw_capture(
            result, authorized=True
        )

        if not audited:
            messagebox.showwarning(
                "Audit Warning",
                "Viewer started, but completion auditing failed.",
                parent=self,
            )


    def open_team_settings(self, team):
        if team not in ("Red Team", "Blue Team", "Purple Team"):
            raise ValueError("Invalid team")

        self.show_page("Settings")

        if self.current_page != "Settings":
            return False

        self.settings_page.select_settings_tab(team)
        return True

    def mount_team_settings_shortcut(self, team):
        ctk.CTkButton(
            self.content,
            text=f"{team} Settings",
            width=155,
            height=30,
            command=lambda: self.open_team_settings(team)
        ).pack(anchor="e", padx=15, pady=(0, 8))

    def show_settings(self):

        self.settings_page = SettingsPage(
            self.content,
            state_provider=lambda: protected_flags(self)
        )

        self.settings_page.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

    def create_card(self, title, value):

        card = ctk.CTkFrame(self.content)
        card.pack(fill="x", padx=25, pady=8)

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 13),
            text_color="gray"
        ).pack(anchor="w", padx=20, pady=(10, 0))

        ctk.CTkLabel(
            card,
            text=value,
            font=("Arial", 22, "bold")
        ).pack(anchor="w", padx=20, pady=(0, 10))

    def show_scanner(self):

        self.mount_team_settings_shortcut("Red Team")

        mount_guidance(self.content, "red")

        self.assessment_target_label = ctk.CTkLabel(self.content, text=f'Assessment target: {configured_target_label()}', font=('Arial', 16))
        self.assessment_target_label.pack(anchor="w", padx=25)

        self.environment_profile_panel = EnvironmentProfilePanel(
            self.content,
            state_provider=lambda: protected_flags(self),
            on_complete=lambda: self.assessment_target_label.configure(
                text=f"Assessment target: {configured_target_label()}"
            )
        )

        self.environment_profile_panel.pack(
            fill="x", padx=25, pady=8
        )

        self.scanner_authorization = QuickAuthorizationPanel(
            self.content,
            state_provider=lambda: protected_flags(self),
            on_complete=self.refresh_environment_profile,
            select_target=True
        )

        self.scanner_authorization.pack(
            fill="x", padx=25, pady=10
        )

        self.status_label = ctk.CTkLabel(
            self.content,
            text=self.scan_status,
            text_color="#60a5fa"
        )
        self.status_label.pack(anchor="w", padx=25)

        self.assessment_mode = "general"

        self.assessment_mode_menu = ctk.CTkOptionMenu(
            self.content,
            values=[
                "General service assessment",
                "Profile-targeted assessment"
            ],
            command=self.set_assessment_mode
        )

        self.assessment_mode_menu.set(
            "General service assessment"
        )

        self.assessment_mode_menu.pack(
            anchor="w", padx=25, pady=5
        )

        self.scan_button = ctk.CTkButton(
            self.content,
            text="Start Security Scan",
            height=40,
            command=self.approve_scan,
            state="disabled" if self.scanning else "normal"
        )
        self.scan_button.pack(
            anchor="w", padx=25, pady=15
        )

        self.output_box = ctk.CTkTextbox(
            self.content,
            font=("Courier", 13),
            wrap="word"
        )
        self.output_box.pack(
            fill="both", expand=True,
            padx=25, pady=(0, 25)
        )

        self.refresh_output()

    def refresh_environment_profile(self):
        self.assessment_target_label.configure(
            text=f"Assessment target: {configured_target_label()}"
        )
        self.environment_profile_panel.refresh()

    def set_assessment_mode(self, selection):
        self.assessment_mode = (
            "profile_targeted"
            if selection == "Profile-targeted assessment"
            else "general"
        )

    def refresh_output(self):

        if self.current_page != "Scanner":
            return

        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        self.output_box.insert("end", self.scan_output)
        self.output_box.see("end")
        self.output_box.configure(state="disabled")

        self.status_label.configure(text=self.scan_status)

        self.scan_button.configure(
            state="disabled" if self.scanning else "normal"
        )

    @guarded_operation(Operation.AUTHORIZING)
    def approve_scan(self):

        if self.scanning:

            log_event(
                "scan_request_blocked",
                "authorization",
                level="WARNING",
                details={
                    "configured_target": configured_target_label(),
                    "reason": "Scanner busy"
                }
            )

            return

        if self.chat_busy:

            log_event(
                "scan_request_blocked",
                "authorization",
                level="WARNING",
                details={
                    "configured_target": configured_target_label(),
                    "reason": "AI busy"
                }
            )

            messagebox.showinfo(
                "AI Busy",
                "Please wait for Qwen to finish responding."
            )

            return

        try:

            mode = getattr(self, "assessment_mode", "general")

            context = (
                create_assessment_context(mode="profile_targeted")
                if mode == "profile_targeted"
                else create_assessment_context()
            )

        except (OSError, ValueError, PermissionError) as error:

            log_event(
                "scan_request_blocked",
                "authorization",
                level="WARNING",
                details={
                    "reason": "Invalid assessment configuration",
                    "error_type": type(error).__name__
                }
            )

            self.scan_status = "Assessment configuration rejected"
            self.refresh_output()

            messagebox.showerror(
                "Assessment Configuration",
                str(error)
            )

            return

        if not critical_audit(
            log_assessment_event,
            context,
            "scan_authorization_requested",
            "authorization",
            details={"target": context.target}
        ):
            self.scan_status = "Scan blocked: audit failure"
            self.refresh_output()
            messagebox.showerror(
                "Audit Failure",
                "Required audit event failed. Scan blocked."
            )
            return

        scope_description = ""

        if mode == "profile_targeted":
            ports = ", ".join(
                str(port) for port in context.targeted_ports
            )

            scope_description = (
                f"Profile: {context.profile_name}\n"
                f"Targeted TCP ports: {ports}\n\n"
            )

        approved = messagebox.askyesno(
            "Scan Authorization",
            "Proposed action: Nmap service discovery\n\n"
            f"Authorized target: {context.target}\n\n"
            + scope_description
            + "Do you approve this scan?"
        )

        if not approved:

            log_assessment_event(
                context,
                "scan_authorization_denied",
                "authorization",
                details={"target": context.target}
            )

            self.scan_status = "Scan cancelled"
            self.refresh_output()
            return

        if not critical_audit(
            log_assessment_event,
            context,
            "scan_authorization_granted",
            "authorization",
            details={"target": context.target}
        ):
            self.scan_status = "Scan blocked: audit failure"
            self.refresh_output()
            messagebox.showerror(
                "Audit Failure",
                "Required audit event failed. Scan blocked."
            )
            return

        self.scanning = True

        try:
            self.scan_output = ""
            self.scan_status = f"Scanning {context.target}..."
            self.refresh_output()

            self.launch_worker(
                Operation.SCANNING,
                target=self.run_security_scan,
                args=(context,),
                daemon=True
            )

        except Exception as error:

            self.scanning = False
            self.scan_status = "Scanner startup failed"
            self.scan_output += (
                f"Worker startup failed: {type(error).__name__}\n"
            )

            critical_audit(
                log_assessment_event,
                context,
                "assessment_failed",
                "assessment",
                level="ERROR",
                details={
                    "stage": "Worker startup",
                    "error_type": type(error).__name__
                }
            )

            self.refresh_output()


    def run_security_scan(self, context):

        stage = "Network scanner"
        analysis_failed = False

        from time import perf_counter

        assessment_started = perf_counter()
        stage_started = assessment_started

        try:

            if not critical_audit(
                log_assessment_event,
                context,
                "assessment_started",
                "assessment",
                details={"target": context.target}
            ):
                self.events.put(("status", "Scan blocked: audit failure"))
                self.events.put(("output", "Required audit event failed. Scan blocked.\n"))
                return

            self.events.put((
                "output",
                f"Assessment ID: {context.assessment_id}\n"
                f"Target: {context.target}\n"
                f"Requested model: {context.model}\n"
                f"Scanner timeout: {context.scanner_timeout}s\n\n"
                "Starting authorized scan...\n\n"
            ))

            stage_started = perf_counter()

            if not critical_audit(
                log_assessment_event,
                context,
                "scan_started",
                "scanner",
                details={"target": context.target}
            ):
                self.events.put(("status", "Scan blocked: audit failure"))
                self.events.put(("output", "Required audit event failed. Scan blocked.\n"))
                return

            findings = scan_localhost(context)

            log_assessment_event(
                context,
                "scan_completed",
                "scanner",
                details={
                    "target": context.target,
                    "open_port_count": len(findings),
                    "duration_seconds": round(
                        perf_counter() - stage_started, 3
                    )
                }
            )

            self.events.put((
                "output",
                "SCAN EVIDENCE\n\n"
                + json.dumps(findings, indent=2)
                + "\n\n"
            ))

            stage = "AI analysis"
            stage_started = perf_counter()

            log_assessment_event(
                context,
                "analysis_started",
                "ai",
                details={"model": context.model}
            )

            self.events.put((
                "status", f"Waiting for {context.model} analysis..."
            ))

            try:

                analysis = analyze_scan(findings, context)

                if not isinstance(analysis, str):
                    raise ValueError("Invalid AI response")

                if not analysis.strip():
                    raise ValueError("Empty AI response")

                log_assessment_event(
                    context,
                    "analysis_completed",
                    "ai",
                    details={
                        "model": context.model,
                        "verified": False,
                        "duration_seconds": round(
                            perf_counter() - stage_started, 3
                        )
                    }
                )

            except Exception as error:

                analysis_failed = True

                log_assessment_event(
                    context,
                    "analysis_failed",
                    "ai",
                    level="ERROR",
                    details={
                        "model": context.model,
                        "error_type": type(error).__name__,
                        "duration_seconds": round(
                            perf_counter() - stage_started, 3
                        )
                    }
                )

                if isinstance(error, requests.exceptions.Timeout):
                    reason = "Ollama request timed out"

                elif isinstance(
                    error, requests.exceptions.ConnectionError
                ):
                    reason = "Cannot connect to Ollama"

                elif isinstance(
                    error, requests.exceptions.HTTPError
                ):
                    reason = "Ollama returned an HTTP error"

                else:
                    reason = str(error)

                analysis = (
                    "AI ANALYSIS UNAVAILABLE\n\n"
                    f"Reason: {reason}\n"
                    "Scan evidence retained.\n"
                    "Assessment is incomplete.\n"
                    "No vulnerabilities have been confirmed."
                )

            self.events.put((
                "output",
                "AI SECURITY ASSESSMENT (UNVERIFIED)\n\n"
                + analysis + "\n\n"
            ))

            stage = "Report generation"
            stage_started = perf_counter()

            log_assessment_event(
                context,
                "report_generation_started",
                "reports"
            )

            self.events.put((
                "status", "Saving reports..."
            ))

            json_file, markdown_file = save_report(
                findings, analysis, context
            )

            log_assessment_event(
                context,
                "reports_saved",
                "reports",
                details={
                    "json_file": Path(json_file).name,
                    "markdown_file": Path(markdown_file).name,
                    "analysis_failed": analysis_failed,
                    "duration_seconds": round(
                        perf_counter() - stage_started, 3
                    )
                }
            )

            self.events.put((
                "output",
                "REPORTS SAVED\n\n"
                f"JSON: {json_file}\n\n"
                f"Markdown: {markdown_file}\n"
            ))

            status = (
                "Complete with limitations"
                if analysis_failed
                else "Assessment complete"
            )

            self.events.put(("status", status))

            log_assessment_event(
                context,
                "assessment_completed",
                "assessment",
                level="WARNING" if analysis_failed else "INFO",
                details={
                    "target": context.target,
                    "status": status,
                    "duration_seconds": round(
                        perf_counter() - assessment_started, 3
                    )
                }
            )

        except Exception as error:

            critical_audit(
                log_assessment_event,
                context,
                "assessment_failed",
                "assessment",
                level="ERROR",
                details={
                    "stage": stage,
                    "error_type": type(error).__name__,
                    "stage_duration_seconds": round(
                        perf_counter() - stage_started, 3
                    ),
                    "total_duration_seconds": round(
                        perf_counter() - assessment_started, 3
                    )
                }
            )

            self.events.put((
                "output",
                f"\nERROR [{stage}]: {error}\n"
            ))

            self.events.put((
                "status", f"Failed: {stage}"
            ))

        finally:
            self.events.put(("finished", None))


    def _apply_worker_event(self, event, value):

        if event in (
            "explorer_result",
            "explorer_error",
            "explorer_finished",
        ):
            self._apply_explorer_event(event, value)
            return

        if event in (
            "traffic_result",
            "traffic_error",
            "traffic_finished",
        ):
            self._apply_traffic_event(event, value)
            return

        if event in (
            "purple_result",
            "purple_error",
            "purple_finished",
        ):
            self._apply_purple_event(event, value)
            return

        if event in (
            "live_result",
            "live_error",
            "live_finished",
        ):
            self._apply_live_event(event, value)
            return

        if event == "output":
            self.scan_output += value

        elif event == "status":
            self.scan_status = value

        elif event == "finished":
            self.scanning = False
        elif event == "agent_action":

            self.chat_busy = False

            try:
                self.execute_agent_action(value)
            except Exception as error:
                self.record_agent_response(
                    f"Action failed: {error}"
                )

        elif event == "chat_response":

            self.chat_messages.append({
                "role": "assistant",
                "content": value
            })

            self.chat_output += f"Qwen:\n{value}\n\n"
            self.save_memory()

        elif event == "chat_error":

            self.chat_output += f"ERROR: {value}\n\n"

            if self.chat_messages and self.chat_messages[-1]["role"] == "user":
                self.chat_messages.pop()

        elif event == "chat_finished":

            self.chat_busy = False


    def process_events(self):

        try:

            changed = self._worker_runtime.drain(
                self._apply_worker_event
            )

            if changed:

                if self.current_page == "Scanner":
                    self.refresh_output()

                elif self.current_page == "Dashboard":
                    self.show_page("Dashboard")

                elif self.current_page == "AI Chat":
                    self.refresh_chat()

                elif self.current_page == "Blue Team":
                    self.refresh_traffic()
                    self.refresh_live_capture()

                    if hasattr(self, "explorer_page"):
                        self.refresh_explorer()

                elif self.current_page == "Purple Team":
                    self.refresh_purple()

        except Exception as error:
            print(
                "GUI event processing failed: "
                + type(error).__name__,
                flush=True
            )

        finally:
            self.after(100, self.process_events)


    def record_agent_response(self, response):

        self.chat_messages.append({
            "role": "assistant",
            "content": response
        })

        self.chat_output += f"Agent:\n{response}\n\n"
        self.save_memory()

    def execute_agent_action(self, tool):

        if tool == "scan_localhost":

            self.record_agent_response(
                f"Proposed assessment of {configured_target_label()}. "
                "Manual authorization is required."
            )

            self.show_page("Scanner")
            self.approve_scan()

        elif tool == "list_reports":

            self.record_agent_response(
                "Opening saved assessment reports."
            )

            self.show_page("Reports")

        elif tool == "help":

            self.record_agent_response(
                "Available capabilities:\n"
                "- Manually approved single-target assessment\n"
                "- View saved assessment reports\n"
                "- Cybersecurity education\n"
                "- Request application closure\n\n"
                "All scans require manual approval."
            )

        elif tool == "exit":

            self.record_agent_response(
                "Use the Exit button to close the application."
            )

        else:

            self.record_agent_response(
                "Unsupported or unauthorized request. "
                "No action was executed."
            )

    def change_mode(self, mode):

        if any(protected_flags(self)):
            self.mode_selector.set(self.agent_mode)
            return

        if self.chat_busy or self.scanning:
            self.mode_selector.set(self.agent_mode)
            return

        if mode in ("Chat", "Agent", "Tutor"):
            self.agent_mode = mode

    def show_chat(self):

        self.mode_selector = ctk.CTkSegmentedButton(
            self.content,
            values=["Chat", "Agent", "Tutor"],
            command=self.change_mode
        )

        self.mode_selector.pack(
            anchor="w",
            padx=25,
            pady=(0, 10)
        )

        self.mode_selector.set(self.agent_mode)


        self.chat_box = ctk.CTkTextbox(
            self.content,
            font=("Arial", 15),
            wrap="word"
        )

        self.chat_box.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 15)
        )

        self.chat_status_label = ctk.CTkLabel(
            self.content,
            text="Processing..." if self.chat_busy else "Ready",
            text_color="#60a5fa"
        )

        self.chat_status_label.pack(
            anchor="w",
            padx=25
        )

        input_frame = ctk.CTkFrame(self.content)

        input_frame.pack(
            fill="x",
            padx=25,
            pady=15
        )

        self.chat_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Ask your AI assistant...",
            height=45,
            font=("Arial", 14)
        )

        self.chat_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=10,
            pady=10
        )

        self.chat_entry.bind(
            "<Return>",
            lambda event: self.send_message()
        )

        self.send_button = ctk.CTkButton(
            input_frame,
            text="Send",
            width=80,
            height=45,
            command=self.send_message
        )

        self.send_button.pack(
            side="left",
            padx=5
        )

        self.clear_button = ctk.CTkButton(
            input_frame,
            text="Clear",
            width=80,
            height=45,
            fg_color="#555555",
            command=self.clear_chat
        )

        self.clear_button.pack(
            side="left",
            padx=(5, 10)
        )

        self.refresh_chat()
    def refresh_chat(self):

        if self.current_page != "AI Chat":
            return

        self.chat_box.configure(state="normal")
        self.chat_box.delete("1.0", "end")
        self.chat_box.insert("end", self.chat_output)
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")

        self.chat_status_label.configure(
            text="Processing..." if self.chat_busy else "Ready"
        )

        self.send_button.configure(
            state="disabled" if self.chat_busy else "normal"
        )

        self.clear_button.configure(
            state="disabled" if self.chat_busy else "normal"
        )

    @block_during_operation
    def send_message(self):

        if self.chat_busy:
            return

        if self.scanning:
            messagebox.showinfo(
                "Scanner Busy",
                "Please wait for the assessment to finish."
            )
            return

        message = self.chat_entry.get().strip()

        if not message:
            return

        self.chat_entry.delete(0, "end")

        self.chat_output += f"You:\n{message}\n\n"

        self.chat_messages.append({
            "role": "user",
            "content": message
        })

        self.chat_busy = True

        try:
            self.refresh_chat()

            print(f"[DEBUG] Active mode: {self.agent_mode}", flush=True)
            if self.agent_mode == "Agent":
                self.launch_worker(
                    Operation.SELECTING,
                    target=self.run_agent_selection,
                    args=(message,),
                    daemon=True
                )
            else:
                self.launch_worker(
                    Operation.CHATTING,
                    target=self.run_chat,
                    daemon=True
                )

        except Exception as error:

            self.chat_busy = False

            if (
                self.chat_messages
                and self.chat_messages[-1]["role"] == "user"
            ):
                self.chat_messages.pop()

            self.chat_output += (
                f"Worker startup failed: {type(error).__name__}\n\n"
            )

            self.refresh_chat()


    def run_agent_selection(self, message):

        from time import perf_counter

        started = perf_counter()

        try:

            log_event(
                "tool_selection_started",
                "agent"
            )

            print("[DEBUG] Starting tool selection", flush=True)

            tool = select_tool(message)

            duration = round(perf_counter() - started, 3)

            print(f"[DEBUG] Selected tool: {tool}", flush=True)

            log_event(
                "tool_selected",
                "agent",
                details={
                    "tool": tool,
                    "duration_seconds": duration
                }
            )

            if tool == "unsupported":

                log_event(
                    "request_rejected",
                    "agent",
                    level="WARNING",
                    details={
                        "reason": "Unsupported or unauthorized"
                    }
                )

            if tool == "chat":
                self.run_chat()
                return

            self.events.put(("agent_action", tool))

        except Exception as error:

            critical_audit(
                log_event,
                "tool_selection_failed",
                "agent",
                level="ERROR",
                details={
                    "error_type": type(error).__name__,
                    "duration_seconds": round(
                        perf_counter() - started, 3
                    )
                }
            )

            self.events.put(("chat_error", str(error)))
            self.events.put(("chat_finished", None))


    def run_chat(self):

        print("[DEBUG] Starting normal chat request", flush=True)

        try:

            from agent.cybersecurity_tutor import build_tutor_messages
            messages = self.chat_messages[:1] + self.chat_messages[1:][-MAX_HISTORY:]

            if getattr(self, "agent_mode", "Chat") == "Tutor":
                messages = build_tutor_messages(messages)

            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": MODEL,
                    "messages": (
                        messages
                    ),
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": (
                            1536 if getattr(self, "agent_mode", "Chat") == "Tutor"
                            else 512
                        )
                    }
                },
                timeout=(10, 300)
            )

            response.raise_for_status()

            data = response.json()

            if not isinstance(data, dict):
                raise ValueError("Invalid response structure")

            message = data.get("message")

            if not isinstance(message, dict):
                raise ValueError("Missing AI message")

            answer = message.get("content")

            if not isinstance(answer, str):
                raise ValueError("Invalid AI response content")

            if not answer.strip():
                raise ValueError("Empty AI response")

            if data.get("done_reason") == "length":

                answer += (
                    "\n\n[Response reached the generation limit. "
                    "Ask a follow-up question for more detail.]"
                )

            self.events.put(("chat_response", answer))

        except requests.exceptions.Timeout:

            self.events.put((
                "chat_error",
                "Ollama request timed out. Please try again."
            ))

        except requests.exceptions.ConnectionError:

            self.events.put((
                "chat_error",
                "Cannot connect to Ollama. "
                "Check that the dedicated server is running."
            ))

        except requests.exceptions.HTTPError as error:

            self.events.put((
                "chat_error",
                f"Ollama HTTP error: {error}"
            ))

        except ValueError as error:

            self.events.put((
                "chat_error",
                f"Invalid AI response: {error}"
            ))

        except Exception as error:

            self.events.put((
                "chat_error",
                f"Unexpected chat error: {error}"
            ))

        finally:

            self.events.put(("chat_finished", None))


    @guarded_operation(Operation.CLEARING)
    def clear_chat(self):

        if self.chat_busy or self.scanning:
            return

        approved = messagebox.askyesno(
            "Clear Conversation",
            "Delete the current conversation "
            "and its saved memory?"
        )

        if not approved:
            return

        if not self.delete_memory():
            return

        self.chat_output = ""

        self.chat_messages = [
            {
                "role": "system",
                "content": CHAT_SYSTEM_PROMPT
            }
        ]

        self.refresh_chat()
    def load_memory(self):

        if not MEMORY_FILE.exists():
            return

        try:
            data = json.loads(
                MEMORY_FILE.read_text(encoding="utf-8")
            )

            messages = data.get("messages", [])

            if not isinstance(messages, list):
                raise ValueError("Invalid memory format")

            for message in messages:

                if not isinstance(message, dict):
                    raise ValueError("Invalid message")

                if message.get("role") not in (
                    "user", "assistant"
                ):
                    raise ValueError("Invalid message role")

                if not isinstance(message.get("content"), str):
                    raise ValueError("Invalid message content")

            self.chat_messages = [
                {
                    "role": "system",
                    "content": CHAT_SYSTEM_PROMPT
                }
            ] + messages

            self.chat_output = ""

            for message in messages:

                speaker = (
                    "You" if message["role"] == "user"
                    else "Qwen"
                )

                self.chat_output += (
                    f"{speaker}:\n"
                    f"{message['content']}\n\n"
                )

        except Exception as error:
            print(f"Memory loading error: {error}")
    def save_memory(self):

        try:

            MEMORY_FILE.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            data = {
                "last_updated": datetime.now(
                    timezone.utc
                ).isoformat(),
                "model": MODEL,
                "messages": self.chat_messages[1:]
            }

            temporary_file = MEMORY_FILE.with_suffix(".tmp")

            temporary_file.write_text(
                json.dumps(data, indent=4),
                encoding="utf-8"
            )

            temporary_file.replace(MEMORY_FILE)

        except Exception as error:
            print(f"Memory saving error: {error}")

    def delete_memory(self):

        try:
            MEMORY_FILE.unlink(missing_ok=True)
            return True

        except Exception as error:
            messagebox.showerror(
                "Memory Error",
                str(error)
            )
            return False


    def show_history(self):

        records = []
        invalid = 0
        load_error = None

        statistics_header = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        statistics_header.pack(
            fill="x",
            padx=25,
            pady=(0, 5)
        )

        ctk.CTkLabel(
            statistics_header,
            text="Activity overview - All recorded events",
            font=("Arial", 13)
        ).pack(side="left")

        def toggle_statistics():

            if statistics_frame.winfo_manager():

                statistics_frame.pack_forget()

                statistics_button.configure(
                    text="Show statistics"
                )

            else:

                statistics_frame.pack(
                    after=statistics_header,
                    fill="x",
                    padx=25,
                    pady=(0, 5)
                )

                statistics_button.configure(
                    text="Hide statistics"
                )

        statistics_button = ctk.CTkButton(
            statistics_header,
            text="Show statistics",
            command=toggle_statistics,
            width=130
        )
        statistics_button.pack(side="right")

        statistics_frame = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )


        statistics_labels = {}

        metrics = [
            ("total_events", "Total events", "#60a5fa"),
            ("assessments_started", "Assessments", "#60a5fa"),
            ("average_assessment_duration", "Avg. duration", "#60a5fa"),
            ("assessments_normal", "Normal completions", "#4ade80"),
            ("assessments_limited", "Limited completions", "#fbbf24"),
            ("ai_success_rate", "AI success rate", "#60a5fa"),
            ("warning_count", "Warnings", "#fbbf24"),
            ("error_count", "Errors", "#f87171"),
            ("assessments_failed", "Failed assessments", "#f87171")
        ]

        for column in range(3):
            statistics_frame.grid_columnconfigure(
                column,
                weight=1,
                uniform="statistics"
            )

        for index, (key, title, color) in enumerate(metrics):

            card = ctk.CTkFrame(statistics_frame)
            card.grid(
                row=index // 3,
                column=index % 3,
                sticky="nsew",
                padx=3,
                pady=3
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 12)
            ).pack(pady=(4, 0))

            value_label = ctk.CTkLabel(
                card,
                text="N/A",
                font=("Arial", 20, "bold"),
                text_color=color
            )
            value_label.pack(pady=(0, 4))

            statistics_labels[key] = value_label

        filter_frame = ctk.CTkFrame(self.content)
        filter_frame.pack(
            fill="x",
            padx=25,
            pady=(0, 10)
        )

        search_frame = ctk.CTkFrame(self.content)
        search_frame.pack(
            fill="x",
            padx=25,
            pady=(0, 10)
        )

        summary = ctk.CTkLabel(
            self.content,
            text="Loading activity history...",
            font=("Arial", 14)
        )
        summary.pack(anchor="w", padx=25, pady=(0, 10))

        history_box = ctk.CTkTextbox(
            self.content,
            font=("Courier", 12),
            wrap="word",
            height=100,
            activate_scrollbars=True
        )
        history_box.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 25)
        )

        def render_history(*args):

            history_box.configure(state="normal")

            try:
                history_box.delete("1.0", "end")

                if load_error is not None:
                    summary.configure(
                        text="Unable to load activity history."
                    )
                    history_box.insert(
                        "end",
                        f"History read error: {load_error}"
                    )
                    return

                selected_level = severity_filter.get()
                selected_component = component_filter.get()
                query = search_entry.get().strip().casefold()

                filtered = []

                for record in records:

                    if (
                        selected_level != "All"
                        and record["level"] != selected_level
                    ):
                        continue

                    if (
                        selected_component != "All"
                        and record["component"] != selected_component
                    ):
                        continue

                    searchable = json.dumps(
                        record,
                        ensure_ascii=False
                    ).casefold()

                    if query and query not in searchable:
                        continue

                    filtered.append(record)

                summary.configure(
                    text=(
                        f"Showing: {len(filtered)} of {len(records)}"
                        f"  |  Invalid records: {invalid}"
                        "  |  Read-only"
                    )
                )

                if not filtered:
                    history_box.insert(
                        "end",
                        "No matching activity records."
                    )

                entries = []

                for record in filtered:

                    details = json.dumps(
                        record["details"],
                        indent=2,
                        ensure_ascii=False
                    )

                    entry = (
                        f'{record["timestamp"]}\n'
                        f'Level: {record["level"]}\n'
                        f'Component: {record["component"]}\n'
                        f'Event: {record["event"]}\n'
                        f'Details: {details}\n'
                        + "-" * 60
                        + "\n\n"
                    )

                    entries.append(entry)

                history_box.insert(
                    "end",
                    "".join(entries)
                )

                history_box.see("1.0")

            finally:
                history_box.configure(state="disabled")

        def update_statistics():

            if load_error is not None:

                for label in statistics_labels.values():
                    label.configure(text="N/A")

                return

            stats = calculate_statistics(records)

            for key, label in statistics_labels.items():

                value = stats.get(key)

                if value is None:
                    display = "N/A"

                elif key == "average_assessment_duration":
                    display = f"{value:.2f}s"

                elif key == "ai_success_rate":
                    display = f"{value:.2f}%"

                else:
                    display = str(value)

                label.configure(text=display)

        def refresh_history():

            nonlocal records, invalid, load_error

            try:
                records, invalid = read_activity()
                load_error = None
                update_statistics()

            except (OSError, UnicodeError) as error:
                load_error = str(error)
                update_statistics()
                render_history()
                return

            components = ["All"] + sorted({
                record["component"]
                for record in records
                if record["component"] != "All"
            })

            selected_component = component_filter.get()

            component_filter.configure(
                values=components
            )

            if selected_component not in components:
                component_filter.set("All")
            else:
                component_filter.set(selected_component)

            render_history()

        def reset_filters():

            severity_filter.set("All")
            component_filter.set("All")
            search_entry.delete(0, "end")

            render_history()

        ctk.CTkLabel(
            filter_frame,
            text="Severity:"
        ).pack(side="left", padx=(10, 5), pady=10)

        severity_filter = ctk.CTkOptionMenu(
            filter_frame,
            values=["All", "INFO", "WARNING", "ERROR"],
            command=render_history,
            width=120
        )
        severity_filter.pack(side="left", padx=5)
        severity_filter.set("All")

        ctk.CTkLabel(
            filter_frame,
            text="Component:"
        ).pack(side="left", padx=(15, 5))

        component_filter = ctk.CTkOptionMenu(
            filter_frame,
            values=["All"],
            command=render_history,
            width=140
        )
        component_filter.pack(side="left", padx=5)
        component_filter.set("All")

        ctk.CTkButton(
            filter_frame,
            text="Reset",
            command=reset_filters,
            width=80
        ).pack(side="right", padx=10, pady=10)

        search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Search activity records..."
        )
        search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=10,
            pady=10
        )

        search_entry.bind(
            "<KeyRelease>",
            render_history
        )

        ctk.CTkButton(
            search_frame,
            text="Refresh",
            command=refresh_history,
            width=100
        ).pack(side="right", padx=10, pady=10)

        refresh_history()


    def show_reports(self):

        mount_guidance(self.content, "review")

        report_dir = (
            Path(__file__).resolve().parents[1]
            / "reports"
        )

        self.report_files = {
            file.name: file
            for file in sorted(
                (list(report_dir.glob("assessment_*.md")) + list(report_dir.glob("traffic_*.json")) + list(report_dir.glob("purple_*.json")) + list(report_dir.glob("packet_explorer_*.json"))),
                reverse=True
            )
        }

        toolbar = ctk.CTkFrame(self.content)
        toolbar.pack(fill="x", padx=25, pady=10)

        names = list(self.report_files)

        self.report_selector = ctk.CTkOptionMenu(
            toolbar,
            values=names or ["No reports available"],
            command=self.display_report
        )

        self.report_selector.pack(
            side="left",
            fill="x",
            expand=True,
            padx=10,
            pady=10
        )

        ctk.CTkButton(
            toolbar,
            text="Refresh",
            width=80,
            command=lambda: self.show_page("Reports")
        ).pack(side="left", padx=10)

        self.report_format = ctk.CTkSegmentedButton(
            self.content,
            values=["Markdown", "JSON"],
            command=lambda value: self.display_report(
                self.report_selector.get()
            )
        )

        self.report_format.pack(pady=10)
        self.report_format.set("Markdown")

        self.report_box = ctk.CTkTextbox(
            self.content,
            font=("Courier", 13),
            wrap="word"
        )

        self.report_box.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(10, 25)
        )

        if names:
            self.report_selector.set(names[0])
            self.display_report(names[0])
        else:
            self.report_box.insert(
                "end", "No saved assessments found."
            )
            self.report_box.configure(state="disabled")

    def display_report(self, name):

        if name not in self.report_files:
            return

        file = self.report_files[name]

        if self.report_format.get() == "JSON":
            file = file.with_suffix(".json")

        try:
            content = file.read_text(encoding="utf-8")

            if (
                file.name.startswith("traffic_")
                and file.suffix == ".json"
                and self.report_format.get() != "JSON"
            ):
                content = render_traffic_markdown(content)

            elif (
                file.name.startswith("purple_")
                and file.suffix == ".json"
                and self.report_format.get() != "JSON"
            ):
                content = render_purple_markdown(content)

            elif (
                file.name.startswith("packet_explorer_")
                and file.suffix == ".json"
                and self.report_format.get() != "JSON"
            ):
                content = render_packet_explorer_markdown(content)


        except Exception as error:
            content = f"Unable to read report: {error}"

        self.report_box.configure(state="normal")
        self.report_box.delete("1.0", "end")
        self.report_box.insert("end", content)
        self.report_box.configure(state="disabled")

    @block_during_operation
    def close_app(self):

        if self.scanning:
            messagebox.showinfo(
                "Assessment Running",
                "Please wait for the assessment to finish."
            )
            return
        if self.chat_busy:
            messagebox.showinfo(
                "AI Busy",
                "Please wait for the AI response to finish."
            )
            return
        self.destroy()


if __name__ == "__main__":
    apply_saved_appearance()
    app = PentesterGUI()
    log_event("application_started", "gui")
    try:
        app.mainloop()
    finally:
        log_event("application_stopped", "gui")
