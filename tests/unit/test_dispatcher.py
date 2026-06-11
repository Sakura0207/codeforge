import pytest
from codeforge.agent.dispatcher import Dispatcher, SubAgentTask
from codeforge.security.policy import SubAgentPolicy

def test_create_subagent_task():
    task = SubAgentTask(
        task_id="sa-1",
        role="auditor",
        prompt="Review auth.py",
        policy=SubAgentPolicy.for_role("auditor"),
    )
    assert task.task_id == "sa-1"
    assert task.policy.read_only is True
    assert task.status.value == "pending"

@pytest.mark.asyncio
async def test_dispatcher_dispatch():
    dispatcher = Dispatcher()

    async def mock_agent_fn(prompt, tools, max_iter):
        return f"Result for: {prompt}"

    dispatcher._run_agent = mock_agent_fn
    result = await dispatcher.dispatch(
        role="auditor",
        prompt="Review auth.py for security issues",
        tools=["read_file", "grep", "glob"],
    )
    assert result.startswith("Result for:")
