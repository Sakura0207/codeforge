from __future__ import annotations

from pathlib import Path

from codeforge.memory.models import ExecutionTrace, KnowledgeEntry
from codeforge.memory.store import SQLiteStore
from codeforge.memory.reflector import Reflector
from codeforge.memory.refiner import Refiner
from codeforge.memory.retriever import Retriever
from codeforge.core.logger import get_logger


class MemoryKeeper:
    """Orchestrates the five-phase memory lifecycle."""

    def __init__(self, store: SQLiteStore | None = None, data_dir: str | None = None) -> None:
        self.logger = get_logger("codeforge.memory.keeper")
        self._store = store or SQLiteStore(
            Path(data_dir or ".codeforge/data/memory") / "memory.db"
        )
        self._reflector = Reflector()
        self._refiner = Refiner()
        self._retriever = Retriever(self._store)

    async def boot(self) -> None:
        self._store.initialize()
        self.logger.info("MemoryKeeper ready (%d entries)", len(self._store.list_all()))

    async def shutdown(self) -> None:
        self._store.close()

    async def retrieve(self, query: str, k: int = 5) -> list[KnowledgeEntry]:
        return await self._retriever.retrieve(query, k)

    async def inject_into_context(self, query: str) -> str:
        entries = await self.retrieve(query)
        return await self._retriever.inject_into_context(entries)

    async def reflect_and_store(self, trace: ExecutionTrace) -> None:
        note = await self._reflector.reflect(trace)
        entry = await self._refiner.refine(trace, note)
        self._store.write(entry)
        self.logger.info("Stored knowledge: %s", entry.id)
