import pytest
from codeforge.router.catalog import Catalog
from codeforge.router.atomic_tools.base import AtomicTool, RiskLevel, ToolResult
from codeforge.router.skills.base import Skill

class DummyTool(AtomicTool):
    @property
    def name(self) -> str: return "dummy"
    @property
    def description(self) -> str: return "A dummy"
    @property
    def schema(self) -> dict: return {"type": "object", "properties": {}}
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.SAFE
    @property
    def requires_approval(self) -> bool: return False
    async def execute(self, params: dict) -> ToolResult:
        return ToolResult(success=True, output="ok")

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
    def prompt_template(self) -> str: return "You are an echo: {query}"
    def compose(self, context: dict) -> list[dict]: return []

def test_catalog_register_tool_and_skill():
    cat = Catalog()
    cat.register_tool(DummyTool())
    cat.register_skill(EchoSkill())
    assert cat.get_tool("dummy") is not None
    assert cat.get_skill("echo") is not None

def test_catalog_list_tools():
    cat = Catalog()
    cat.register_tool(DummyTool())
    names = cat.list_tools()
    assert "dummy" in names

def test_catalog_get_tool_schemas():
    cat = Catalog()
    cat.register_tool(DummyTool())
    schemas = cat.get_tool_schemas()
    assert len(schemas) == 1
    assert schemas[0]["type"] == "object"
