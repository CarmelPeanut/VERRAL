import tempfile
import unittest

from pathlib import Path

from config.environment_profiles import (
    EnvironmentProfile,
    DEFAULT_LOCAL_PROFILE
)

from config.environment_profile_store import (
    load_profiles,
    save_profiles,
    validate_profiles
)


class TestEnvironmentProfileStore(unittest.TestCase):

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)

        self.path = Path(directory.name) / "profiles.json"
        self.default = (DEFAULT_LOCAL_PROFILE,)

        self.android = EnvironmentProfile(
            "Example Lab", "192.168.173.11", (8080,)
        )

        self.profiles = self.default + (self.android,)

    def test_missing_store_returns_default(self):
        self.assertEqual(
            load_profiles(self.path), self.default
        )

    def test_save_and_reload(self):
        self.assertTrue(save_profiles(
            self.default, self.profiles, self.path
        ))

        self.assertEqual(
            load_profiles(self.path), self.profiles
        )

    def test_unchanged_save(self):
        self.assertFalse(save_profiles(
            self.default, self.default, self.path
        ))

    def test_stale_save_rejected(self):
        save_profiles(
            self.default, self.profiles, self.path
        )

        with self.assertRaises(RuntimeError):
            save_profiles(
                self.default, self.default, self.path
            )

    def test_duplicate_address_rejected(self):
        duplicate = EnvironmentProfile(
            "Another Phone", "192.168.173.11"
        )

        with self.assertRaises(ValueError):
            validate_profiles(
                self.profiles + (duplicate,)
            )

    def test_duplicate_name_rejected(self):
        duplicate = EnvironmentProfile(
            "example lab", "192.168.173.12"
        )

        with self.assertRaises(ValueError):
            validate_profiles(
                self.profiles + (duplicate,)
            )

    def test_default_profile_protected(self):
        with self.assertRaises(ValueError):
            validate_profiles((self.android,))

    def test_malformed_json_rejected(self):
        self.path.write_text("{invalid json")

        with self.assertRaises(ValueError):
            load_profiles(self.path)

    def test_duplicate_json_keys_rejected(self):
        self.path.write_text(
            '{"version": 1, "version": 1, "profiles": []}'
        )

        with self.assertRaises(ValueError):
            load_profiles(self.path)

    def test_corrupt_store_not_overwritten(self):
        self.path.write_text("invalid")

        with self.assertRaises(ValueError):
            save_profiles(
                self.default, self.profiles, self.path
            )

        self.assertEqual(
            self.path.read_text(), "invalid"
        )


if __name__ == "__main__":
    unittest.main()
