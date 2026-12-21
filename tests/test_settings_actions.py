import copy
import json
import unittest

from unittest.mock import MagicMock, patch

from config import settings_actions as actions
from config.settings_manager import get_default_settings


class TestSettingsActions(unittest.TestCase):

    def setUp(self):

        self.settings = get_default_settings()

        self.session = MagicMock()
        self.session.__enter__.return_value = self.session

        self.response = MagicMock()
        self.response.__enter__.return_value = self.response
        self.response.status_code = 200

        self.session.get.return_value = self.response

        self.response.iter_content.return_value = [
            json.dumps({
                "models": [
                    {"name": "qwen2.5:3b"}
                ]
            }).encode()
        ]

        patcher = patch.object(
            actions.requests,
            "Session",
            return_value=self.session,
        )

        patcher.start()
        self.addCleanup(patcher.stop)

    def check(self):
        return actions.check_ollama_connection(
            self.settings,
            authorized=True,
        )

    def test_01_restore_editable_defaults(self):

        self.settings["scanner"]["timeout"] = 180

        result = actions.restore_editable_defaults(
            self.settings
        )

        self.assertEqual(result["scanner"]["timeout"], 120)

    def test_02_protected_target_preserved(self):

        self.settings["security"][
            "authorized_target"
        ] = "192.168.56.101"

        result = actions.restore_editable_defaults(
            self.settings
        )

        self.assertEqual(
            result["security"]["authorized_target"],
            "192.168.56.101",
        )

    def test_03_original_preserved(self):

        original = copy.deepcopy(self.settings)

        actions.restore_editable_defaults(self.settings)

        self.assertEqual(self.settings, original)

    def test_04_explicit_permission_required(self):

        with self.assertRaises(PermissionError):
            actions.check_ollama_connection(
                self.settings
            )

        self.session.get.assert_not_called()

    def test_05_unexpected_endpoint_rejected(self):

        self.settings["ai"]["endpoint"] = (
            "http://192.0.2.1:11434"
        )

        with self.assertRaises(PermissionError):
            self.check()

        self.session.get.assert_not_called()

    def test_06_connection_success(self):

        result = self.check()

        self.assertTrue(result["reachable"])
        self.assertTrue(result["model_available"])
        self.assertFalse(result["inference_requested"])

    def test_07_missing_model(self):

        self.response.iter_content.return_value = [
            b'{"models":[]}'
        ]

        self.assertFalse(
            self.check()["model_available"]
        )

    def test_08_redirect_rejected(self):

        self.response.status_code = 302

        with self.assertRaises(RuntimeError):
            self.check()

    def test_09_invalid_response(self):

        self.response.iter_content.return_value = [
            b'{"models":"invalid"}'
        ]

        with self.assertRaises(ValueError):
            self.check()

    def test_10_response_limit(self):

        self.response.iter_content.return_value = [
            b"x" * 300000
        ]

        with self.assertRaises(ValueError):
            self.check()

    def test_11_connection_timeout(self):

        self.session.get.side_effect = (
            actions.requests.Timeout()
        )

        with self.assertRaises(RuntimeError):
            self.check()


if __name__ == "__main__":
    unittest.main()
