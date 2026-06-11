import pytest
from codeforge.router.intent import IntentEngine, IntentResult
from codeforge.router.catalog import Catalog
from codeforge.router.skills.base import Skill

class EchoSkill(Skill):
    @property
    def name(self) -> str: return "echo"
    @property
    def intent_triggers(self) -> list[str]: return ["echo", "repeat", "say"]
    @property
    def description(self) -> str: return "Echoes user input"
    @property
    def required_tools(self) -> list[str]: return []
    @property
    def prompt_template(self) -> str: return "You are an echo: {query}"
    def compose(self, context: dict) -> list[dict]: return []

def test_intent_result_low_confidence_fallback():
    result = IntentResult(skill_name="", confidence=0.3)
    assert result.effective_skill() == "general_purpose"

def test_intent_result_high_confidence():
    result = IntentResult(skill_name="echo", confidence=0.85)
    assert result.effective_skill() == "echo"

@pytest.mark.asyncio
async def test_intent_engine_routes_by_keyword():
    cat = Catalog()
    cat.register_skill(EchoSkill())
    engine = IntentEngine(cat)
    result = await engine.route("say hello")
    assert result.skill_name == "echo"
    assert result.confidence >= 0.7
