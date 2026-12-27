import unittest

from agent.operator_tasks import ScanRequest, parse_scan_request


class TestOperatorTasks(unittest.TestCase):

    def test_address_and_port(self):
        self.assertEqual(
            parse_scan_request("Scan 192.168.56.101:4343"),
            ScanRequest("192.168.56.101", 4343)
        )

    def test_report_instruction(self):
        self.assertEqual(
            parse_scan_request(
                "Scan 127.0.0.1:8000 and generate a report"
            ),
            ScanRequest("127.0.0.1", 8000)
        )

    def test_natural_language(self):
        self.assertEqual(
            parse_scan_request(
                "Please scan 127.0.0.1 on port 443."
            ),
            ScanRequest("127.0.0.1", 443)
        )

    def test_existing_commands(self):
        self.assertIsNone(
            parse_scan_request("scan selected target")
        )

    def test_educational_question(self):
        self.assertIsNone(
            parse_scan_request("How does Nmap scan ports?")
        )

    def test_negated_instruction(self):
        self.assertIsNone(
            parse_scan_request("Do not scan 127.0.0.1:443")
        )

    def test_invalid_requests(self):
        for message in (
            "scan 999.0.0.1:443",
            "scan 127.0.0.1:0",
            "scan 127.0.0.1:65536",
            "scan 127.0.0.1",
            "scan 127.0.0.1:1-65535",
            "scan 192.168.56.0/24:443",
            "scan 127.0.0.1:443 --script",
            "scan 127.0.0.1:443; whoami",
            "scan 127.0.0.1:443 and 127.0.0.2:443",
        ):
            with self.subTest(message=message):
                with self.assertRaises(ValueError):
                    parse_scan_request(message)

    def test_port_boundaries(self):
        for port in (1, 65535):
            self.assertEqual(
                parse_scan_request(f"scan 127.0.0.1:{port}"),
                ScanRequest("127.0.0.1", port)
            )


if __name__ == "__main__":
    unittest.main()
