import unittest
from copy import deepcopy

from tools.packet_filters import (
    PacketFilter,
    build_filter,
    apply_packet_filter
)

from test_packet_explorer_stats import packet


class TestPacketFilters(unittest.TestCase):

    def setUp(self):
        self.packets = [
            packet(mac_source="02:00:00:00:00:01"),
            packet(
                number=2,
                source="192.0.2.20",
                length=200,
                time=5.0,
                tcp_destination_port=443
            )
        ]

    def test_empty_filter(self):
        self.assertEqual(
            apply_packet_filter(self.packets, PacketFilter()),
            self.packets
        )

    def test_exact_source(self):
        criteria = build_filter(source="192.0.2.1")
        self.assertEqual(len(apply_packet_filter(self.packets, criteria)), 1)

    def test_cidr(self):
        criteria = build_filter(source="192.0.2.0/24")
        self.assertEqual(len(apply_packet_filter(self.packets, criteria)), 2)

    def test_mac_address(self):
        criteria = build_filter(source="02:00:00:00:00:01")
        self.assertEqual(len(apply_packet_filter(self.packets, criteria)), 1)

    def test_destination(self):
        criteria = build_filter(destination="192.0.2.2")
        self.assertEqual(len(apply_packet_filter(self.packets, criteria)), 2)

    def test_port(self):
        criteria = build_filter(port="443")
        self.assertEqual(
            apply_packet_filter(self.packets, criteria)[0]["number"], 2
        )

    def test_length_range(self):
        criteria = build_filter(min_length="150", max_length="250")
        self.assertEqual(len(apply_packet_filter(self.packets, criteria)), 1)

    def test_time_range(self):
        criteria = build_filter(start_time="0", end_time="1")
        self.assertEqual(len(apply_packet_filter(self.packets, criteria)), 1)

    def test_combined_filters(self):
        criteria = build_filter(source="192.0.2.20", port="443")
        self.assertEqual(len(apply_packet_filter(self.packets, criteria)), 1)

    def test_invalid_ip(self):
        with self.assertRaises(ValueError):
            build_filter(source="not-an-address")

    def test_invalid_port(self):
        with self.assertRaises(ValueError):
            build_filter(port="65536")

    def test_invalid_length_order(self):
        with self.assertRaises(ValueError):
            build_filter(min_length="200", max_length="100")

    def test_invalid_time_order(self):
        with self.assertRaises(ValueError):
            build_filter(start_time="5", end_time="1")

    def test_nonfinite_time(self):
        with self.assertRaises(ValueError):
            build_filter(start_time="nan")

    def test_zero_port_is_active(self):
        self.assertTrue(build_filter(port="0").active)

    def test_evidence_unchanged(self):
        original = deepcopy(self.packets)
        apply_packet_filter(self.packets, build_filter(port="8000"))
        self.assertEqual(self.packets, original)


if __name__ == "__main__":
    unittest.main()
