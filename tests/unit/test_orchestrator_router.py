import pytest
from codeforge.core.orchestrator import Orchestrator, Phase, PhaseResult
from codeforge.router.catalog import Catalog
from codeforge.router.intent import IntentEngine
from codeforge.router.skills.code_review import CodeReviewSkill

@pytest.mark.asyncio
async def test_orchestrator_with_router():
    cat = Catalog()
    cat.register_skill(CodeReviewSkill())
    engine = IntentEngine(cat)

    orch = Orchestrator()
    async def router_hook(result: PhaseResult):
        intent = await engine.route(result.user_query)
        result.skill_name = intent.effective_skill()
        result.skill_confidence = intent.confidence

    orch.register_hook(Phase.INTENT_ROUTE, router_hook)
    result = await orch.handle("review this code")
    assert result.skill_name == "code_review"
    assert result.skill_confidence > 0
