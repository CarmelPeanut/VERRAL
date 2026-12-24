import json
import stat
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from agent.conversation_store import ConversationStore
from agent.conversation_export import export_conversation


class TestConversationExport(unittest.TestCase):

    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

        self.root = Path(self.directory.name)
        self.store = ConversationStore(
            self.root / "memory.sqlite3"
        )

        self.destination = self.root / "conversation.json"

        self.store.append(
            "Chat", "user", "Chat question"
        )

        self.store.replace("Tutor", [
            {
                "role": "user",
                "content": "Tutor question",
                "status": "interrupted"
            },
            {
                "role": "assistant",
                "content": "Partial explanation",
                "status": "interrupted"
            }
        ])

    def export(self):
        return export_conversation(
            self.store, "Tutor", self.destination
        )

    def test_export_created(self):
        self.assertEqual(
            self.export(), self.destination
        )
        self.assertTrue(self.destination.is_file())

    def test_workspace_metadata(self):
        self.export()

        data = json.loads(self.destination.read_text())

        self.assertEqual(data["workspace"], "Tutor")
        self.assertEqual(data["application"], "VERRAL")

    def test_independent_export(self):
        self.export()

        content = self.destination.read_text()

        self.assertIn("Tutor question", content)
        self.assertNotIn("Chat question", content)

    def test_interruption_preserved(self):
        self.export()

        data = json.loads(self.destination.read_text())

        self.assertEqual(
            data["messages"][-1]["status"],
            "interrupted"
        )

    def test_private_permissions(self):
        self.export()

        permissions = stat.S_IMODE(
            self.destination.stat().st_mode
        )

        self.assertEqual(permissions, 0o600)

    def test_existing_file_preserved(self):
        self.destination.write_text("Original contents")

        with self.assertRaises(FileExistsError):
            self.export()

        self.assertEqual(
            self.destination.read_text(),
            "Original contents"
        )

    def test_symlink_rejected(self):
        original = self.root / "original.txt"
        original.write_text("Original")

        self.destination.symlink_to(original)

        with self.assertRaises(FileExistsError):
            self.export()

        self.assertEqual(original.read_text(), "Original")

    def test_empty_workspace_rejected(self):
        with self.assertRaises(ValueError):
            export_conversation(
                self.store, "Agent", self.destination
            )

        self.assertFalse(self.destination.exists())

    def test_invalid_workspace_rejected(self):
        with self.assertRaises(ValueError):
            export_conversation(
                self.store, "Unknown", self.destination
            )

    def test_original_memory_preserved(self):
        original = self.store.load("Tutor")

        self.export()

        self.assertEqual(
            self.store.load("Tutor"), original
        )


if __name__ == "__main__":
    unittest.main()
