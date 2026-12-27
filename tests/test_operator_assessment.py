import json
import tempfile
import unittest

from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from config.assessment_context import (
    AssessmentContext,
    assessment_scope_metadata
)
from agent import pentest_agent
from tools import report_generator, assessment_logger


class TestOperatorAssessment(unittest.TestCase):

    def setUp(self):
        self.context = AssessmentContext(
            assessment_id=str(uuid4()),
            target="127.0.0.1",
            model="qwen2.5:3b",
            scanner_timeout=120,
            started_at=datetime.now(timezone.utc).isoformat(),
            assessment_mode="operator_targeted",
            targeted_ports=(4343,)
        )

        self.findings = [{
            "target": "127.0.0.1",
            "port": 4343,
            "protocol": "tcp",
            "state": "open",
            "service": "http"
        }]

    def test_metadata(self):
        metadata = assessment_scope_metadata(self.context)

        self.assertEqual(
            metadata["assessment_mode"], "operator_targeted"
        )
        self.assertEqual(metadata["targeted_tcp_ports"], [4343])
        self.assertNotIn("profile_name", metadata)

    def test_report(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(
                report_generator, "REPORT_DIR", Path(directory)
            ):
                json_file, markdown_file = report_generator.save_report(
                    self.findings, "Synthetic analysis", self.context
                )

                report = json.loads(json_file.read_text())

                self.assertEqual(
                    report["assessment_mode"], "operator_targeted"
                )
                self.assertEqual(report["targeted_tcp_ports"], [4343])
                self.assertEqual(
                    report["scan_scope"], "Targeted TCP ports: 4343"
                )
                self.assertIn(
                    "Assessment mode: Operator-targeted",
                    markdown_file.read_text()
                )

    def test_report_rejects_wrong_port(self):
        findings = [dict(self.findings[0], port=8080)]

        with self.assertRaises(ValueError):
            report_generator.save_report(
                findings, "Synthetic analysis", self.context
            )

    def test_analysis_rejects_wrong_port(self):
        findings = [dict(self.findings[0], port=8080)]

        with patch("agent.ai_provider.create_provider") as provider:
            with self.assertRaises(ValueError):
                pentest_agent.analyze_scan(findings, self.context)

            provider.assert_not_called()

    def test_empty_findings_describe_scope(self):
        with patch("agent.ai_provider.create_provider") as provider:
            result = pentest_agent.analyze_scan([], self.context)

            self.assertIn("Targeted TCP ports: 4343", result)
            self.assertIn("No open services were detected", result)
            provider.assert_not_called()

    def test_audit_metadata(self):
        with patch.object(
            assessment_logger, "log_event", return_value=True
        ) as writer:
            assessment_logger.log_assessment_event(
                self.context, "scan_started", "scanner"
            )

            details = writer.call_args.kwargs["details"]
            self.assertEqual(details["targeted_tcp_ports"], [4343])
            self.assertEqual(
                details["assessment_mode"], "operator_targeted"
            )


if __name__ == "__main__":
    unittest.main()
