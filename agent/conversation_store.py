"""Local, independent conversation storage for VERRAL AI workspaces."""

import os
import sqlite3
import stat

from contextlib import closing
from pathlib import Path


MODES = ("Chat", "Agent", "Tutor")
ROLES = ("user", "assistant")
STATUSES = ("complete", "interrupted")

LOCAL_EVIDENCE_PLACEHOLDER = (
    "[Raw packet evidence retained locally in VERRAL Workspace.]"
)


class ConversationStore:

    def __init__(self, filename):
        self.path = Path(filename)

        self.path.parent.mkdir(
            mode=0o700,
            parents=True,
            exist_ok=True
        )

        fd = os.open(
            self.path,
            os.O_CREAT | os.O_RDWR |
            os.O_NOFOLLOW | os.O_NONBLOCK,
            0o600
        )

        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ValueError(
                    "Conversation database must be a regular file"
                )

            os.fchmod(fd, 0o600)
        finally:
            os.close(fd)

        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY,
                    mode TEXT NOT NULL
                        CHECK(mode IN ('Chat', 'Agent', 'Tutor')),
                    role TEXT NOT NULL
                        CHECK(role IN ('user', 'assistant')),
                    content TEXT NOT NULL
                )
            """)

            columns = {
                row[1] for row in
                db.execute("PRAGMA table_info(messages)")
            }

            if "status" not in columns:
                db.execute("""
                    ALTER TABLE messages
                    ADD COLUMN status TEXT NOT NULL
                    DEFAULT 'complete'
                    CHECK(status IN ('complete', 'interrupted'))
                """)

            if "local_evidence" not in columns:
                db.execute("""
                    ALTER TABLE messages
                    ADD COLUMN local_evidence TEXT DEFAULT NULL
                """)

            db.execute("""
                CREATE INDEX IF NOT EXISTS messages_mode_id
                ON messages(mode, id)
            """)

    def connect(self):
        return sqlite3.connect(
            str(self.path),
            timeout=5
        )

    @staticmethod
    def validate_mode(mode):
        if mode not in MODES:
            raise ValueError("Unknown AI workspace")

    @staticmethod
    def validate_message(role, content):
        if role not in ROLES:
            raise ValueError("Invalid conversation role")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Conversation content is required")

    def append(self, mode, role, content):
        self.validate_mode(mode)
        self.validate_message(role, content)

        with closing(self.connect()) as db, db:
            db.execute("""
                INSERT INTO messages(mode, role, content)
                VALUES (?, ?, ?)
            """, (mode, role, content))

    def load(self, mode):
        self.validate_mode(mode)

        with closing(self.connect()) as db:
            rows = db.execute("""
                SELECT role, content, status, local_evidence
                FROM messages
                WHERE mode = ?
                ORDER BY id
            """, (mode,)).fetchall()

        return [
            {
                "role": role,
                "content": (
                    local_evidence if local_evidence is not None
                    else content
                ),
                **(
                    {"local_only": True}
                    if local_evidence is not None else {}
                ),
                **(
                    {"status": status}
                    if status != "complete" else {}
                )
            }
            for role, content, status, local_evidence in rows
        ]

    def replace(self, mode, messages):
        """Atomically replace only one workspace's history."""

        self.validate_mode(mode)

        rows = []

        for message in messages:
            role = message["role"]
            content = message["content"]

            self.validate_message(role, content)

            status = message.get("status", "complete")

            if status not in STATUSES:
                raise ValueError("Invalid conversation status")

            local_only = message.get("local_only", False)

            if type(local_only) is not bool:
                raise ValueError("Invalid local evidence flag")

            if local_only and role != "assistant":
                raise ValueError("Local evidence requires an assistant record")

            rows.append((
                mode,
                role,
                LOCAL_EVIDENCE_PLACEHOLDER if local_only else content,
                status,
                content if local_only else None
            ))

        with closing(self.connect()) as db, db:
            db.execute(
                "DELETE FROM messages WHERE mode = ?",
                (mode,)
            )

            db.executemany("""
                INSERT INTO messages(mode, role, content, status, local_evidence)
                VALUES (?, ?, ?, ?, ?)
            """, rows)

    def clear(self, mode):
        self.replace(mode, [])
