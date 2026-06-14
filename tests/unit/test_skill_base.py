import pytest
from pathlib import Path
from codeforge.router.skills.base import Skill
from codeforge.router.skills.code_generator import CodeGeneratorSkill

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


class TestCodeGeneratorSkill:
    def test_name(self):
        skill = CodeGeneratorSkill()
        assert skill.name == "code_generator"

    def test_triggers_contain_write(self):
        skill = CodeGeneratorSkill()
        assert "写一个" in skill.intent_triggers
        assert "create" in skill.intent_triggers

    def test_prompt_contains_desktop(self):
        skill = CodeGeneratorSkill(desktop_path="/fake/desktop")
        assert "/fake/desktop" in skill.prompt_template

    def test_required_tools_include_write_file(self):
        skill = CodeGeneratorSkill()
        assert "write_file" in skill.required_tools

    def test_default_desktop_path(self):
        skill = CodeGeneratorSkill()
        assert skill._desktop_path == str(Path.home() / "Desktop")

    def test_description(self):
        skill = CodeGeneratorSkill()
        assert "desktop" in skill.description.lower()

    def test_compose_returns_empty_list(self):
        skill = CodeGeneratorSkill()
        assert skill.compose({}) == []
