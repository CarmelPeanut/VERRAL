import unittest

from config.app_info import (
    APP_NAME,
    VERSION,
    CREATOR,
    application_title,
    application_info,
    about_text
)


class TestApplicationInfo(unittest.TestCase):

    def test_application_name(self):
        self.assertTrue(APP_NAME)

    def test_version(self):
        self.assertEqual(VERSION, "1.2.1")

    def test_creator(self):
        self.assertEqual(CREATOR, "Chris Connell")

    def test_title_name(self):
        self.assertIn(APP_NAME, application_title())

    def test_title_version(self):
        self.assertIn(VERSION, application_title())

    def test_metadata(self):
        self.assertEqual(application_info()["creator"], CREATOR)
        self.assertEqual(application_info()["version"], VERSION)

    def test_independent_metadata(self):
        first = application_info()
        first["version"] = "modified"
        self.assertEqual(application_info()["version"], VERSION)

    def test_about_information(self):
        self.assertIn(APP_NAME, about_text())
        self.assertIn(VERSION, about_text())
        self.assertIn(CREATOR, about_text())


if __name__ == "__main__":
    unittest.main()
