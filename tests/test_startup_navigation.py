import unittest
from unittest.mock import Mock

from gui.startup_navigation import StartupNavigation


class TestStartupNavigation(unittest.TestCase):

    def setUp(self):
        self.scheduler = Mock()
        self.scheduler.after.return_value = "timer-1"

        self.ready = Mock(return_value=True)
        self.navigate = Mock()

        self.navigation = StartupNavigation(
            self.scheduler,
            self.ready,
            self.navigate
        )

    def test_five_second_delay(self):
        self.assertTrue(self.navigation.start())

        self.scheduler.after.assert_called_once_with(
            5000, self.navigation.complete
        )

    def test_only_one_timer(self):
        self.navigation.start()
        self.assertFalse(self.navigation.start())
        self.scheduler.after.assert_called_once()

    def test_automatic_navigation(self):
        self.navigation.start()
        self.navigation.complete()
        self.navigate.assert_called_once()

    def test_navigation_only_once(self):
        self.navigation.start()
        self.navigation.complete()
        self.navigation.complete()
        self.navigate.assert_called_once()

    def test_busy_prevents_navigation(self):
        self.ready.return_value = False
        self.navigation.start()
        self.navigation.complete()
        self.navigate.assert_not_called()

    def test_operator_cancellation(self):
        self.navigation.start()
        self.assertTrue(self.navigation.cancel())

        self.scheduler.after_cancel.assert_called_once_with(
            "timer-1"
        )

        self.navigation.complete()
        self.navigate.assert_not_called()

    def test_cancelled_timer_cannot_restart(self):
        self.navigation.start()
        self.navigation.cancel()
        self.assertFalse(self.navigation.start())

    def test_cancel_when_idle(self):
        self.assertFalse(self.navigation.cancel())
        self.scheduler.after_cancel.assert_not_called()


if __name__ == "__main__":
    unittest.main()
