import pytest
import tempfile
from pathlib import Path
from codeforge.memory.models import ExecutionTrace
from codeforge.memory.keeper import MemoryKeeper
from codeforge.memory.store import SQLiteStore

@pytest.mark.asyncio
async def test_keeper_full_cycle():
    tmp = tempfile.mkdtemp()
    store = SQLiteStore(Path(tmp) / "test.db")
    store.initialize()
    keeper = MemoryKeeper(store)
    await keeper.boot()

    trace = ExecutionTrace(
        task_id="t1", user_query="test query", routed_skill="echo",
        success=True
    )
    await keeper.reflect_and_store(trace)

    entries = store.list_all()
    assert len(entries) >= 1

    results = await keeper.retrieve("test")
    assert len(results) > 0
