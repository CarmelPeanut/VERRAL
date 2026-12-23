import unittest

from config.environment_profiles import (
    EnvironmentProfile,
    DEFAULT_LOCAL_PROFILE
)


class TestEnvironmentProfiles(unittest.TestCase):

    def test_default_local_profile(self):
        self.assertEqual(
            DEFAULT_LOCAL_PROFILE.address,
            "127.0.0.1"
        )
        self.assertEqual(
            DEFAULT_LOCAL_PROFILE.perspective,
            "local"
        )

    def test_remote_profile(self):
        profile = EnvironmentProfile(
            "Example Lab",
            "192.168.173.11",
            (8080,)
        )

        self.assertEqual(profile.perspective, "remote")
        self.assertEqual(profile.expected_tcp_ports, (8080,))

    def test_invalid_name(self):
        with self.assertRaises(ValueError):
            EnvironmentProfile("", "127.0.0.1")

    def test_invalid_address(self):
        with self.assertRaises(ValueError):
            EnvironmentProfile("Invalid", "999.0.0.1")

    def test_invalid_port(self):
        with self.assertRaises(ValueError):
            EnvironmentProfile(
                "Invalid", "127.0.0.1", (65536,)
            )

    def test_boolean_port_rejected(self):
        with self.assertRaises(ValueError):
            EnvironmentProfile(
                "Invalid", "127.0.0.1", (True,)
            )

    def test_duplicate_ports(self):
        with self.assertRaises(ValueError):
            EnvironmentProfile(
                "Invalid", "127.0.0.1", (8080, 8080)
            )

    def test_multiple_expected_ports(self):
        profile = EnvironmentProfile(
            "Lab Server", "192.168.173.11", (80, 8080)
        )
        self.assertEqual(
            profile.expected_tcp_ports, (80, 8080)
        )


if __name__ == "__main__":
    unittest.main()
