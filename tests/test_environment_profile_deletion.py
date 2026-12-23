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
    delete_profile
)


class TestEnvironmentProfileDeletion(unittest.TestCase):

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)

        self.path = Path(directory.name) / "profiles.json"

        self.remote = EnvironmentProfile(
            "Temporary Server",
            "192.168.173.11",
            (8080,)
        )

        save_profiles(
            (DEFAULT_LOCAL_PROFILE,),
            (DEFAULT_LOCAL_PROFILE, self.remote),
            self.path
        )

    def test_delete_profile(self):
        self.assertTrue(delete_profile(
            self.remote,
            confirmed=True,
            path=self.path
        ))

        self.assertEqual(
            load_profiles(self.path),
            (DEFAULT_LOCAL_PROFILE,)
        )

    def test_default_profile_protected(self):
        with self.assertRaises(PermissionError):
            delete_profile(
                DEFAULT_LOCAL_PROFILE,
                confirmed=True,
                path=self.path
            )

    def test_deletion_requires_confirmation(self):
        with self.assertRaises(PermissionError):
            delete_profile(
                self.remote,
                confirmed=False,
                path=self.path
            )

    def test_stale_profile_rejected(self):
        changed = EnvironmentProfile(
            "Renamed Server", "192.168.173.11", (8080,)
        )

        save_profiles(
            load_profiles(self.path),
            (DEFAULT_LOCAL_PROFILE, changed),
            self.path
        )

        with self.assertRaises(RuntimeError):
            delete_profile(
                self.remote,
                confirmed=True,
                path=self.path
            )


if __name__ == "__main__":
    unittest.main()
