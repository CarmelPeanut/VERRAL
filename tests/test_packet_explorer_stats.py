import unittest

from copy import deepcopy

from tools.packet_explorer_stats import (
    summarize_packets,
    endpoint_label
)


def packet(**changes):
    record = {
        "number": 1,
        "time": 0.0,
        "length": 100,
        "protocols": ["eth", "ip", "tcp"],
        "source": "192.0.2.1",
        "destination": "192.0.2.2",
        "mac_source": None,
        "mac_destination": None,
        "tcp_source_port": 40000,
        "tcp_destination_port": 8000,
        "udp_source_port": None,
        "udp_destination_port": None
    }

    record.update(changes)
    return record


class TestPacketExplorerStats(unittest.TestCase):

    def test_empty_selection(self):
        result = summarize_packets([])
        self.assertEqual(result["packet_count"], 0)
        self.assertEqual(result["timeline"], [])

    def test_packet_count_and_bytes(self):
        result = summarize_packets([packet(), packet(length=200)])
        self.assertEqual(result["packet_count"], 2)
        self.assertEqual(result["total_bytes"], 300)

    def test_protocol_layers(self):
        result = summarize_packets([
            packet(protocols=["eth", "ip", "ip", "tcp"])
        ])
        self.assertEqual(result["protocols"]["ip"], 1)

    def test_endpoints(self):
        result = summarize_packets([packet(), packet()])
        self.assertEqual(result["endpoints"]["192.0.2.1"], 2)
        self.assertEqual(result["endpoints"]["192.0.2.2"], 2)

    def test_reverse_conversation(self):
        reverse = packet(
            source="192.0.2.2",
            destination="192.0.2.1",
            tcp_source_port=8000,
            tcp_destination_port=40000
        )

        result = summarize_packets([packet(), reverse])
        self.assertEqual(len(result["conversations"]), 1)

        conversation = result["conversations"][0]
        self.assertEqual(conversation["packets"], 2)
        self.assertEqual(conversation["a_to_b"], 1)
        self.assertEqual(conversation["b_to_a"], 1)

    def test_separate_conversations(self):
        result = summarize_packets([
            packet(),
            packet(tcp_destination_port=8001)
        ])
        self.assertEqual(len(result["conversations"]), 2)

    def test_ipv6_endpoint(self):
        self.assertEqual(
            endpoint_label("2001:db8::1", 443),
            "[2001:db8::1]:443"
        )

    def test_timeline_counts(self):
        result = summarize_packets([
            packet(time=0),
            packet(time=1),
            packet(time=100)
        ])

        self.assertEqual(
            sum(item["packets"] for item in result["timeline"]),
            3
        )
        self.assertLessEqual(len(result["timeline"]), 20)

    def test_evidence_unchanged(self):
        packets = [packet(), packet()]
        original = deepcopy(packets)

        summarize_packets(packets)

        self.assertEqual(packets, original)


if __name__ == "__main__":
    unittest.main()
