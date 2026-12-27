import json
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from config import settings_manager as manager
from config.settings_validator import validate_settings
from config.settings_actions import restore_editable_defaults
from config.settings_collector import (
    EDITABLE_FIELDS,
    collect_settings
)
from config.settings_persistence import persist_configuration
from gui.startup_navigation import workspace_startup_enabled


class TestStartupPreferences(unittest.TestCase):

    def setUp(self):
        self.settings = manager.get_default_settings()

    def test_default_workspace(self):
        self.assertEqual(
            self.settings["appearance"]["startup_view"],
            "workspace"
        )

    def test_invalid_startup_view(self):
        for value in ("unknown", None, False, 5):
            with self.subTest(value=value):
                self.settings["appearance"]["startup_view"] = value
                self.assertTrue(validate_settings(self.settings))

    def test_legacy_configuration(self):
        del self.settings["appearance"]["startup_view"]

        with TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            original = json.dumps(self.settings)
            path.write_text(original)

            with patch.object(manager, "SETTINGS_FILE", path):
                loaded = manager.load_settings_strict()

            self.assertEqual(
                loaded["appearance"]["startup_view"],
                "workspace"
            )

            self.assertEqual(path.read_text(), original)

    def test_collect_startup_preference(self):
        values = {
            (section, key): str(self.settings[section][key])
            for section, key in EDITABLE_FIELDS
        }

        values[("appearance", "startup_view")] = "dashboard"

        draft = collect_settings(self.settings, values)

        self.assertEqual(
            draft["appearance"]["startup_view"], "dashboard"
        )

        self.assertEqual(
            self.settings["appearance"]["startup_view"], "workspace"
        )

    def test_restore_default(self):
        self.settings["appearance"]["startup_view"] = "dashboard"

        draft = restore_editable_defaults(self.settings)

        self.assertEqual(
            draft["appearance"]["startup_view"], "workspace"
        )

    def test_startup_preference_respected(self):
        with patch.object(
            manager, "load_settings_strict",
            return_value=self.settings
        ):
            self.assertTrue(workspace_startup_enabled())

            self.settings["appearance"]["startup_view"] = "dashboard"

            self.assertFalse(workspace_startup_enabled())

    def test_configuration_failure(self):
        with patch.object(
            manager, "load_settings_strict",
            side_effect=ValueError("Invalid configuration")
        ):
            self.assertFalse(workspace_startup_enabled())

    def test_persistent_preference(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)

            with patch.object(
                manager, "CONFIG_DIR", folder
            ), patch.object(
                manager, "SETTINGS_FILE", folder / "settings.json"
            ):
                manager.save_settings(self.settings)

                draft = manager.get_default_settings()
                draft["appearance"]["startup_view"] = "dashboard"

                result, changed = persist_configuration(
                    self.settings, draft
                )

                self.assertTrue(changed)
                self.assertEqual(
                    manager.load_settings_strict(), result
                )
                self.assertFalse(workspace_startup_enabled())


if __name__ == "__main__":
    unittest.main()
