from __future__ import annotations

import hashlib
from datetime import datetime

from codeforge.memory.models import (
    ExecutionTrace,
    KnowledgeEntry,
    KnowledgeType,
    ReflectionNote,
)
from codeforge.memory.embedder import Embedder


class Refiner:
    def __init__(self) -> None:
        self._embedder = Embedder()

    async def refine(self, trace: ExecutionTrace, note: ReflectionNote) -> KnowledgeEntry:
        raw = f"{trace.user_query} | {note.lesson}"
        entry_id = hashlib.md5(raw.encode()).hexdigest()[:12]

        summary = note.lesson if note.lesson else trace.user_query
        context = (
            f"Query: {trace.user_query}\n"
            f"Skill: {trace.routed_skill}\n"
            f"Result: {'Success' if trace.success else 'Failed'}\n"
            f"Lesson: {note.lesson}"
        )

        entry_type = KnowledgeType.WARNING if not trace.success else KnowledgeType.PATTERN
        tags = note.tags + [trace.routed_skill]
        trigger_words = trace.user_query.lower().split()[:5]

        embedding = self._embedder.embed(context)

        return KnowledgeEntry(
            id=entry_id,
            type=entry_type,
            summary=summary,
            context=context,
            embedding=embedding,
            source_task_id=trace.task_id,
            trigger_keywords=trigger_words,
            tags=tags,
            created_at=datetime.now(),
        )
