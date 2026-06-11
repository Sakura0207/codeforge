from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from codeforge.memory.models import KnowledgeEntry, KnowledgeType
from codeforge.core.logger import get_logger


class SQLiteStore:
    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        self._conn: sqlite3.Connection | None = None
        self.logger = get_logger("codeforge.memory.store")

    def initialize(self) -> None:
        self._conn = sqlite3.connect(str(self._db_path))
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS knowledge (
                id TEXT PRIMARY KEY,
                type TEXT NOT NULL,
                summary TEXT NOT NULL,
                context TEXT NOT NULL,
                source_task_id TEXT DEFAULT '',
                trigger_keywords TEXT DEFAULT '[]',
                tags TEXT DEFAULT '[]',
                reuse_count INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                expires_at TEXT
            )
        """)
        self._conn.commit()
        self.logger.info("Store initialized at %s", self._db_path)

    def write(self, entry: KnowledgeEntry) -> None:
        if not self._conn:
            raise RuntimeError("Store not initialized")
        self._conn.execute(
            """INSERT OR REPLACE INTO knowledge
               (id, type, summary, context, source_task_id,
                trigger_keywords, tags, reuse_count, created_at, expires_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                entry.id,
                entry.type.value,
                entry.summary,
                entry.context,
                entry.source_task_id,
                json.dumps(entry.trigger_keywords),
                json.dumps(entry.tags),
                entry.reuse_count,
                entry.created_at.isoformat(),
                entry.expires_at.isoformat() if entry.expires_at else None,
            ),
        )
        self._conn.commit()

    def get(self, entry_id: str) -> KnowledgeEntry | None:
        if not self._conn:
            return None
        row = self._conn.execute(
            "SELECT * FROM knowledge WHERE id = ?", (entry_id,)
        ).fetchone()
        return self._row_to_entry(row) if row else None

    def list_all(self) -> list[KnowledgeEntry]:
        if not self._conn:
            return []
        rows = self._conn.execute(
            "SELECT * FROM knowledge ORDER BY created_at DESC"
        ).fetchall()
        return [self._row_to_entry(r) for r in rows]

    def increment_reuse(self, entry_id: str) -> None:
        if not self._conn:
            return
        self._conn.execute(
            "UPDATE knowledge SET reuse_count = reuse_count + 1 WHERE id = ?",
            (entry_id,),
        )
        self._conn.commit()

    def delete(self, entry_id: str) -> None:
        if not self._conn:
            return
        self._conn.execute("DELETE FROM knowledge WHERE id = ?", (entry_id,))
        self._conn.commit()

    def close(self) -> None:
        if self._conn:
            self._conn.close()

    @staticmethod
    def _row_to_entry(row: sqlite3.Row) -> KnowledgeEntry:
        return KnowledgeEntry(
            id=row[0],
            type=KnowledgeType(row[1]),
            summary=row[2],
            context=row[3],
            source_task_id=row[4],
            trigger_keywords=json.loads(row[5]),
            tags=json.loads(row[6]),
            reuse_count=row[7],
            created_at=datetime.fromisoformat(row[8]),
            expires_at=datetime.fromisoformat(row[9]) if row[9] else None,
        )
