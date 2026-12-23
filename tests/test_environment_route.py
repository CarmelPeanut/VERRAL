import unittest

from unittest.mock import patch

from config.network_environment import NetworkEnvironment

from config.environment_route import (
    validate_environment_route,
    require_environment_route
)


class TestEnvironmentRoute(unittest.TestCase):

    def setUp(self):
        self.target = "192.168.173.11"

        self.environment = NetworkEnvironment(
            "Physical LAN",
            "192.168.173.0/24",
            "enp0s3",
            "10.0.2.0/24",
            "10.0.2.2"
        )

        self.route = {
            "dst": self.target,
            "gateway": "10.0.2.2",
            "dev": "enp0s3",
            "prefsrc": "10.0.2.15"
        }

    def test_valid_routed_environment(self):
        self.assertEqual(
            validate_environment_route(
                self.environment,
                self.target,
                [self.route]
            ),
            self.route
        )

    def test_valid_direct_environment(self):
        environment = NetworkEnvironment(
            "VirtualBox Lab",
            "192.168.56.0/24",
            "enp0s8"
        )

        route = {
            "dst": "192.168.56.102",
            "dev": "enp0s8",
            "prefsrc": "192.168.56.101"
        }

        self.assertEqual(
            validate_environment_route(
                environment,
                "192.168.56.102",
                [route]
            ),
            route
        )

    def test_incorrect_interface(self):
        route = dict(self.route, dev="enp0s8")

        with self.assertRaises(PermissionError):
            validate_environment_route(
                self.environment, self.target, [route]
            )

    def test_incorrect_gateway(self):
        route = dict(self.route, gateway="10.0.2.3")

        with self.assertRaises(PermissionError):
            validate_environment_route(
                self.environment, self.target, [route]
            )

    def test_incorrect_source_network(self):
        route = dict(
            self.route, prefsrc="192.168.56.101"
        )

        with self.assertRaises(PermissionError):
            validate_environment_route(
                self.environment, self.target, [route]
            )

    def test_incorrect_destination(self):
        route = dict(self.route, dst="192.168.173.12")

        with self.assertRaises(PermissionError):
            validate_environment_route(
                self.environment, self.target, [route]
            )

    def test_ambiguous_route(self):
        with self.assertRaises(PermissionError):
            validate_environment_route(
                self.environment,
                self.target,
                [self.route, self.route]
            )

    def test_empty_route(self):
        with self.assertRaises(PermissionError):
            validate_environment_route(
                self.environment, self.target, []
            )

    def test_outside_environment(self):
        with self.assertRaises(PermissionError):
            validate_environment_route(
                self.environment,
                "192.168.56.102",
                [self.route]
            )

    @patch("config.environment_route.subprocess.run")
    def test_outside_environment_no_lookup(self, runner):
        with self.assertRaises(PermissionError):
            require_environment_route(
                self.environment, "192.168.56.102"
            )

        runner.assert_not_called()


if __name__ == "__main__":
    unittest.main()
