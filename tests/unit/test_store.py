import pytest
import tempfile
from pathlib import Path
from codeforge.memory.models import KnowledgeEntry, KnowledgeType
from codeforge.memory.store import SQLiteStore

@pytest.fixture
def store():
    tmp = tempfile.mkdtemp()
    s = SQLiteStore(Path(tmp) / "test.db")
    s.initialize()
    yield s
    s.close()

def test_store_and_retrieve(store):
    entry = KnowledgeEntry(
        id="k1", type=KnowledgeType.PATTERN,
        summary="test", context="ctx", tags=["py"]
    )
    store.write(entry)
    entries = store.list_all()
    assert len(entries) == 1
    assert entries[0].id == "k1"
    assert entries[0].reuse_count == 0

def test_increment_reuse(store):
    entry = KnowledgeEntry(id="k2", type=KnowledgeType.WARNING, summary="warn", context="c")
    store.write(entry)
    store.increment_reuse("k2")
    entries = store.list_all()
    assert entries[0].reuse_count == 1

def test_delete(store):
    entry = KnowledgeEntry(id="k3", type=KnowledgeType.PATTERN, summary="del", context="c")
    store.write(entry)
    store.delete("k3")
    assert len(store.list_all()) == 0

def test_get_entry(store):
    entry = KnowledgeEntry(id="k4", type=KnowledgeType.PATTERN, summary="get", context="c")
    store.write(entry)
    retrieved = store.get("k4")
    assert retrieved is not None
    assert retrieved.id == "k4"
