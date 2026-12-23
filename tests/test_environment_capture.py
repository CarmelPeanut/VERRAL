import unittest

from unittest.mock import patch

from config.lab_policy import validate_lab_policy

from tools.capture_endpoints import (
    CaptureEndpoints,
    validate_capture_endpoints
)

from tools.capture_options import build_capture_options


class TestEnvironmentCapture(unittest.TestCase):

    def setUp(self):
        self.policy = validate_lab_policy({
            "version": 2,
            "network": "192.168.56.0/24",
            "interface": "enp0s8",
            "environments": [{
                "name": "Physical LAN",
                "network": "192.168.173.0/24",
                "interface": "enp0s3",
                "source_network": "10.0.2.0/24",
                "gateway": "10.0.2.2"
            }]
        })

        self.inventory = (
            ("lo", "127.0.0.1"),
            ("enp0s3", "10.0.2.15"),
            ("enp0s8", "192.168.56.101")
        )

        self.authorized = {
            "127.0.0.1",
            "192.168.173.11"
        }

        route = patch(
            "tools.capture_endpoints.require_environment_route",
            return_value={
                "dst": "192.168.173.11",
                "dev": "enp0s3",
                "gateway": "10.0.2.2",
                "prefsrc": "10.0.2.15"
            }
        )

        self.route = route.start()
        self.addCleanup(route.stop)

    def validate(self, interface, local, peer):
        return validate_capture_endpoints(
            interface,
            local,
            peer,
            inventory=self.inventory,
            policy=self.policy,
            authorization=lambda ip: ip in self.authorized
        )

    def test_wifi_capture_endpoints(self):
        result = self.validate(
            "enp0s3", "10.0.2.15", "192.168.173.11"
        )

        self.assertEqual(
            result,
            CaptureEndpoints(
                "enp0s3",
                "10.0.2.15",
                "192.168.173.11"
            )
        )

    def test_unauthorized_peer_blocked(self):
        self.authorized.remove("192.168.173.11")

        with self.assertRaises(PermissionError):
            self.validate(
                "enp0s3", "10.0.2.15", "192.168.173.11"
            )

        self.route.assert_not_called()

    def test_wrong_interface_blocked(self):
        with self.assertRaises(PermissionError):
            self.validate(
                "enp0s8",
                "192.168.56.101",
                "192.168.173.11"
            )

    def test_nonlocal_source_blocked(self):
        with self.assertRaises(PermissionError):
            self.validate(
                "enp0s3", "10.0.2.99", "192.168.173.11"
            )

    def test_route_source_mismatch_blocked(self):
        self.route.return_value["prefsrc"] = "10.0.2.16"

        with self.assertRaises(PermissionError):
            self.validate(
                "enp0s3", "10.0.2.15", "192.168.173.11"
            )

    def test_unavailable_route_blocked(self):
        self.route.side_effect = PermissionError(
            "Route unavailable"
        )

        with self.assertRaises(PermissionError):
            self.validate(
                "enp0s3", "10.0.2.15", "192.168.173.11"
            )

    def test_automatic_wifi_capture_option(self):
        registry = {
            "targets": [
                {
                    "address": ip,
                    "enabled": True
                }
                for ip in self.authorized
            ]
        }

        result = build_capture_options(
            self.inventory,
            self.policy,
            registry
        )

        self.assertIn(
            "enp0s3 | 10.0.2.15 <-> 192.168.173.11",
            result
        )

    def test_disabled_peer_not_displayed(self):
        registry = {
            "targets": [
                {
                    "address": "192.168.173.11",
                    "enabled": False
                }
            ]
        }

        result = build_capture_options(
            self.inventory,
            self.policy,
            registry
        )

        self.assertEqual(result, {})


if __name__ == "__main__":
    unittest.main()
