import unittest

from copy import deepcopy

from config.lab_policy import (
    DEFAULT_POLICY,
    validate_lab_policy,
    serialize_lab_policy
)


class TestMultiEnvironmentPolicy(unittest.TestCase):

    def setUp(self):
        self.data = {
            "version": 2,
            "network": "192.168.56.0/24",
            "interface": "enp0s8",
            "environments": [
                {
                    "name": "Physical LAN",
                    "network": "192.168.173.0/24",
                    "interface": "enp0s3",
                    "source_network": "10.0.2.0/24",
                    "gateway": "10.0.2.2"
                }
            ]
        }

    def test_legacy_compatibility(self):
        data = serialize_lab_policy(DEFAULT_POLICY)

        self.assertEqual(data["version"], 1)
        self.assertEqual(
            validate_lab_policy(data),
            DEFAULT_POLICY
        )

    def test_multi_environment_policy(self):
        policy = validate_lab_policy(self.data)

        self.assertEqual(
            str(policy.network),
            "192.168.56.0/24"
        )

        self.assertEqual(
            policy.environments[0].mode,
            "routed"
        )

    def test_round_trip(self):
        policy = validate_lab_policy(self.data)

        self.assertEqual(
            serialize_lab_policy(policy),
            self.data
        )

    def test_overlapping_primary_network(self):
        data = deepcopy(self.data)

        data["environments"][0]["network"] = (
            "192.168.56.0/24"
        )

        with self.assertRaises(ValueError):
            validate_lab_policy(data)

    def test_duplicate_environment_name(self):
        data = deepcopy(self.data)

        second = deepcopy(data["environments"][0])
        second["network"] = "192.168.13.0/24"

        data["environments"].append(second)

        with self.assertRaises(ValueError):
            validate_lab_policy(data)

    def test_overlapping_extra_networks(self):
        data = deepcopy(self.data)

        second = deepcopy(data["environments"][0])
        second["name"] = "Second Lab"

        data["environments"].append(second)

        with self.assertRaises(ValueError):
            validate_lab_policy(data)

    def test_invalid_extra_fields(self):
        data = deepcopy(self.data)
        data["environments"][0]["unexpected"] = True

        with self.assertRaises(ValueError):
            validate_lab_policy(data)

    def test_empty_environments_rejected(self):
        data = deepcopy(self.data)
        data["environments"] = []

        with self.assertRaises(ValueError):
            validate_lab_policy(data)


if __name__ == "__main__":
    unittest.main()
