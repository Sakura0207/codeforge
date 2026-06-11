import pytest
import tempfile
from pathlib import Path
from codeforge.core.orchestrator import Orchestrator, Phase, PhaseResult
from codeforge.memory.store import SQLiteStore
from codeforge.memory.keeper import MemoryKeeper

@pytest.mark.asyncio
async def test_orchestrator_memory_phases():
    tmp = tempfile.mkdtemp()
    store = SQLiteStore(Path(tmp) / "test.db")
    store.initialize()

    keeper = MemoryKeeper(store)
    orch = Orchestrator()

    async def retrieve_hook(result: PhaseResult):
        entries = await keeper.retrieve(result.user_query)
        result.memories = [{"id": e.id, "summary": e.summary} for e in entries]

    async def reflect_hook(result: PhaseResult):
        if result.trace:
            await keeper.reflect_and_store(result.trace)

    orch.register_hook(Phase.MEMORY_RETRIEVE, retrieve_hook)
    orch.register_hook(Phase.MEMORY_REFLECT, reflect_hook)

    result = await orch.handle("test query")
    assert isinstance(result.memories, list)
    assert result.user_query == "test query"
