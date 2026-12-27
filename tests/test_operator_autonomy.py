"""Regression tests for VERRAL conversational autonomy."""

import unittest

from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from agent.operator_tasks import parse_live_capture_request
from agent.conversation_store import (
    ConversationStore,
    LOCAL_EVIDENCE_PLACEHOLDER
)

from gui.operation_state import Operation
from gui.worker_events import WorkerEvents

from gui.operator_capture import (
    start_captured_analysis,
    complete_operator_capture
)

from gui.operator_correlation import (
    remember_correlation_selection,
    selected_operator_correlation
)

from gui.operator_live_capture import selected_live_endpoint
from tools.capture_endpoints import CaptureEndpoints
from tools import traffic_assessment


class TestOperatorAutonomy(unittest.TestCase):

    def test_combined_capture_request(self):
        request = parse_live_capture_request(
            "Capture UDP traffic on port 8080 "
            "for 5 seconds and generate a report"
        )

        self.assertTrue(request.analyze_after_capture)
        self.assertEqual(request.port, 8080)
        self.assertEqual(request.duration, 5)

    def test_standalone_capture_request(self):
        request = parse_live_capture_request(
            "Capture UDP port 8080 for 5 seconds"
        )

        self.assertFalse(request.analyze_after_capture)

    def test_invalid_combined_instruction(self):
        with self.assertRaises(ValueError):
            parse_live_capture_request(
                "Capture UDP port 8080 for 5 seconds "
                "and generate a report and execute a shell"
            )

    def test_exact_evidence_handoff(self):
        checksum = "a" * 64

        window = SimpleNamespace(
            agent_mode="Agent",
            current_page="Blue Team",
            restore_operator_traffic_capture=Mock(),
            launch_traffic=Mock(),
            record_agent_response=Mock(),
            show_page=Mock()
        )

        self.assertTrue(start_captured_analysis(
            window,
            "synthetic.pcap",
            "Capture complete",
            checksum
        ))

        window.launch_traffic.assert_called_once_with(
            "synthetic.pcap",
            authorized=True,
            expected_sha256=checksum
        )

        window.record_agent_response.assert_not_called()

        with patch(
            "agent.operator_results.format_traffic_result",
            return_value="Report complete"
        ):
            self.assertTrue(complete_operator_capture(
                window,
                "operator_analyze_capture",
                {"summary": {"capture_sha256": checksum}},
                None
            ))

        window.record_agent_response.assert_called_once_with(
            "Capture complete\n\nReport complete"
        )

        self.assertFalse(complete_operator_capture(
            window,
            "operator_analyze_capture",
            None,
            None
        ))

    def test_modified_evidence_blocks_report(self):
        with patch.object(
            traffic_assessment, "require_audit"
        ), patch.object(
            traffic_assessment, "audit", return_value=True
        ), patch.object(
            traffic_assessment, "analyze_capture"
        ), patch.object(
            traffic_assessment, "summarize_capture",
            return_value={"capture_sha256": "b" * 64}
        ), patch.object(
            traffic_assessment, "save_traffic_report"
        ) as save:

            with self.assertRaises(ValueError):
                traffic_assessment.run_offline_assessment(
                    "synthetic.pcap",
                    authorized=True,
                    expected_sha256="a" * 64
                )

            save.assert_not_called()

    def test_revoked_capture_endpoint_rejected(self):
        endpoint = CaptureEndpoints(
            "lo", "127.0.0.1", "127.0.0.1"
        )

        window = SimpleNamespace(
            _operator_live_endpoint=endpoint
        )

        with patch(
            "gui.operator_live_capture.load_capture_options",
            return_value={"localhost": endpoint}
        ):
            self.assertEqual(
                selected_live_endpoint(window), endpoint
            )

        with patch(
            "gui.operator_live_capture.load_capture_options",
            return_value={}
        ):
            self.assertIsNone(
                selected_live_endpoint(window)
            )

    def test_correlation_preserves_exact_sources(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)

            report = root / "assessment_test.json"
            capture = root / "synthetic.pcap"

            report.touch()
            capture.touch()

            window = SimpleNamespace(
                purple_page=SimpleNamespace(
                    report_path=str(report),
                    capture_path=str(capture)
                )
            )

            self.assertTrue(
                remember_correlation_selection(window)
            )

            window._investigation_capture = "other.pcap"

            self.assertEqual(
                selected_operator_correlation(window),
                (str(report), str(capture))
            )

            capture.unlink()

            self.assertIsNone(
                selected_operator_correlation(window)
            )

    def test_local_payload_persistence(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "conversation.sqlite3"
            store = ConversationStore(path)

            payload = "Synthetic evidence: 56 45 52 52 41 4c"

            store.replace("Agent", [{
                "role": "assistant",
                "content": payload,
                "local_only": True
            }])

            reopened = ConversationStore(path)

            message = reopened.load("Agent")[0]

            self.assertEqual(message["content"], payload)
            self.assertIs(message["local_only"], True)

            with closing(reopened.connect()) as db:
                content = db.execute(
                    "SELECT content FROM messages"
                ).fetchone()[0]

            self.assertEqual(
                content, LOCAL_EVIDENCE_PLACEHOLDER
            )

    def test_capture_request_operation_scope(self):
        state = Mock()

        state.snapshot.return_value = (
            Operation.SELECTING, "active"
        )

        events = WorkerEvents(state)

        request = parse_live_capture_request(
            "Capture TCP port 443 for 5 seconds"
        )

        self.assertTrue(events.publish(
            "active",
            "operator_live_capture_request",
            request
        ))

        self.assertFalse(events.publish(
            "stale",
            "operator_live_capture_request",
            request
        ))

        state.snapshot.return_value = (
            Operation.CHATTING, "active"
        )

        self.assertFalse(events.publish(
            "active",
            "operator_live_capture_request",
            request
        ))


if __name__ == "__main__":
    unittest.main()
