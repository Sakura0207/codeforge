import pytest
from enum import Enum
from codeforge.router.atomic_tools.base import AtomicTool, RiskLevel, ToolResult


class DummyTool(AtomicTool):
    @property
    def name(self) -> str: return "dummy"
    @property
    def description(self) -> str: return "A dummy tool"
    @property
    def schema(self) -> dict: return {"type": "object", "properties": {}}
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.SAFE
    @property
    def requires_approval(self) -> bool: return False

    async def execute(self, params: dict) -> ToolResult:
        return ToolResult(success=True, output="ok")


@pytest.mark.asyncio
async def test_tool_execute_returns_result():
    tool = DummyTool()
    result = await tool.execute({})
    assert result.success
    assert result.output == "ok"
