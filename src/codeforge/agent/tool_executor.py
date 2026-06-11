from __future__ import annotations

from codeforge.core.logger import get_logger


class ToolExecutor:
    def __init__(self) -> None:
        self.logger = get_logger("codeforge.agent.tool_executor")
        self._tools: dict[str, callable] = {}

    def register(self, name: str, handler: callable) -> None:
        self._tools[name] = handler

    async def execute(self, name: str, params: dict) -> str:
        if name not in self._tools:
            return f"Error: unknown tool '{name}'"
        try:
            result = await self._tools[name](params)
            return str(result)
        except Exception as e:
            self.logger.error("Tool %s failed: %s", name, e)
            return f"Error: {e}"
