import hashlib
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch, Mock

from tools.packet_explorer import (
    parse_explorer_rows,
    explore_capture,
    available_protocols,
    filter_packets
)


ROW = "\t".join([
    "1", "0.125", "64", "eth:ip:tcp",
    "02:00:00:00:00:01", "02:00:00:00:00:02",
    "192.0.2.1", "192.0.2.2", "", "",
    "40000", "8000", "", ""
])


class TestPacketExplorer(unittest.TestCase):

    def test_packet_number(self):
        self.assertEqual(parse_explorer_rows(ROW)[0]["number"], 1)

    def test_timestamp(self):
        self.assertEqual(parse_explorer_rows(ROW)[0]["time"], 0.125)

    def test_addresses(self):
        packet = parse_explorer_rows(ROW)[0]
        self.assertEqual(packet["source"], "192.0.2.1")
        self.assertEqual(packet["destination"], "192.0.2.2")

    def test_ports(self):
        self.assertEqual(
            parse_explorer_rows(ROW)[0]["tcp_destination_port"],
            8000
        )

    def test_protocols(self):
        self.assertEqual(
            available_protocols(parse_explorer_rows(ROW)),
            ["eth", "ip", "tcp"]
        )

    def test_protocol_filter(self):
        packets = parse_explorer_rows(ROW)
        self.assertEqual(filter_packets(packets, protocol="TCP"), packets)
        self.assertEqual(filter_packets(packets, protocol="UDP"), [])

    def test_search_filter(self):
        packets = parse_explorer_rows(ROW)
        self.assertEqual(filter_packets(packets, query="192.0.2.1"), packets)
        self.assertEqual(filter_packets(packets, query="not-found"), [])

    def test_invalid_timestamp(self):
        with self.assertRaises(ValueError):
            parse_explorer_rows(ROW.replace("0.125", "nan"))

    def test_invalid_output(self):
        with self.assertRaises(ValueError):
            parse_explorer_rows("invalid")

    def test_missing_permission(self):
        with self.assertRaises(PermissionError):
            explore_capture("example.pcap")

    def test_invalid_capture(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.pcap"
            path.write_bytes(b"invalid")

            with self.assertRaises(ValueError):
                explore_capture(path, authorized=True)

    def test_offline_analysis(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "test.pcap"
            content = bytes.fromhex("d4c3b2a1") + b"test"
            path.write_bytes(content)

            with patch(
                "tools.packet_explorer.shutil.which",
                return_value="/usr/bin/tshark"
            ), patch(
                "tools.packet_explorer.subprocess.run",
                return_value=Mock(returncode=0, stdout=ROW)
            ) as process:

                result = explore_capture(path, authorized=True)

                self.assertEqual(result["packet_count"], 1)
                self.assertEqual(
                    result["capture_sha256"],
                    hashlib.sha256(content).hexdigest()
                )

                command = process.call_args.args[0]
                self.assertIn("-r", command)
                self.assertIn("-n", command)
                self.assertNotIn("-i", command)
                self.assertEqual(path.read_bytes(), content)


if __name__ == "__main__":
    unittest.main()
