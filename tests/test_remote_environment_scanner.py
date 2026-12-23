import unittest

from subprocess import CompletedProcess
from unittest.mock import patch

from config.assessment_context import AssessmentContext
from config.settings_manager import get_default_settings
from config.network_environment import NetworkEnvironment

from tools import network_scanner as scanner


class TestRemoteEnvironmentScanner(unittest.TestCase):

    def setUp(self):
        self.target = "192.168.173.11"

        self.settings = get_default_settings()
        self.settings["security"]["authorized_target"] = (
            self.target
        )

        self.context = AssessmentContext(
            assessment_id="test-assessment",
            target=self.target,
            model="test-model",
            scanner_timeout=120,
            started_at="2026-12-23T00:00:00+00:00"
        )

        self.environment = NetworkEnvironment(
            "Example Lab",
            "192.168.173.0/24",
            "enp0s3",
            "10.0.2.0/24",
            "10.0.2.2"
        )

        patches = {
            "load_settings": self.settings,
            "validate_scope": (True, "Eligible"),
            "is_authorized": True,
            "require_lab_route": self.environment
        }

        for name, value in patches.items():
            patcher = patch.object(
                scanner, name, return_value=value
            )

            setattr(self, name, patcher.start())
            self.addCleanup(patcher.stop)

        process = patch.object(
            scanner.subprocess, "run"
        )

        self.process = process.start()
        self.addCleanup(process.stop)

        self.process.return_value = CompletedProcess(
            args=[],
            returncode=0,
            stdout=(
                '<nmaprun><host>'
                '<status state="up"/>'
                '<ports>'
                '<port protocol="tcp" portid="8080">'
                '<state state="open"/>'
                '<service name="http"/>'
                '</port>'
                '</ports>'
                '</host></nmaprun>'
            ),
            stderr=""
        )

    def test_routed_assessment(self):
        findings = scanner.scan_localhost(self.context)

        command = self.process.call_args.args[0]

        self.assertIn("-Pn", command)
        self.assertEqual(command[-1], self.target)
        self.assertEqual(findings[0]["port"], 8080)

    def test_targeted_assessment(self):
        scanner.scan_localhost(
            self.context, ports=(8080,)
        )

        command = self.process.call_args.args[0]
        self.assertEqual(
            command[command.index("-p") + 1],
            "8080"
        )

    def test_multiple_ports(self):
        scanner.scan_localhost(
            self.context, ports=(80, 8080)
        )

        command = self.process.call_args.args[0]
        self.assertEqual(
            command[command.index("-p") + 1],
            "80,8080"
        )

    def test_invalid_ports(self):
        for ports in ((), (0,), (65536,), (True,), (80, 80)):
            with self.subTest(ports=ports):
                with self.assertRaises(ValueError):
                    scanner.scan_localhost(
                        self.context, ports=ports
                    )

        self.process.assert_not_called()

    def test_authorization_required(self):
        self.is_authorized.return_value = False

        with self.assertRaises(PermissionError):
            scanner.scan_localhost(
                self.context, ports=(8080,)
            )

        self.process.assert_not_called()

    def test_route_required(self):
        self.require_lab_route.side_effect = PermissionError(
            "Route unavailable"
        )

        with self.assertRaises(PermissionError):
            scanner.scan_localhost(self.context)

        self.process.assert_not_called()

    def test_direct_assessment_preserved(self):
        self.require_lab_route.return_value = None

        scanner.scan_localhost(self.context)

        command = self.process.call_args.args[0]
        self.assertNotIn("-Pn", command)

    def test_missing_host_record(self):
        self.process.return_value.stdout = "<nmaprun/>"

        with self.assertRaises(RuntimeError):
            scanner.scan_localhost(self.context)


if __name__ == "__main__":
    unittest.main()
