from codeforge.memory.models import (
    ExecutionTrace, ToolCallRecord, ReflectionNote, KnowledgeEntry, KnowledgeType
)

def test_execution_trace_defaults():
    trace = ExecutionTrace(task_id="t1", user_query="test", routed_skill="echo")
    assert trace.task_id == "t1"
    assert trace.success is True
    assert len(trace.tool_calls) == 0

def test_knowledge_entry_minimal():
    entry = KnowledgeEntry(
        id="k1", type=KnowledgeType.PATTERN,
        summary="test pattern", context="details"
    )
    assert entry.type == KnowledgeType.PATTERN
    assert entry.reuse_count == 0
