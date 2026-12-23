import json
import tempfile
import unittest

from dataclasses import replace
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

from config.assessment_context import (
    AssessmentContext,
    assessment_scope_metadata,
    create_assessment_context
)

from config.environment_profiles import EnvironmentProfile
from config.settings_manager import get_default_settings

from tools import report_generator
from tools import assessment_logger
from tools import network_scanner

from agent import assessment_runner

from datetime import datetime, timezone
from uuid import uuid4


class TestProfileAssessment(unittest.TestCase):

    def setUp(self):
        self.target = "192.168.173.11"

        self.context = AssessmentContext(
            assessment_id=str(uuid4()),
            target=self.target,
            model="qwen2.5:3b",
            scanner_timeout=120,
            started_at=datetime.now(timezone.utc).isoformat(),
            assessment_mode="profile_targeted",
            profile_name="Example Lab",
            targeted_ports=(8080,)
        )

        self.settings = get_default_settings()
        self.settings["security"]["authorized_target"] = (
            self.target
        )

        self.findings = [{
            "target": self.target,
            "port": 8080,
            "protocol": "tcp",
            "state": "open",
            "service": "http"
        }]

    def test_scope_metadata(self):
        metadata = assessment_scope_metadata(self.context)

        self.assertEqual(
            metadata["assessment_mode"], "profile_targeted"
        )
        self.assertEqual(
            metadata["targeted_tcp_ports"], [8080]
        )

    def test_profile_context_snapshot(self):
        profile = EnvironmentProfile(
            "Example Lab", self.target, (8080,)
        )

        with (
            patch("config.assessment_context.require_valid_settings"),
            patch(
                "config.assessment_context.validate_scope",
                return_value=(True, "Eligible")
            ),
            patch(
                "config.assessment_context.is_authorized",
                return_value=True
            ),
            patch(
                "config.environment_profile_store.load_profiles",
                return_value=(profile,)
            )
        ):
            result = create_assessment_context(
                self.settings,
                mode="profile_targeted"
            )

        self.assertEqual(result.profile_name, "Example Lab")
        self.assertEqual(result.targeted_ports, (8080,))

    def test_invalid_scope(self):
        context = replace(self.context, targeted_ports=())

        with self.assertRaises(ValueError):
            assessment_scope_metadata(context)

    def test_targeted_report(self):
        with tempfile.TemporaryDirectory() as directory:
            with (
                patch.object(
                    report_generator,
                    "REPORT_DIR", Path(directory)
                ),
                patch.object(
                    report_generator,
                    "validate_scope",
                    return_value=(True, "Eligible")
                )
            ):
                json_file, markdown_file = (
                    report_generator.save_report(
                        self.findings,
                        "Test analysis",
                        self.context
                    )
                )

                report = json.loads(json_file.read_text())
                markdown = markdown_file.read_text()

                self.assertEqual(
                    report["targeted_tcp_ports"], [8080]
                )
                self.assertEqual(
                    report["scan_scope"],
                    "Targeted TCP ports: 8080"
                )
                self.assertIn(
                    "Assessment mode: Profile-targeted",
                    markdown
                )
                self.assertIn("Profile: Example Lab", markdown)

    def test_outside_port_rejected(self):
        findings = [
            dict(self.findings[0], port=443)
        ]

        with patch.object(
            report_generator,
            "validate_scope",
            return_value=(True, "Eligible")
        ):
            with self.assertRaises(ValueError):
                report_generator.save_report(
                    findings, "Test analysis", self.context
                )

    def test_targeted_audit(self):
        with (
            patch.object(
                assessment_logger, "validate_scope",
                return_value=(True, "Eligible")
            ),
            patch.object(
                assessment_logger, "is_authorized",
                return_value=True
            ),
            patch.object(
                assessment_logger, "log_event",
                return_value=True
            ) as writer
        ):
            assessment_logger.log_assessment_event(
                self.context, "scan_started", "scanner"
            )

        details = writer.call_args.kwargs["details"]

        self.assertEqual(
            details["targeted_tcp_ports"], [8080]
        )
        self.assertEqual(
            details["profile_name"], "Example Lab"
        )

    def test_scanner_uses_context_ports(self):
        with (
            patch.object(
                network_scanner, "load_settings",
                return_value=self.settings
            ),
            patch.object(
                network_scanner, "validate_scope",
                return_value=(True, "Eligible")
            ),
            patch.object(
                network_scanner, "is_authorized",
                return_value=True
            ),
            patch.object(
                network_scanner, "require_lab_route",
                return_value=None
            ),
            patch.object(
                network_scanner.subprocess, "run",
                return_value=CompletedProcess(
                    args=[], returncode=0,
                    stdout="<nmaprun/>", stderr=""
                )
            ) as process
        ):
            network_scanner.scan_localhost(self.context)

        command = process.call_args.args[0]
        self.assertEqual(
            command[command.index("-p") + 1], "8080"
        )

    def test_scanner_port_override_rejected(self):
        with self.assertRaises(ValueError):
            network_scanner.scan_localhost(
                self.context, ports=(443,)
            )


if __name__ == "__main__":
    unittest.main()
