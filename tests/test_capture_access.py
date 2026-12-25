import hashlib
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

from tools import capture_access, live_capture


class TestCaptureAccess(unittest.TestCase):

    def setUp(self):

        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)

        self.root = Path(directory.name)

        identifier = str(uuid4())

        self.path = self.root / f"capture_{identifier}.pcap"
        self.path.write_bytes(b"synthetic-test-evidence")
        self.path.chmod(0o600)

        self.result = {
            "operation_id": identifier,
            "capture_path": str(self.path),
            "capture_sha256": hashlib.sha256(
                self.path.read_bytes()
            ).hexdigest(),
        }

        for name, value in (
            ("CAPTURE_DIR", self.root),
        ):
            patcher = patch.object(
                live_capture, name, value
            )

            patcher.start()
            self.addCleanup(patcher.stop)

        for name in (
            "require_current_authorization",
            "require_endpoint_authorization",
            "load_settings_strict"
        ):
            patcher = patch.object(
                live_capture, name,
                side_effect=AssertionError(
                    "Offline viewing must not require active network scope"
                )
            )
            patcher.start()
            self.addCleanup(patcher.stop)

        audit = patch.object(
            live_capture, "require_audit"
        )

        self.audit = audit.start()
        self.addCleanup(audit.stop)

        completion = patch.object(
            live_capture, "audit", return_value=True
        )

        self.completion = completion.start()
        self.addCleanup(completion.stop)

        executable = patch.object(
            capture_access.shutil,
            "which",
            return_value="/usr/bin/wireshark",
        )

        executable.start()
        self.addCleanup(executable.stop)

        process = patch.object(
            capture_access.subprocess, "Popen"
        )

        self.process = process.start()
        self.addCleanup(process.stop)

    def open(self):
        return capture_access.open_raw_capture(
            self.result,
            authorized=True,
        )

    def test_01_permission_required(self):

        with self.assertRaises(PermissionError):
            capture_access.open_raw_capture(self.result)

        self.process.assert_not_called()

    def test_02_valid_evidence(self):

        self.assertEqual(
            capture_access.validate_capture_file(
                self.result
            ),
            self.path,
        )

    def test_03_modified_evidence_rejected(self):

        self.path.write_bytes(b"modified evidence")

        with self.assertRaises(ValueError):
            self.open()

        self.process.assert_not_called()

    def test_04_unexpected_path_rejected(self):

        self.result["capture_path"] = "/tmp/other.pcap"

        with self.assertRaises(PermissionError):
            self.open()

        self.process.assert_not_called()

    def test_05_unsafe_permissions_rejected(self):

        self.path.chmod(0o644)

        with self.assertRaises(PermissionError):
            self.open()

    def test_06_audit_failure_blocks_viewer(self):

        self.audit.side_effect = RuntimeError(
            "Simulated audit failure"
        )

        with self.assertRaises(RuntimeError):
            self.open()

        self.process.assert_not_called()

    def test_07_offline_viewer_launch(self):

        self.assertTrue(self.open())

        command = self.process.call_args.args[0]

        self.assertEqual(command, [
            "/usr/bin/wireshark",
            "-n",
            "-r",
            str(self.path),
        ])

    def test_08_completion_audit_failure(self):

        self.completion.return_value = False

        self.assertFalse(self.open())
        self.process.assert_called_once()


    def test_09_recorded_localhost_scope(self):
        self.result["scope"] = {
            "target": "127.0.0.1",
            "interface": "lo"
        }

        self.assertTrue(self.open())

        details = self.audit.call_args.args[2]

        self.assertEqual(
            details["capture_peer_address"], "127.0.0.1"
        )

    def test_10_recorded_lab_scope(self):
        self.result["scope"] = {
            "target": "192.0.2.10",
            "peer_address": "192.0.2.20",
            "interface": "enp0s8"
        }

        self.assertTrue(self.open())

        details = self.audit.call_args.args[2]

        self.assertEqual(
            details["capture_peer_address"], "192.0.2.20"
        )

    def test_11_legacy_scope(self):
        self.assertTrue(self.open())

        details = self.audit.call_args.args[2]

        self.assertEqual(
            details["capture_scope_status"], "not_recorded"
        )

    def test_12_invalid_recorded_scope(self):
        self.result["scope"] = {
            "target": "127.0.0.1",
            "peer_address": "192.0.2.20",
            "interface": "lo"
        }

        with self.assertRaises(ValueError):
            self.open()

        self.process.assert_not_called()


if __name__ == "__main__":
    unittest.main()
