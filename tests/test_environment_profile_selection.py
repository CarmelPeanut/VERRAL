import unittest

from unittest.mock import patch, sentinel

from config.authorization_review import TargetRecord

from config.environment_profiles import (
    EnvironmentProfile,
    DEFAULT_LOCAL_PROFILE
)

from config.environment_profile_selection import (
    list_profile_availability,
    select_environment_profile
)


MODULE = "config.environment_profile_selection"


class TestEnvironmentProfileSelection(unittest.TestCase):

    def setUp(self):
        self.android = EnvironmentProfile(
            "Example Lab", "192.168.173.11", (8080,)
        )

        self.record = TargetRecord(
            address=self.android.address,
            name=self.android.name,
            enabled=True
        )

        self.local = TargetRecord(
            address="127.0.0.1",
            name="Localhost",
            enabled=True
        )

        self.profiles = (
            DEFAULT_LOCAL_PROFILE,
            self.android
        )

        loader = patch(
            MODULE + ".load_profiles",
            return_value=self.profiles
        )
        self.loader = loader.start()
        self.addCleanup(loader.stop)

        targets = patch(
            MODULE + ".selectable_targets",
            return_value=(self.local, self.record)
        )
        self.targets = targets.start()
        self.addCleanup(targets.stop)

        selector = patch(
            MODULE + ".select_authorized_target",
            return_value=sentinel.selection
        )
        self.selector = selector.start()
        self.addCleanup(selector.stop)

    def test_available_profiles(self):
        result = list_profile_availability()
        self.assertTrue(all(p.available for p in result))

    def test_unauthorized_profile_displayed(self):
        self.targets.return_value = (self.local,)

        result = list_profile_availability()

        self.assertTrue(result[0].available)
        self.assertFalse(result[1].available)

    def test_authorized_selection_delegated(self):
        result = select_environment_profile(
            self.android,
            "127.0.0.1",
            confirmed=True
        )

        self.assertIs(result, sentinel.selection)

        self.selector.assert_called_once_with(
            self.record,
            "127.0.0.1",
            confirmed=True,
            scanning=False,
            chat_busy=False,
            load_error=None
        )

    def test_unauthorized_selection_blocked(self):
        self.targets.return_value = (self.local,)

        with self.assertRaises(PermissionError):
            select_environment_profile(
                self.android,
                "127.0.0.1",
                confirmed=True
            )

        self.selector.assert_not_called()

    def test_unconfirmed_selection_blocked(self):
        with self.assertRaises(PermissionError):
            select_environment_profile(
                self.android,
                "127.0.0.1",
                confirmed=False
            )

        self.selector.assert_not_called()

    def test_stale_profile_blocked(self):
        changed = EnvironmentProfile(
            "Renamed Lab", "192.168.173.11", (8080,)
        )

        self.loader.return_value = (
            DEFAULT_LOCAL_PROFILE, changed
        )

        with self.assertRaises(RuntimeError):
            select_environment_profile(
                self.android,
                "127.0.0.1",
                confirmed=True
            )

        self.selector.assert_not_called()

    def test_missing_profile_blocked(self):
        self.loader.return_value = (
            DEFAULT_LOCAL_PROFILE,
        )

        with self.assertRaises(RuntimeError):
            select_environment_profile(
                self.android,
                "127.0.0.1",
                confirmed=True
            )

        self.selector.assert_not_called()

    def test_invalid_profile_blocked(self):
        with self.assertRaises(ValueError):
            select_environment_profile(
                "192.168.173.11",
                "127.0.0.1",
                confirmed=True
            )

        self.selector.assert_not_called()


if __name__ == "__main__":
    unittest.main()
