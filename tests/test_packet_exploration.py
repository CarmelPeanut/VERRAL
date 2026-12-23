import unittest

from time import monotonic, sleep
from types import SimpleNamespace
from unittest.mock import Mock, patch

from gui.app import PentesterGUI
from gui.operation_state import Operation, OperationState
from gui.worker_events import WorkerEvents
from gui.worker_runtime import WorkerRuntime

from tools.packet_exploration import run_packet_exploration


RESULT = {
    "capture_name": "synthetic.pcap",
    "capture_sha256": "a" * 64,
    "packet_count": 0,
    "truncated": False,
    "packets": []
}


class TestPacketExploration(unittest.TestCase):

    @patch("tools.packet_exploration.explore_capture")
    @patch("tools.packet_exploration.log_event", return_value=True)
    def test_permission_required(self, audit, explorer):
        with self.assertRaises(PermissionError):
            run_packet_exploration("synthetic.pcap")

        explorer.assert_not_called()

    @patch("tools.packet_exploration.explore_capture")
    @patch("tools.packet_exploration.log_event", return_value=False)
    def test_audit_failure_blocks_analysis(self, audit, explorer):
        with self.assertRaises(RuntimeError):
            run_packet_exploration("synthetic.pcap", authorized=True)

        explorer.assert_not_called()

    @patch("tools.packet_exploration.explore_capture", return_value=RESULT)
    @patch("tools.packet_exploration.log_event", return_value=True)
    def test_successful_exploration(self, audit, explorer):
        result = run_packet_exploration(
            "synthetic.pcap", authorized=True
        )

        self.assertEqual(result["packet_count"], 0)
        self.assertIn("operation_id", result)
        self.assertEqual(audit.call_count, 2)

    @patch("tools.packet_exploration.explore_capture", return_value=RESULT)
    @patch(
        "tools.packet_exploration.log_event",
        side_effect=[True, False, True]
    )
    def test_completion_audit_failure(self, audit, explorer):
        with self.assertRaises(RuntimeError):
            run_packet_exploration("synthetic.pcap", authorized=True)

    def test_operation_state(self):
        state = OperationState()
        token = state.begin(Operation.PACKET_EXPLORATION)

        self.assertIsNotNone(token)
        self.assertEqual(state.legacy_flags(), (True, False))
        self.assertTrue(state.finish(token))
        self.assertIs(state.state, Operation.IDLE)

    def test_event_isolation(self):
        state = OperationState()
        token = state.begin(Operation.PACKET_EXPLORATION)
        events = WorkerEvents(state)

        self.assertTrue(events.publish(token, "explorer_result", "{}"))
        self.assertFalse(events.publish(token, "traffic_result", "{}"))
        self.assertFalse(events.publish(token, "explorer_finished", "invalid"))

    def test_managed_worker(self):
        runtime = WorkerRuntime()
        received = []

        runtime.launch(
            Operation.PACKET_EXPLORATION,
            target=lambda: runtime.sink.put(("explorer_result", "{}"))
        )

        deadline = monotonic() + 5

        while runtime.lifecycle.busy:
            runtime.drain(lambda event, value: received.append(event))

            if monotonic() > deadline:
                self.fail("Explorer worker did not finish")

            sleep(0.01)

        self.assertEqual(
            received,
            ["explorer_result", "explorer_finished"]
        )

    def test_report_result_preserved(self):
        window = SimpleNamespace(
            _traffic_result={"summary": "preserved"},
            _explorer_result=None,
            _explorer_error=None
        )

        PentesterGUI._apply_explorer_event(
            window, "explorer_error", "Simulated failure"
        )

        self.assertEqual(
            window._traffic_result,
            {"summary": "preserved"}
        )

    @patch("gui.app.protected_flags", return_value=(False, False))
    @patch("gui.app.remember_capture")
    def test_existing_traffic_workflow_preserved(self, remember, flags):
        result = {"packets": []}

        window = SimpleNamespace(
            _explorer_result=result,
            _traffic_result=None,
            _traffic_error=None,
            launch_worker=Mock(),
            events=Mock()
        )

        PentesterGUI.launch_traffic(
            window, "synthetic.pcap", authorized=True
        )

        self.assertIs(window._explorer_result, result)


if __name__ == "__main__":
    unittest.main()
