import pytest
from codeforge.router.skills.base import Skill

class EchoSkill(Skill):
    @property
    def name(self) -> str: return "echo"
    @property
    def intent_triggers(self) -> list[str]: return ["echo", "repeat"]
    @property
    def description(self) -> str: return "Echoes user input"
    @property
    def required_tools(self) -> list[str]: return []
    @property
    def prompt_template(self) -> str: return "You are an echo. Repeat: {query}"
    def compose(self, context: dict) -> list[dict]:
        return [{"tool": "echo", "params": {"text": context.get("query", "")}}]

def test_skill_properties():
    skill = EchoSkill()
    assert skill.name == "echo"
    assert "echo" in skill.intent_triggers

def test_skill_compose():
    skill = EchoSkill()
    plan = skill.compose({"query": "hello"})
    assert plan[0]["tool"] == "echo"
