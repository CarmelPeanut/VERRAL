import json
import stat
import unittest

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from tools.packet_evidence_export import export_packet_selection
from test_packet_explorer_stats import packet


class TestPacketEvidenceExport(unittest.TestCase):

    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

        self.result = {
            "operation_id": "synthetic-explorer",
            "capture_name": "synthetic.pcap",
            "capture_sha256": "a" * 64,
            "packet_count": 2,
            "truncated": False,
            "packets": [packet(), packet(number=2)]
        }

    def export(self, selection):
        return export_packet_selection(
            self.result,
            selection,
            authorized=True,
            report_dir=self.directory.name
        )

    def test_permission_required(self):
        with self.assertRaises(PermissionError):
            export_packet_selection(self.result, [])

    def test_empty_selection(self):
        with self.assertRaises(ValueError):
            self.export([])

    def test_foreign_packet_rejected(self):
        with self.assertRaises(ValueError):
            self.export([packet(number=999)])

    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            self.export([packet(), packet()])

    @patch(
        "tools.packet_evidence_export.require_audit",
        side_effect=RuntimeError("Audit failure")
    )
    def test_audit_failure_blocks_export(self, audit):
        with self.assertRaises(RuntimeError):
            self.export(self.result["packets"])

        self.assertEqual(list(Path(self.directory.name).iterdir()), [])

    @patch("tools.packet_evidence_export.require_audit")
    @patch("tools.packet_evidence_export.audit", return_value=True)
    def test_selected_evidence_export(self, audit, required_audit):
        original = deepcopy(self.result)

        exported = self.export([self.result["packets"][0]])

        path = Path(exported["report_path"])
        report = json.loads(path.read_text())

        self.assertEqual(report["selected_packet_count"], 1)
        self.assertEqual(report["analyzed_packet_count"], 2)
        self.assertEqual(report["capture_sha256"], "a" * 64)
        self.assertFalse(report["payload_included"])
        self.assertEqual(self.result, original)

        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        self.assertTrue(exported["completion_audited"])

    @patch("tools.packet_evidence_export.require_audit")
    @patch("tools.packet_evidence_export.audit", return_value=False)
    def test_completion_audit_failure_reported(self, audit, required_audit):
        exported = self.export(self.result["packets"])

        self.assertFalse(exported["completion_audited"])
        self.assertTrue(Path(exported["report_path"]).exists())

    @patch("tools.packet_evidence_export.require_audit")
    @patch("tools.packet_evidence_export.audit", return_value=True)
    def test_no_temporary_files(self, audit, required_audit):
        self.export(self.result["packets"])

        files = list(Path(self.directory.name).iterdir())
        self.assertEqual(len(files), 1)
        self.assertEqual(files[0].suffix, ".json")


if __name__ == "__main__":
    unittest.main()
