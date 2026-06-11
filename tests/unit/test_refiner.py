import pytest
from codeforge.memory.models import ExecutionTrace, ReflectionNote, KnowledgeEntry, KnowledgeType
from codeforge.memory.refiner import Refiner

@pytest.mark.asyncio
async def test_refine_pattern():
    refiner = Refiner()
    trace = ExecutionTrace(
        task_id="t1", user_query="review auth.py", routed_skill="code_review",
        success=True
    )
    note = ReflectionNote(
        task_id="t1", root_cause="Success",
        route_accuracy="correct", lesson="Review works",
        tags=["code_review"]
    )
    entry = await refiner.refine(trace, note)
    assert isinstance(entry, KnowledgeEntry)
    assert len(entry.id) > 0
    assert entry.type == KnowledgeType.PATTERN

@pytest.mark.asyncio
async def test_refine_warning():
    refiner = Refiner()
    trace = ExecutionTrace(
        task_id="t2", user_query="deploy", routed_skill="bash",
        success=False, errors=["Permission denied"]
    )
    note = ReflectionNote(
        task_id="t2", root_cause="Permission denied",
        route_accuracy="wrong", lesson="Don't use sudo",
        tags=["bash"]
    )
    entry = await refiner.refine(trace, note)
    assert entry.type == KnowledgeType.WARNING
    assert "Don't use sudo" in entry.summary
