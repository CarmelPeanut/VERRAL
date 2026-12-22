import unittest

from gui.guided_content import get_topics
from gui.guided_practice import (
    get_exercise,
    evaluate_answer
)


class TestGuidedPractice(unittest.TestCase):

    def test_all_topics_have_exercises(self):
        for topic in get_topics():
            self.assertTrue(get_exercise(topic).question)

    def test_correct_answers(self):
        for topic in get_topics():
            exercise = get_exercise(topic)
            correct, explanation = evaluate_answer(
                topic, exercise.correct_index
            )
            self.assertTrue(correct)
            self.assertTrue(explanation)

    def test_incorrect_answers(self):
        for topic in get_topics():
            exercise = get_exercise(topic)

            for index in range(len(exercise.choices)):
                if index != exercise.correct_index:
                    correct, _ = evaluate_answer(topic, index)
                    self.assertFalse(correct)

    def test_invalid_answers(self):
        for index in (-1, 100, True, None, "1"):
            with self.subTest(index=index):
                with self.assertRaises(ValueError):
                    evaluate_answer("red", index)

    def test_unknown_topic(self):
        with self.assertRaises(KeyError):
            get_exercise("unknown")


if __name__ == "__main__":
    unittest.main()
