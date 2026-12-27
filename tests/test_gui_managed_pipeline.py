import unittest

from threading import Event
from time import monotonic, sleep
from types import SimpleNamespace, MethodType
from unittest.mock import MagicMock, Mock, patch

from gui import app
from gui.worker_runtime import WorkerRuntime
from gui.operation_state import Operation

from config.assessment_context import create_assessment_context
from config.settings_manager import get_default_settings


class TestGUIManagedPipeline(unittest.TestCase):

    def setUp(self):

        with patch(
            "config.assessment_context.is_authorized",
            return_value=True
        ):
            self.context = create_assessment_context(
                get_default_settings()
            )

        self.runtime = WorkerRuntime()

        self.gui = SimpleNamespace(
            _worker_runtime=self.runtime,
            _operation_state=self.runtime.lifecycle.state,
            events=self.runtime.sink,
            launch_worker=self.runtime.launch,

            scanning=False,
            chat_busy=False,
            scan_output="",
            scan_status="Ready",
            chat_output="",
            chat_messages=[
                {"role": "system", "content": "Test"}
            ],

            agent_mode="Chat",
            current_page="Scanner",

            refresh_output=Mock(),
            refresh_chat=Mock(),
            show_page=Mock(),
            after=Mock(),
            destroy=Mock(),
            save_memory=Mock(),
            record_agent_response=Mock(),
            chat_entry=Mock()
        )

        self.gui.chat_entry.get.return_value = "Test message"

        for name in (
            "approve_scan",
            "run_security_scan",
            "send_message",
            "run_chat",
            "run_agent_selection",
            "process_events",
            "_apply_worker_event",
            "execute_agent_action",
            "execute_operator_scan",
            "close_app"
        ):

            setattr(
                self.gui,
                name,
                MethodType(
                    getattr(app.PentesterGUI, name),
                    self.gui
                )
            )

        self.findings = [{
            "target": "127.0.0.1",
            "port": 8000,
            "protocol": "tcp",
            "state": "open",
            "service": "http"
        }]

        replacements = {
            "create_assessment_context":
                Mock(return_value=self.context),

            "log_assessment_event":
                Mock(return_value=True),

            "log_event":
                Mock(return_value=True),

            "scan_localhost":
                Mock(return_value=self.findings),

            "analyze_scan":
                Mock(return_value="Simulated analysis"),

            "save_report":
                Mock(return_value=(
                    "test.json", "test.md"
                )),

            "select_tool":
                Mock(return_value="help"),

            "messagebox":
                Mock(),

            "requests":
                Mock()
        }

        for name, replacement in replacements.items():

            patcher = patch.object(
                app, name, replacement
            )

            setattr(self, name, patcher.start())
            self.addCleanup(patcher.stop)

        self.messagebox.askyesno.return_value = True

        response = MagicMock()
        response.__enter__.return_value = response
        response.iter_lines.return_value = [
            b'{"message":{"content":"Simulated AI response"},"done":true,"done_reason":"stop"}'
        ]
        self.requests.post.return_value = response

    def complete(self):

        deadline = monotonic() + 3

        while monotonic() < deadline:

            self.gui.process_events()

            if not self.runtime.lifecycle.busy:
                return

            sleep(0.01)

        self.fail("Worker completion timeout")

    def test_01_authorized_assessment(self):

        self.gui.approve_scan()
        self.complete()

        cancel_event = self.scan_localhost.call_args.kwargs["cancel_event"]
        self.assertIsInstance(cancel_event, Event)
        self.assertFalse(cancel_event.is_set())

        self.scan_localhost.assert_called_once_with(
            self.context, cancel_event=cancel_event
        )

        self.analyze_scan.assert_called_once()
        self.save_report.assert_called_once()

        self.assertFalse(self.gui.scanning)
        self.assertFalse(self.runtime.lifecycle.busy)

    def test_02_denied_assessment(self):

        self.messagebox.askyesno.return_value = False

        self.gui.approve_scan()

        self.scan_localhost.assert_not_called()
        self.analyze_scan.assert_not_called()
        self.save_report.assert_not_called()

        self.assertFalse(self.runtime.lifecycle.busy)

    def test_03_audit_failure_blocks_assessment(self):

        self.log_assessment_event.return_value = False

        self.gui.approve_scan()

        self.scan_localhost.assert_not_called()

        self.assertFalse(self.runtime.lifecycle.busy)
        self.assertFalse(self.gui.scanning)

    def test_04_active_worker_blocks_closure(self):

        entered = Event()
        release = Event()

        def simulated_scan(context, *, cancel_event):
            self.assertIs(
                cancel_event, self.gui._scan_cancellation.event
            )

            entered.set()
            release.wait(2)

            return self.findings

        self.scan_localhost.side_effect = simulated_scan

        try:

            self.gui.approve_scan()

            self.assertTrue(entered.wait(1))

            self.gui.close_app()
            self.gui.destroy.assert_not_called()

            self.assertEqual(
                self.runtime.lifecycle.state.state,
                Operation.SCANNING
            )

        finally:
            release.set()

        self.complete()

        self.gui.close_app()
        self.gui.destroy.assert_called_once()

    def test_stop_active_scan(self):
        from gui.app import PentesterGUI
        from tools.scan_cancellation import ScanCancelled

        entered = Event()
        release = Event()

        def simulated_scan(context, *, cancel_event):
            entered.set()

            if not cancel_event.wait(2):
                raise RuntimeError("Cancellation was not received")

            release.wait(2)
            raise ScanCancelled("Operator cancelled")

        self.scan_localhost.side_effect = simulated_scan

        try:
            self.gui.approve_scan(operator_started=True)
            self.assertTrue(entered.wait(1))
            self.messagebox.askyesno.assert_not_called()

            self.assertTrue(PentesterGUI.stop_scan(self.gui))
            self.assertFalse(PentesterGUI.stop_scan(self.gui))

            self.assertTrue(self.gui.scanning)
            self.assertTrue(self.runtime.lifecycle.busy)

        finally:
            release.set()
            self.complete()

        self.analyze_scan.assert_not_called()
        self.save_report.assert_not_called()
        self.assertFalse(self.gui.scanning)
        self.assertFalse(self.runtime.lifecycle.busy)
        self.assertIsNone(self.gui._scan_cancellation)
        self.assertEqual(
            self.gui.scan_status, "Assessment cancelled"
        )

        events = [
            call.args[1]
            for call in self.log_assessment_event.call_args_list
            if len(call.args) > 1
        ]

        self.assertIn("assessment_cancelled", events)
        self.assertNotIn("assessment_completed", events)

    def test_stop_idle_scan(self):
        from gui.app import PentesterGUI

        self.assertFalse(PentesterGUI.stop_scan(self.gui))
        self.scan_localhost.assert_not_called()

    def test_05_scanner_failure_recovery(self):

        self.scan_localhost.side_effect = RuntimeError(
            "Simulated scanner failure"
        )

        self.gui.approve_scan()
        self.complete()

        self.assertFalse(self.gui.scanning)
        self.assertFalse(self.runtime.lifecycle.busy)

        self.analyze_scan.assert_not_called()

        self.assertIn(
            "Failed",
            self.gui.scan_status
        )

    def test_06_startup_failure_recovery(self):

        with patch.object(
            self.runtime.lifecycle,
            "start",
            return_value=False
        ):
            self.gui.approve_scan()

        self.assertFalse(self.gui.scanning)
        self.assertFalse(self.runtime.lifecycle.busy)

        self.scan_localhost.assert_not_called()

    def test_07_managed_chat(self):

        self.gui.send_message()
        self.complete()

        self.requests.post.assert_called_once()

        self.assertFalse(self.gui.chat_busy)

        self.assertIn(
            "Simulated AI response",
            self.gui.chat_output
        )

        self.gui.save_memory.assert_called_once()

    def test_08_managed_agent_selection(self):

        self.gui.agent_mode = "Agent"

        self.gui.send_message()
        self.complete()

        self.select_tool.assert_called_once()

        self.gui.record_agent_response.assert_called()

        self.assertFalse(self.gui.chat_busy)
        self.assertFalse(self.runtime.lifecycle.busy)

        self.scan_localhost.assert_not_called()

    def test_09_agent_scan_requires_approval(self):

        self.gui.agent_mode = "Agent"

        self.select_tool.return_value = "scan_localhost"
        self.messagebox.askyesno.return_value = False

        self.gui.send_message()
        self.complete()

        self.messagebox.askyesno.assert_called_once()
        self.scan_localhost.assert_not_called()

        self.assertFalse(self.gui.scanning)
        self.assertFalse(self.gui.chat_busy)

    def test_10_event_polling_recovers(self):

        with patch.object(
            self.runtime,
            "drain",
            side_effect=RuntimeError(
                "Simulated dispatcher failure"
            )
        ):
            self.gui.process_events()

        self.gui.after.assert_called_once_with(
            100,
            self.gui.process_events
        )


    def test_operator_instruction_generates_report(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from tools import report_generator

        self.gui.agent_mode = "Agent"
        self.gui.chat_entry.get.return_value = (
            "Scan 127.0.0.1:4343 and generate a report"
        )

        self.scan_localhost.return_value = [
            dict(self.findings[0], port=4343)
        ]

        settings = get_default_settings()

        with TemporaryDirectory() as directory:
            with (
                patch(
                    "config.assessment_context.load_settings",
                    return_value=settings
                ),
                patch(
                    "config.assessment_context.is_authorized",
                    return_value=True
                ),
                patch.object(
                    report_generator, "REPORT_DIR", Path(directory)
                )
            ):
                self.save_report.side_effect = report_generator.save_report
                self.gui.send_message()
                self.complete()

                self.select_tool.assert_not_called()
                self.messagebox.askyesno.assert_not_called()
                self.scan_localhost.assert_called_once()
                self.analyze_scan.assert_called_once()
                self.save_report.assert_called_once()

                context = self.scan_localhost.call_args.args[0]

                self.assertEqual(context.target, "127.0.0.1")
                self.assertEqual(context.targeted_ports, (4343,))
                self.assertEqual(
                    context.assessment_mode, "operator_targeted"
                )

                reports = list(Path(directory).glob("*.json"))
                self.assertEqual(len(reports), 1)

                report = json.loads(reports[0].read_text())

                self.assertEqual(report["targeted_tcp_ports"], [4343])
                self.assertEqual(report["findings"][0]["port"], 4343)

                self.assertEqual(
                    len(list(Path(directory).glob("*.md"))), 1
                )

        self.assertFalse(self.gui.scanning)
        self.assertFalse(self.gui.chat_busy)
        self.assertFalse(self.runtime.lifecycle.busy)


    def test_invalid_instruction_never_launches_scan(self):
        self.gui.agent_mode = "Agent"
        self.gui.chat_entry.get.return_value = (
            "scan 127.0.0.1:70000"
        )

        self.gui.send_message()
        self.complete()

        self.select_tool.assert_not_called()
        self.scan_localhost.assert_not_called()
        self.save_report.assert_not_called()

        self.assertIn(
            "No assessment started", self.gui.chat_output
        )


    def test_operator_target_mismatch(self):
        self.gui.agent_mode = "Agent"
        self.gui.chat_entry.get.return_value = (
            "scan 192.0.2.10:4343"
        )

        with (
            patch(
                "config.assessment_context.load_settings",
                return_value=get_default_settings()
            ),
            patch(
                "config.assessment_context.is_authorized",
                return_value=True
            )
        ):
            self.gui.send_message()
            self.complete()

        self.select_tool.assert_not_called()
        self.scan_localhost.assert_not_called()
        self.save_report.assert_not_called()
        self.messagebox.showerror.assert_called_once()
        self.messagebox.askyesno.assert_not_called()


    def test_operator_scope_revoked(self):
        self.gui.agent_mode = "Agent"
        self.gui.chat_entry.get.return_value = (
            "scan 127.0.0.1:4343"
        )

        with (
            patch(
                "config.assessment_context.load_settings",
                return_value=get_default_settings()
            ),
            patch(
                "config.assessment_context.is_authorized",
                return_value=False
            )
        ):
            self.gui.send_message()
            self.complete()

        self.scan_localhost.assert_not_called()
        self.save_report.assert_not_called()
        self.messagebox.showerror.assert_called_once()


    def test_model_cannot_generate_operator_task(self):
        from agent.operator_tasks import ScanRequest

        self.gui.agent_mode = "Agent"
        self.select_tool.return_value = ScanRequest(
            "127.0.0.1", 4343
        )

        self.gui.send_message()
        self.complete()

        self.scan_localhost.assert_not_called()
        self.save_report.assert_not_called()


    def test_operator_failure_returns_summary(self):
        self.gui.agent_mode = "Agent"
        self.gui.chat_entry.get.return_value = "scan 127.0.0.1:4343"

        self.scan_localhost.side_effect = RuntimeError(
            "Synthetic scanner failure"
        )

        with (
            patch(
                "config.assessment_context.load_settings",
                return_value=get_default_settings()
            ),
            patch(
                "config.assessment_context.is_authorized",
                return_value=True
            )
        ):
            self.gui.send_message()
            self.complete()

        self.save_report.assert_not_called()
        self.gui.record_agent_response.assert_called_once()

        summary = self.gui.record_agent_response.call_args.args[0]

        self.assertIn("Assessment failed", summary)
        self.assertIn("No completed report pair confirmed", summary)


    def test_operator_cancellation_returns_summary(self):
        from tools.scan_cancellation import ScanCancelled

        self.gui.agent_mode = "Agent"
        self.gui.chat_entry.get.return_value = "scan 127.0.0.1:4343"

        entered = Event()

        def simulated_scan(context, *, cancel_event):
            entered.set()

            if not cancel_event.wait(3):
                raise RuntimeError("Cancellation timed out")

            raise ScanCancelled("Cancelled by operator")

        self.scan_localhost.side_effect = simulated_scan

        with (
            patch(
                "config.assessment_context.load_settings",
                return_value=get_default_settings()
            ),
            patch(
                "config.assessment_context.is_authorized",
                return_value=True
            )
        ):
            self.gui.send_message()

            deadline = monotonic() + 2

            while not entered.is_set() and monotonic() < deadline:
                self.gui.process_events()
                sleep(0.01)

            self.assertTrue(entered.is_set())
            self.assertTrue(app.PentesterGUI.stop_scan(self.gui))

            self.complete()

        self.analyze_scan.assert_not_called()
        self.save_report.assert_not_called()

        self.gui.record_agent_response.assert_called_once()

        summary = self.gui.record_agent_response.call_args.args[0]

        self.assertIn("Assessment cancelled", summary)
        self.assertIn("No completed report pair confirmed", summary)

        self.assertFalse(self.gui.scanning)
        self.assertFalse(self.runtime.lifecycle.busy)


if __name__ == "__main__":
    unittest.main()
