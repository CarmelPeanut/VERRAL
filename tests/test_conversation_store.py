import stat
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from agent.conversation_store import ConversationStore, MODES


class TestConversationStore(unittest.TestCase):

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)

        self.path = Path(directory.name) / "private" / "memory.sqlite3"
        self.store = ConversationStore(self.path)

    def test_empty_workspaces(self):
        for mode in MODES:
            self.assertEqual(self.store.load(mode), [])

    def test_append(self):
        self.store.append("Chat", "user", "Hello")

        self.assertEqual(self.store.load("Chat"), [
            {"role": "user", "content": "Hello"}
        ])

    def test_message_order(self):
        self.store.append("Chat", "user", "First")
        self.store.append("Chat", "assistant", "Second")
        self.store.append("Chat", "user", "Third")

        self.assertEqual(
            [m["content"] for m in self.store.load("Chat")],
            ["First", "Second", "Third"]
        )

    def test_workspace_isolation(self):
        for mode in MODES:
            self.store.append(mode, "user", mode)

        for mode in MODES:
            self.assertEqual(
                self.store.load(mode)[0]["content"],
                mode
            )

    def test_persistent_recovery(self):
        self.store.append("Tutor", "user", "Explain DNS")

        reopened = ConversationStore(self.path)

        self.assertEqual(
            reopened.load("Tutor"),
            self.store.load("Tutor")
        )

    def test_independent_instances(self):
        second = ConversationStore(self.path)

        self.store.append("Agent", "assistant", "Result")

        self.assertEqual(
            second.load("Agent")[0]["content"],
            "Result"
        )

    def test_replace(self):
        self.store.append("Chat", "user", "Old")

        messages = [
            {"role": "user", "content": "New"},
            {"role": "assistant", "content": "Response"}
        ]

        self.store.replace("Chat", messages)

        self.assertEqual(self.store.load("Chat"), messages)

    def test_replace_preserves_other_modes(self):
        self.store.append("Tutor", "user", "Lesson")
        self.store.replace("Chat", [
            {"role": "user", "content": "Conversation"}
        ])

        self.assertEqual(
            self.store.load("Tutor")[0]["content"],
            "Lesson"
        )

    def test_clear_only_selected_workspace(self):
        for mode in MODES:
            self.store.append(mode, "user", mode)

        self.store.clear("Agent")

        self.assertEqual(self.store.load("Agent"), [])
        self.assertEqual(len(self.store.load("Chat")), 1)
        self.assertEqual(len(self.store.load("Tutor")), 1)

    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            self.store.load("Unknown")

    def test_invalid_role(self):
        with self.assertRaises(ValueError):
            self.store.append("Chat", "system", "Invalid")

    def test_invalid_content(self):
        for content in ("", "  ", None, 123):
            with self.subTest(content=content):
                with self.assertRaises(ValueError):
                    self.store.append("Chat", "user", content)

    def test_failed_replace_preserves_history(self):
        self.store.append("Chat", "user", "Original")

        with self.assertRaises(ValueError):
            self.store.replace("Chat", [
                {"role": "user", "content": "Replacement"},
                {"role": "invalid", "content": "Invalid"}
            ])

        self.assertEqual(
            self.store.load("Chat")[0]["content"],
            "Original"
        )

    def test_unicode_and_multiline(self):
        content = "Cybersecurity\nEvidence: café ✓"

        self.store.append("Tutor", "assistant", content)

        self.assertEqual(
            self.store.load("Tutor")[0]["content"],
            content
        )

    def test_private_database_permissions(self):
        self.assertEqual(
            stat.S_IMODE(self.path.stat().st_mode),
            0o600
        )

    def test_sql_text_preserved_as_data(self):
        content = "'); DROP TABLE messages; --"

        self.store.append("Chat", "user", content)

        self.assertEqual(
            self.store.load("Chat")[0]["content"],
            content
        )

    def test_symbolic_link_rejected(self):
        target = self.path.parent / "target.txt"
        target.write_text("unchanged")

        link = self.path.parent / "linked.sqlite3"
        link.symlink_to(target)

        with self.assertRaises(OSError):
            ConversationStore(link)

        self.assertEqual(target.read_text(), "unchanged")


if __name__ == "__main__":
    unittest.main()
