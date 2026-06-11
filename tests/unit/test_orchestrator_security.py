import pytest
from codeforge.core.orchestrator import Orchestrator, Phase, PhaseResult
from codeforge.security.guard import SecurityGuard

@pytest.mark.asyncio
async def test_orchestrator_security_prefilter():
    guard = SecurityGuard()
    orch = Orchestrator()

    async def pre_filter_hook(result: PhaseResult):
        check = await guard.pre_filter(result.user_query)
        result.filtered = check.decision == "block"
        result.filter_reason = check.reason

    orch.register_hook(Phase.PRE_FILTER, pre_filter_hook)

    result = await orch.handle("rm -rf /some/path")
    assert result.filtered is True
    assert "blocked" in result.filter_reason.lower()
