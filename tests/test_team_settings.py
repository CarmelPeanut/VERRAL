import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from gui.settings_page import SettingsPage
from gui.app import PentesterGUI


class TestTeamSettings(unittest.TestCase):

    def setUp(self):
        self.page = SimpleNamespace(
            settings_tabs={
                name: Mock()
                for name in (
                    "General", "Red Team",
                    "Blue Team", "Purple Team"
                )
            },
            settings_tab_menu=Mock(),
            fields={"draft": "unchanged"}
        )

    def test_all_tabs_selectable(self):
        for name in self.page.settings_tabs:
            with self.subTest(name=name):
                SettingsPage.select_settings_tab(self.page, name)
                self.assertEqual(self.page.active_settings_tab, name)
                self.page.settings_tab_menu.set.assert_called_with(name)

    def test_selected_tab_visible(self):
        SettingsPage.select_settings_tab(self.page, "Blue Team")
        self.page.settings_tabs["Blue Team"].pack.assert_called_once()

    def test_other_tabs_hidden(self):
        SettingsPage.select_settings_tab(self.page, "Purple Team")
        for frame in self.page.settings_tabs.values():
            frame.pack_forget.assert_called_once()

    def test_draft_preserved(self):
        SettingsPage.select_settings_tab(self.page, "Red Team")
        SettingsPage.select_settings_tab(self.page, "General")
        self.assertEqual(self.page.fields, {"draft": "unchanged"})

    def test_invalid_tab_rejected(self):
        with self.assertRaises(ValueError):
            SettingsPage.select_settings_tab(self.page, "Unknown")

    def test_workspace_shortcuts(self):
        for team in ("Red Team", "Blue Team", "Purple Team"):
            with self.subTest(team=team):
                window = SimpleNamespace(
                    current_page="Settings",
                    show_page=Mock(),
                    settings_page=Mock()
                )
                self.assertTrue(
                    PentesterGUI.open_team_settings(window, team)
                )
                window.show_page.assert_called_once_with("Settings")
                window.settings_page.select_settings_tab.assert_called_once_with(team)

    def test_navigation_denied(self):
        window = SimpleNamespace(
            current_page="Scanner",
            show_page=Mock(),
            settings_page=Mock()
        )
        self.assertFalse(
            PentesterGUI.open_team_settings(window, "Red Team")
        )
        window.settings_page.select_settings_tab.assert_not_called()

    def test_invalid_team_rejected(self):
        window = SimpleNamespace(show_page=Mock())
        with self.assertRaises(ValueError):
            PentesterGUI.open_team_settings(window, "Unknown")
        window.show_page.assert_not_called()


if __name__ == "__main__":
    unittest.main()
