import pytest
from codeforge.context.governor import ContextGovernor

@pytest.mark.asyncio
async def test_governor_builds_prompt():
    gov = ContextGovernor()
    result = await gov.build(
        skill_name="code_review",
        skill_prompt="Review this code",
        user_query="check auth.py",
        memory_context="Related: security patterns",
        history=[],
        tool_schemas=[],
    )
    assert "system" in result
    assert len(result["messages"]) > 0
    assert "budget" in result
