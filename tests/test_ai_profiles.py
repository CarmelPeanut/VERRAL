import unittest

from dataclasses import FrozenInstanceError

from config.ai_profiles import (
    PROFILES,
    get_profile,
    recommended_generation_settings
)


class TestAIProfiles(unittest.TestCase):

    def test_profile_count(self):
        self.assertEqual(len(PROFILES), 3)

    def test_lightweight_context(self):
        self.assertEqual(
            get_profile("lightweight").context_window, 4096
        )

    def test_balanced_default_generation(self):
        self.assertEqual(
            recommended_generation_settings("balanced"),
            {
                "chat_token_limit": 512,
                "assessment_token_limit": 1024,
                "tool_selection_token_limit": 64
            }
        )

    def test_performance_context(self):
        self.assertEqual(
            get_profile("performance").context_window,
            16384
        )

    def test_profile_scaling(self):
        self.assertLess(
            get_profile("lightweight").history_characters,
            get_profile("balanced").history_characters
        )

        self.assertLess(
            get_profile("balanced").history_characters,
            get_profile("performance").history_characters
        )

    def test_invalid_profile(self):
        with self.assertRaises(ValueError):
            get_profile("unknown")

    def test_profiles_immutable(self):
        with self.assertRaises(FrozenInstanceError):
            get_profile("balanced").context_window = 1

    def test_recommendations_independent(self):
        settings = recommended_generation_settings("lightweight")
        settings["chat_token_limit"] = 1

        self.assertEqual(
            recommended_generation_settings(
                "lightweight"
            )["chat_token_limit"],
            256
        )


if __name__ == "__main__":
    unittest.main()
