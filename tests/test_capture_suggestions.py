import unittest

from config.environment_profiles import EnvironmentProfile
from tools.capture_endpoints import CaptureEndpoints

from tools.capture_suggestions import (
    suggest_capture_endpoint,
    suggest_profile_port
)


class TestCaptureSuggestions(unittest.TestCase):

    def setUp(self):
        self.profile = EnvironmentProfile(
            "Example Lab", "192.168.173.11", (8080,)
        )

        self.options = {
            "Localhost": CaptureEndpoints(
                "lo", "127.0.0.1", "127.0.0.1"
            ),
            "Android": CaptureEndpoints(
                "enp0s3", "10.0.2.15", "192.168.173.11"
            )
        }

    def test_remote_endpoint_suggested(self):
        self.assertEqual(
            suggest_capture_endpoint(
                self.options,
                "192.168.173.11",
                (self.profile,)
            ),
            ("Android", 8080)
        )

    def test_localhost_suggested(self):
        self.assertEqual(
            suggest_capture_endpoint(
                self.options, "127.0.0.1", ()
            ),
            ("Localhost", None)
        )

    def test_missing_endpoint_not_guessed(self):
        self.assertEqual(
            suggest_capture_endpoint(
                self.options, "192.168.173.99", ()
            ),
            (None, None)
        )

    def test_ambiguous_endpoint_not_guessed(self):
        self.options["Another endpoint"] = (
            CaptureEndpoints(
                "enp0s3", "10.0.2.16", "192.168.173.11"
            )
        )

        self.assertEqual(
            suggest_capture_endpoint(
                self.options,
                "192.168.173.11",
                (self.profile,)
            ),
            (None, None)
        )

    def test_multiple_ports_require_manual_choice(self):
        profile = EnvironmentProfile(
            "Lab", "192.168.173.11", (80, 8080)
        )

        self.assertIsNone(
            suggest_profile_port(
                profile.address, (profile,)
            )
        )


if __name__ == "__main__":
    unittest.main()
