from __future__ import annotations

from codeforge.memory.models import KnowledgeEntry
from codeforge.memory.store import SQLiteStore
from codeforge.core.logger import get_logger


class Retriever:
    def __init__(self, store: SQLiteStore, top_k: int = 5) -> None:
        self._store = store
        self._top_k = top_k
        self.logger = get_logger("codeforge.memory.retriever")

    async def retrieve(self, query: str, k: int | None = None) -> list[KnowledgeEntry]:
        k = k or self._top_k
        keyword_results = self.retrieve_by_keyword(query, k * 3)
        keyword_results.sort(key=lambda e: e.reuse_count, reverse=True)
        return keyword_results[:k]

    def retrieve_by_keyword(self, query: str, k: int = 10) -> list[KnowledgeEntry]:
        query_lower = query.lower()
        query_words = set(query_lower.split())

        scored: list[tuple[KnowledgeEntry, int]] = []
        for entry in self._store.list_all():
            score = 0
            for kw in entry.trigger_keywords:
                if kw.lower() in query_lower:
                    score += 2
            for tag in entry.tags:
                if tag.lower() in query_words:
                    score += 1
            if score > 0:
                scored.append((entry, score))

        scored.sort(key=lambda x: x[1], reverse=True)
        results = [e for e, s in scored[:k]]
        self.logger.info("Retrieved %d memories for query '%s'", len(results), query)
        return results

    async def inject_into_context(self, entries: list[KnowledgeEntry]) -> str:
        if not entries:
            return ""
        lines = ["## Related Knowledge (from memory)"]
        for e in entries:
            lines.append(f"- [{e.type.value}] {e.summary}")
        return "\n".join(lines)
