import unittest

from types import SimpleNamespace
from unittest.mock import Mock, patch

from agent.operator_commands import resolve_operator_command
from gui import app
from gui.operation_state import Operation, OperationState
from gui.worker_events import WorkerEvents


class TestOperatorCommands(unittest.TestCase):

    def setUp(self):
        self.window = SimpleNamespace(
            events=Mock(),
            run_chat=Mock(),
            record_agent_response=Mock(),
            show_page=Mock(),
            approve_scan=Mock()
        )

        log = patch.object(app, "log_event")
        self.log = log.start()
        self.addCleanup(log.stop)

    def test_scan_command(self):
        self.assertEqual(
            resolve_operator_command("scan selected target"),
            "operator_scan_selected"
        )

    def test_normalization(self):
        self.assertEqual(
            resolve_operator_command("  SCAN the selected TARGET  "),
            "operator_scan_selected"
        )

    def test_ambiguous_requests(self):
        for message in (
            "Do not scan selected target",
            "Explain how to scan selected target",
            "Scan 192.0.2.10",
            "Scan selected target and change settings"
        ):
            with self.subTest(message=message):
                self.assertIsNone(resolve_operator_command(message))

    def test_invalid_input(self):
        for message in (None, 12, "", [], {}):
            self.assertIsNone(resolve_operator_command(message))

    def test_direct_scan_skips_model(self):
        with patch.object(app, "select_tool") as model:
            app.PentesterGUI.run_agent_selection(
                self.window, "scan selected target"
            )

        model.assert_not_called()
        self.window.events.put.assert_called_once_with(
            ("agent_action", "operator_scan_selected")
        )

    def test_direct_reports_skip_model(self):
        with patch.object(app, "select_tool") as model:
            app.PentesterGUI.run_agent_selection(
                self.window, "show my reports"
            )

        model.assert_not_called()
        self.window.events.put.assert_called_once_with(
            ("agent_action", "list_reports")
        )

    def test_model_cannot_select_operator_only_action(self):
        with patch.object(
            app, "select_tool", return_value="operator_scan_selected"
        ):
            app.PentesterGUI.run_agent_selection(
                self.window, "An ambiguous request"
            )

        self.window.events.put.assert_called_once_with(
            ("agent_action", "unsupported")
        )

    def test_direct_scan_dispatch(self):
        with patch.object(
            app, "configured_target_label", return_value="127.0.0.1"
        ):
            app.PentesterGUI.execute_agent_action(
                self.window, "operator_scan_selected"
            )

        self.window.show_page.assert_called_once_with("Scanner")
        self.window.approve_scan.assert_called_once_with(
            operator_started=True
        )

    def test_model_selected_scan_retains_confirmation(self):
        with patch.object(
            app, "configured_target_label", return_value="127.0.0.1"
        ):
            app.PentesterGUI.execute_agent_action(
                self.window, "scan_localhost"
            )

        self.window.approve_scan.assert_called_once_with()

    def test_managed_worker_event(self):
        state = OperationState()
        events = WorkerEvents(state)
        token = state.begin(Operation.SELECTING)

        self.assertTrue(
            events.publish(
                token, "agent_action", "operator_scan_selected"
            )
        )


if __name__ == "__main__":
    unittest.main()
