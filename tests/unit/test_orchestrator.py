import pytest
from codeforge.core.orchestrator import Orchestrator, Phase, PhaseResult

@pytest.mark.asyncio
async def test_orchestrator_handle_returns_phase_result():
    orch = Orchestrator()
    result = await orch.handle("hello")
    assert isinstance(result, PhaseResult)
    assert result.user_query == "hello"

def test_phase_enum():
    assert Phase.PRE_FILTER.value == 1
    assert Phase.MEMORY_RETRIEVE.value == 2
    assert Phase.INTENT_ROUTE.value == 3
    assert Phase.CONTEXT_BUILD.value == 4
    assert Phase.EXECUTE.value == 5
    assert Phase.MEMORY_REFLECT.value == 6

@pytest.mark.asyncio
async def test_orchestrator_hooks_execute_in_order():
    orch = Orchestrator()
    order = []

    async def hook1(result):
        order.append(1)

    async def hook2(result):
        order.append(2)

    orch.register_hook(Phase.PRE_FILTER, hook1)
    orch.register_hook(Phase.PRE_FILTER, hook2)
    await orch.handle("test")
    assert order == [1, 2]


class TestOrchestratorHistory:
    @pytest.mark.asyncio
    async def test_handle_accepts_history(self):
        orch = Orchestrator()
        result = await orch.handle("hello", history=[{"role": "user", "content": "prev"}])
        assert result.history == [{"role": "user", "content": "prev"}]

    @pytest.mark.asyncio
    async def test_handle_default_history_empty(self):
        orch = Orchestrator()
        result = await orch.handle("hello")
        assert result.history == []
