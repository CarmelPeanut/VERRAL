import json
import unittest

from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

from config.app_info import application_info, application_title, CREATOR
from tools import report_generator


class TestReportBranding(unittest.TestCase):

    def setUp(self):

        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

        with patch.object(
            report_generator,
            "REPORT_DIR",
            Path(self.directory.name)
        ):

            self.json_file, self.markdown_file = (
                report_generator.save_report(
                    [],
                    "Synthetic test assessment."
                )
            )

        self.report = json.loads(self.json_file.read_text())
        self.markdown = self.markdown_file.read_text()

    def test_application_metadata(self):
        self.assertEqual(
            self.report["application"],
            application_info()
        )

    def test_markdown_identity(self):
        self.assertIn(application_title(), self.markdown)

    def test_creator_attribution(self):
        self.assertIn(CREATOR, self.markdown)

    def test_evidence_preserved(self):
        self.assertEqual(self.report["findings"], [])

    def test_analysis_unverified(self):
        self.assertFalse(self.report["analysis_verified"])

    def test_report_filename_compatibility(self):
        self.assertTrue(
            self.json_file.name.startswith("assessment_")
        )

        self.assertEqual(
            self.json_file.stem,
            self.markdown_file.stem
        )


if __name__ == "__main__":
    unittest.main()
