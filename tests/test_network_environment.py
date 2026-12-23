import unittest

from config.network_environment import NetworkEnvironment


class TestNetworkEnvironment(unittest.TestCase):

    def test_direct_environment(self):
        environment = NetworkEnvironment(
            "VirtualBox Lab",
            "192.168.56.0/24",
            "enp0s8"
        )

        self.assertEqual(environment.mode, "direct")
        self.assertIsNone(environment.gateway)

    def test_routed_environment(self):
        environment = NetworkEnvironment(
            "Physical LAN",
            "192.168.173.0/24",
            "enp0s3",
            "10.0.2.0/24",
            "10.0.2.2"
        )

        self.assertEqual(environment.mode, "routed")
        self.assertEqual(environment.gateway, "10.0.2.2")

    def test_public_network_rejected(self):
        with self.assertRaises(ValueError):
            NetworkEnvironment(
                "Invalid", "8.8.8.0/24", "enp0s3"
            )

    def test_invalid_interface_rejected(self):
        with self.assertRaises(ValueError):
            NetworkEnvironment(
                "Invalid", "192.168.56.0/24", "any"
            )

    def test_missing_source_network(self):
        with self.assertRaises(ValueError):
            NetworkEnvironment(
                "Invalid",
                "192.168.173.0/24",
                "enp0s3",
                gateway="10.0.2.2"
            )

    def test_gateway_outside_source_network(self):
        with self.assertRaises(ValueError):
            NetworkEnvironment(
                "Invalid",
                "192.168.173.0/24",
                "enp0s3",
                "10.0.2.0/24",
                "10.0.3.2"
            )

    def test_overlapping_networks_rejected(self):
        with self.assertRaises(ValueError):
            NetworkEnvironment(
                "Invalid",
                "192.168.173.0/24",
                "enp0s3",
                "192.168.173.0/24",
                "192.168.173.1"
            )

    def test_source_network_without_gateway(self):
        with self.assertRaises(ValueError):
            NetworkEnvironment(
                "Invalid",
                "192.168.173.0/24",
                "enp0s3",
                "10.0.2.0/24"
            )


if __name__ == "__main__":
    unittest.main()
