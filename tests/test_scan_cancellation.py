import subprocess
import sys
import unittest

from threading import Event, Timer
from unittest.mock import patch

from tools.scan_cancellation import (
    ScanCancellation,
    ScanCancelled,
    run_cancellable
)


class TestScanCancellation(unittest.TestCase):

    def test_single_request(self):
        control = ScanCancellation()

        self.assertTrue(control.can_cancel)
        self.assertTrue(control.request())
        self.assertFalse(control.request())

        with self.assertRaises(ScanCancelled):
            control.checkpoint()

    def test_cancel_before_report(self):
        control = ScanCancellation()
        control.request()

        with self.assertRaises(ScanCancelled):
            control.seal()

    def test_report_commit_protected(self):
        control = ScanCancellation()
        control.seal()

        self.assertFalse(control.can_cancel)
        self.assertFalse(control.request())

    def test_cancel_before_launch(self):
        event = Event()
        event.set()

        with patch("tools.scan_cancellation.subprocess.Popen") as process:
            with self.assertRaises(ScanCancelled):
                run_cancellable(["synthetic"], 5, event)

            process.assert_not_called()

    def test_normal_process(self):
        result = run_cancellable(
            [sys.executable, "-c", "print('test')"],
            5,
            Event()
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "test")

    def test_active_process_cancelled(self):
        event = Event()
        timer = Timer(0.2, event.set)

        timer.start()

        try:
            with self.assertRaises(ScanCancelled):
                run_cancellable(
                    [sys.executable, "-c", "import time; time.sleep(10)"],
                    5,
                    event
                )
        finally:
            timer.cancel()
            timer.join()

    def test_process_timeout(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            run_cancellable(
                [sys.executable, "-c", "import time; time.sleep(10)"],
                0.2,
                Event()
            )


if __name__ == "__main__":
    unittest.main()
