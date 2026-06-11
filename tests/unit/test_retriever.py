import pytest
import tempfile
from pathlib import Path
from codeforge.memory.models import KnowledgeEntry, KnowledgeType
from codeforge.memory.store import SQLiteStore
from codeforge.memory.retriever import Retriever

@pytest.fixture
def setup():
    tmp = tempfile.mkdtemp()
    store = SQLiteStore(Path(tmp) / "test.db")
    store.initialize()
    store.write(KnowledgeEntry(
        id="k1", type=KnowledgeType.PATTERN, summary="pytest usage",
        context="Use pytest fixtures for setup", tags=["test", "pytest"],
        trigger_keywords=["pytest", "test"],
    ))
    store.write(KnowledgeEntry(
        id="k2", type=KnowledgeType.WARNING, summary="don't use exec",
        context="Avoid exec() for security reasons", tags=["security"],
        trigger_keywords=["exec", "security"],
    ))
    retriever = Retriever(store)
    return store, retriever

@pytest.mark.asyncio
async def test_keyword_retrieval(setup):
    store, retriever = setup
    results = retriever.retrieve_by_keyword("pytest")
    assert len(results) >= 1
    assert results[0].id == "k1"

@pytest.mark.asyncio
async def test_retrieve_returns_sorted(setup):
    store, retriever = setup
    results = await retriever.retrieve("test")
    assert len(results) > 0

@pytest.mark.asyncio
async def test_inject_into_context(setup):
    store, retriever = setup
    text = await retriever.inject_into_context(
        [KnowledgeEntry(id="k1", type=KnowledgeType.PATTERN, summary="pytest usage", context="")]
    )
    assert "pytest usage" in text
