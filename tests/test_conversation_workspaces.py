import sqlite3
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace, MethodType
from unittest.mock import Mock, patch

from gui import app

from agent.conversation_store import ConversationStore
from agent.conversation_workspace import restore_workspace


class TestConversationWorkspaces(unittest.TestCase):

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)

        self.root = Path(directory.name)
        self.store = ConversationStore(
            self.root / "conversations.sqlite3"
        )

        self.window = SimpleNamespace(
            agent_mode="Chat",
            chat_busy=False,
            scanning=False,
            current_page="AI Chat",
            chat_entry=Mock(),
            mode_selector=Mock(),
            refresh_chat=Mock(),
            _conversation_store=self.store,
            _conversation_memory_ready=True
        )

        self.window.chat_entry.get.return_value = ""

        for name in (
            "load_memory",
            "save_memory",
            "delete_memory",
            "change_mode"
        ):
            setattr(
                self.window,
                name,
                MethodType(
                    getattr(app.PentesterGUI, name),
                    self.window
                )
            )

        guard = patch.object(
            app, "protected_flags",
            return_value=(False, False)
        )

        self.addCleanup(guard.stop)
        guard.start()

        self.assertTrue(self.window.load_memory())

    def add_turn(self, question, answer):
        self.window.chat_messages.extend([
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer}
        ])

        self.assertTrue(self.window.save_memory())

    def test_chat_persistence(self):
        self.add_turn("Hello", "Welcome")
        self.window.load_memory()

        self.assertIn("Hello", self.window.chat_output)
        self.assertIn("Welcome", self.window.chat_output)

    def test_tutor_is_independent(self):
        self.add_turn("Private Chat", "Chat response")
        self.window.change_mode("Tutor")

        self.assertEqual(self.window.agent_mode, "Tutor")
        self.assertEqual(len(self.window.chat_messages), 1)
        self.assertEqual(self.window.chat_output, "")

    def test_agent_is_independent(self):
        self.add_turn("Chat question", "Chat answer")
        self.window.change_mode("Agent")

        self.assertEqual(self.window.agent_mode, "Agent")
        self.assertEqual(len(self.window.chat_messages), 1)

    def test_three_way_restoration(self):
        self.add_turn("Chat question", "Chat answer")

        self.window.change_mode("Agent")
        self.add_turn("Agent question", "Agent answer")

        self.window.change_mode("Tutor")
        self.add_turn("Tutor question", "Tutor answer")

        for mode in ("Chat", "Agent", "Tutor"):
            self.window.change_mode(mode)

            self.assertIn(
                mode + " question",
                self.window.chat_output
            )

            self.assertEqual(len(self.window.chat_messages), 3)

    def test_independent_clear(self):
        self.add_turn("Chat", "Response")

        self.window.change_mode("Tutor")
        self.add_turn("Lesson", "Explanation")

        self.assertTrue(self.window.delete_memory())

        self.assertEqual(self.store.load("Tutor"), [])
        self.assertEqual(len(self.store.load("Chat")), 2)

    def test_draft_restoration(self):
        self.window.chat_entry.get.return_value = "Chat draft"
        self.window.change_mode("Tutor")

        self.window.chat_entry.get.return_value = "Tutor draft"
        self.window.change_mode("Chat")

        self.window.chat_entry.insert.assert_called_with(
            0, "Chat draft"
        )

        self.assertEqual(
            self.window._conversation_drafts["Tutor"],
            "Tutor draft"
        )

    def test_busy_mode_switch_rejected(self):
        self.window.chat_busy = True
        self.window.change_mode("Tutor")

        self.assertEqual(self.window.agent_mode, "Chat")
        self.window.mode_selector.set.assert_called_with("Chat")

    def test_invalid_mode_rejected(self):
        self.window.change_mode("Unknown")
        self.assertEqual(self.window.agent_mode, "Chat")

    def test_storage_failure_preserves_mode(self):
        with patch.object(
            self.store, "replace",
            side_effect=sqlite3.OperationalError("test")
        ), patch.object(app.messagebox, "showerror"):
            self.window.change_mode("Tutor")

        self.assertEqual(self.window.agent_mode, "Chat")

    def test_loading_failure_preserves_history(self):
        self.add_turn("Original", "Answer")

        with patch.object(
            self.store, "load",
            side_effect=sqlite3.OperationalError("test")
        ), patch.object(app.messagebox, "showerror"):
            self.window.change_mode("Tutor")

        self.assertEqual(self.window.agent_mode, "Chat")
        self.assertEqual(
            self.window.chat_messages[-1]["content"],
            "Answer"
        )

    def test_system_prompt_not_persisted(self):
        self.add_turn("Question", "Answer")

        self.assertEqual(
            [m["role"] for m in self.store.load("Chat")],
            ["user", "assistant"]
        )

    def test_mode_specific_labels(self):
        for mode in ("Agent", "Tutor"):
            self.store.append(mode, "assistant", "Response")

            _, output = restore_workspace(
                self.store, mode, "System prompt"
            )

            self.assertIn(f"{mode}:\nResponse", output)

    def test_legacy_memory_preserved(self):
        legacy = self.root / "legacy.json"
        original = '{"messages":[{"role":"user","content":"Old"}]}'

        legacy.write_text(original)

        self.window._conversation_store = None

        with patch.object(app, "MEMORY_FILE", legacy):
            self.assertTrue(self.window.load_memory())
            self.assertTrue(self.window.delete_memory())

        self.assertEqual(legacy.read_text(), original)

    def test_unavailable_memory_not_overwritten(self):
        self.add_turn("Original", "Answer")
        self.window._conversation_memory_ready = False

        with patch.object(app.messagebox, "showerror"):
            self.assertFalse(self.window.save_memory())

        self.assertEqual(len(self.store.load("Chat")), 2)


if __name__ == "__main__":
    unittest.main()
