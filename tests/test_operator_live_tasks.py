import unittest

from agent.operator_tasks import (
    LiveCaptureRequest,
    parse_live_capture_request
)


class TestOperatorLiveTasks(unittest.TestCase):

    def test_udp_capture(self):
        self.assertEqual(
            parse_live_capture_request(
                "Capture UDP traffic on port 8080 for 5 seconds"
            ),
            LiveCaptureRequest("udp", 8080, 5, 500)
        )

    def test_tcp_capture(self):
        self.assertEqual(
            parse_live_capture_request(
                "Please capture TCP port 443 for 30 seconds."
            ),
            LiveCaptureRequest("tcp", 443, 30, 500)
        )

    def test_custom_packet_limit(self):
        self.assertEqual(
            parse_live_capture_request(
                "Capture UDP traffic on port 53 "
                "for 10 seconds up to 1000 packets"
            ),
            LiveCaptureRequest("udp", 53, 10, 1000)
        )

    def test_unrelated_instruction(self):
        self.assertIsNone(
            parse_live_capture_request(
                "Analyze selected capture"
            )
        )

    def test_invalid_requests(self):
        commands = [
            "capture all traffic",
            "capture UDP port 0 for 5 seconds",
            "capture UDP port 65536 for 5 seconds",
            "capture TCP port 443 for 0 seconds",
            "capture TCP port 443 for 121 seconds",
            "capture ICMP port 80 for 5 seconds",
            "capture UDP port 53 for 5 seconds up to 2001 packets",
            "capture UDP port 53 for 5 seconds; whoami",
            "capture UDP port 53\nfor 5 seconds"
        ]

        for command in commands:
            with self.subTest(command=command):
                with self.assertRaises(ValueError):
                    parse_live_capture_request(command)


if __name__ == "__main__":
    unittest.main()
