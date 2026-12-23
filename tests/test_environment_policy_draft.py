import unittest

from config.environment_policy_draft import build_policy_draft
from config.lab_policy import validate_lab_policy
from config.network_environment import NetworkEnvironment


class TestEnvironmentPolicyDraft(unittest.TestCase):

    def setUp(self):
        self.wifi = NetworkEnvironment(
            "Physical LAN",
            "192.168.173.0/24",
            "enp0s3",
            "10.0.2.0/24",
            "10.0.2.2"
        )

    def test_legacy_policy_supported(self):
        data = build_policy_draft(
            "192.168.56.0/24",
            "enp0s8"
        )

        self.assertEqual(data["version"], 1)

    def test_additional_network_preserved(self):
        data = build_policy_draft(
            "192.168.56.0/24",
            "enp0s8",
            (self.wifi,)
        )

        policy = validate_lab_policy(data)

        self.assertEqual(data["version"], 2)
        self.assertEqual(
            policy.environments, (self.wifi,)
        )

    def test_overlapping_network_rejected(self):
        with self.assertRaises(ValueError):
            build_policy_draft(
                "192.168.173.0/24",
                "enp0s8",
                (self.wifi,)
            )

    def test_multiple_networks_supported(self):
        second = NetworkEnvironment(
            "Second Lab",
            "192.168.13.0/24",
            "enp0s3",
            "10.0.2.0/24",
            "10.0.2.2"
        )

        data = build_policy_draft(
            "192.168.56.0/24",
            "enp0s8",
            (self.wifi, second)
        )

        self.assertEqual(
            len(data["environments"]), 2
        )


if __name__ == "__main__":
    unittest.main()
