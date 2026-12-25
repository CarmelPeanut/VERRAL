import sqlite3
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock

from agent.conversation_store import ConversationStore

from agent.conversation_workspace import (
    mark_interrupted_turn,
    restore_workspace,
    persist_workspace,
    model_context
)

from gui.app import PentesterGUI


class TestInterruptedMemory(unittest.TestCase):

    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

        self.path = Path(self.directory.name) / "memory.sqlite3"
        self.store = ConversationStore(self.path)

        self.messages = [
            {"role": "system", "content": "System instructions"},
            {"role": "user", "content": "Completed question"},
            {"role": "assistant", "content": "Completed answer"},
            {"role": "user", "content": "Interrupted question"}
        ]

    def interrupt(self):
        mark_interrupted_turn(
            self.messages, "Partial explanation."
        )
        persist_workspace(
            self.store, "Tutor", self.messages
        )

    def test_question_preserved(self):
        self.interrupt()
        self.assertEqual(
            self.store.load("Tutor")[-2]["content"],
            "Interrupted question"
        )

    def test_partial_preserved(self):
        self.interrupt()
        self.assertEqual(
            self.store.load("Tutor")[-1]["content"],
            "Partial explanation."
        )

    def test_interrupted_status(self):
        self.interrupt()

        for message in self.store.load("Tutor")[-2:]:
            self.assertEqual(
                message["status"], "interrupted"
            )

    def test_restart_restores_transcript(self):
        self.interrupt()

        reopened = ConversationStore(self.path)

        messages, output = restore_workspace(
            reopened, "Tutor", "System instructions"
        )

        self.assertEqual(messages, self.messages)
        self.assertIn("Interrupted question", output)
        self.assertIn("Partial explanation.", output)
        self.assertIn("Generation stopped by user", output)

    def test_context_excludes_interruption(self):
        self.interrupt()

        self.assertEqual(
            model_context(self.messages),
            self.messages[:3]
        )

    def test_stop_before_first_chunk(self):
        response = mark_interrupted_turn(
            self.messages, ""
        )

        self.assertEqual(
            response["content"], "No response received."
        )
        self.assertEqual(
            response["status"], "interrupted"
        )

    def test_later_conversation_preserves_interruption(self):
        self.interrupt()

        self.messages.extend([
            {"role": "user", "content": "Next question"},
            {"role": "assistant", "content": "Next answer"}
        ])

        persist_workspace(
            self.store, "Tutor", self.messages
        )

        self.assertEqual(
            len(self.store.load("Tutor")), 6
        )

    def test_workspace_isolation(self):
        self.interrupt()

        self.store.append(
            "Chat", "user", "Independent question"
        )

        self.store.clear("Tutor")

        self.assertEqual(self.store.load("Tutor"), [])
        self.assertEqual(len(self.store.load("Chat")), 1)

    def test_legacy_database_migration(self):
        path = self.path.with_name("legacy.sqlite3")

        from contextlib import closing
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("""
                CREATE TABLE messages (
                    id INTEGER PRIMARY KEY,
                    mode TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL
                )
            """)

            db.execute(
                "INSERT INTO messages(mode, role, content) "
                "VALUES (?, ?, ?)",
                ("Chat", "assistant", "Previous answer")
            )

        upgraded = ConversationStore(path)

        self.assertEqual(
            upgraded.load("Chat"),
            [
                {
                    "role": "assistant",
                    "content": "Previous answer"
                }
            ]
        )

    def test_gui_stop_saves_memory(self):
        window = SimpleNamespace(
            agent_mode="Tutor",
            chat_messages=self.messages,
            chat_output="You:\nInterrupted question\n\n",
            _chat_stream_text="Partial explanation.",
            save_memory=Mock()
        )

        PentesterGUI._apply_worker_event(
            window,
            "chat_cancelled",
            "Partial explanation."
        )

        window.save_memory.assert_called_once()

        self.assertEqual(
            window.chat_messages[-1]["status"],
            "interrupted"
        )

        self.assertIn(
            "Generation stopped by user",
            window.chat_output
        )


if __name__ == "__main__":
    unittest.main()
