import unittest

from types import SimpleNamespace
from unittest.mock import Mock

from gui.live_capture_page import LiveCapturePage


class TestLiveCaptureWorkflow(unittest.TestCase):

    def setUp(self):
        self.endpoint = object()

        self.page = SimpleNamespace(
            busy=False,
            result=None,
            port=Mock(),
            protocol=Mock(),
            duration=Mock(),
            packet_limit=Mock(),
            endpoint_menu=Mock(),
            endpoint_options={"Localhost": self.endpoint},
            launch_callback=Mock(),
            show_error=Mock(),
            set_busy=Mock()
        )

        self.page.port.get.return_value = "8000"
        self.page.protocol.get.return_value = "udp"
        self.page.duration.get.return_value = "5"
        self.page.packet_limit.get.return_value = "500"
        self.page.endpoint_menu.get.return_value = "Localhost"

    def test_direct_capture(self):
        LiveCapturePage.submit(self.page)

        self.page.launch_callback.assert_called_once_with(
            8000, "udp", 5,
            authorized=True, endpoints=self.endpoint
        )

        self.page.set_busy.assert_called_once_with(True)

    def test_missing_endpoint(self):
        self.page.endpoint_menu.get.return_value = "Invalid"

        LiveCapturePage.submit(self.page)

        self.page.launch_callback.assert_not_called()
        self.page.show_error.assert_called_once()

    def test_busy_capture(self):
        self.page.busy = True

        LiveCapturePage.submit(self.page)

        self.page.launch_callback.assert_not_called()

    def test_invalid_duration(self):
        self.page.duration.get.return_value = "invalid"

        LiveCapturePage.submit(self.page)

        self.page.launch_callback.assert_not_called()
        self.page.show_error.assert_called_once()


if __name__ == "__main__":
    unittest.main()
