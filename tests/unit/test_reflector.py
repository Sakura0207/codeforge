import pytest
from codeforge.memory.models import ExecutionTrace, ReflectionNote
from codeforge.memory.reflector import Reflector

@pytest.mark.asyncio
async def test_reflector_returns_note():
    reflector = Reflector()
    trace = ExecutionTrace(
        task_id="t1", user_query="review auth.py", routed_skill="code_review",
        success=True, errors=[]
    )
    note = await reflector.reflect(trace)
    assert isinstance(note, ReflectionNote)
    assert note.task_id == "t1"
    assert note.route_accuracy in ("correct", "wrong", "uncertain")

@pytest.mark.asyncio
async def test_reflector_failed_task():
    reflector = Reflector()
    trace = ExecutionTrace(
        task_id="t2", user_query="fix bug", routed_skill="debug",
        success=False, errors=["ModuleNotFoundError"]
    )
    note = await reflector.reflect(trace)
    assert note.route_accuracy == "wrong"
    assert "ModuleNotFoundError" in note.root_cause
