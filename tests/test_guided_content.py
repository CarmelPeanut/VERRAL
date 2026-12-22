import unittest

from dataclasses import FrozenInstanceError

from gui.guided_content import (
    LESSONS,
    get_lesson,
    get_topics
)


class TestGuidedContent(unittest.TestCase):

    def test_lesson_count(self):
        self.assertEqual(len(LESSONS), 4)

    def test_topic_order(self):
        self.assertEqual(
            get_topics(),
            ("red", "blue", "purple", "review")
        )

    def test_all_topics_accessible(self):
        for topic in get_topics():
            self.assertIs(get_lesson(topic), LESSONS[topic])

    def test_content_complete(self):
        for lesson in LESSONS.values():
            for field in vars(lesson).values():
                self.assertIsInstance(field, str)
                self.assertTrue(field.strip())

    def test_unknown_topic(self):
        with self.assertRaises(KeyError):
            get_lesson("unknown")

    def test_lesson_immutable(self):
        with self.assertRaises(FrozenInstanceError):
            get_lesson("red").title = "Changed"

    def test_evidence_distinction(self):
        self.assertIn(
            "not proof",
            get_lesson("red").takeaway
        )

    def test_reporting_uncertainty(self):
        self.assertIn(
            "uncertainties",
            get_lesson("review").takeaway
        )


if __name__ == "__main__":
    unittest.main()
