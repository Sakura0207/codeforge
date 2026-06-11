from __future__ import annotations

from anthropic import AsyncAnthropic

from codeforge.core.logger import get_logger
from codeforge.agent.tool_executor import ToolExecutor


class AgentEngine:
    def __init__(
        self,
        api_key: str,
        model: str = "claude-sonnet-4-20250514",
        max_tokens: int = 4096,
    ) -> None:
        self.logger = get_logger("codeforge.agent.engine")
        self._client = AsyncAnthropic(api_key=api_key)
        self._model = model
        self._max_tokens = max_tokens
        self._tool_executor = ToolExecutor()

    async def execute(
        self,
        prompt: str,
        system: str = "",
        tools: list[dict] | None = None,
    ) -> str:
        kwargs = {
            "model": self._model,
            "max_tokens": self._max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system:
            kwargs["system"] = system
        if tools:
            kwargs["tools"] = tools

        response = await self._client.messages.create(**kwargs)
        return self._extract_text(response)

    def _extract_text(self, response) -> str:
        texts = []
        for block in response.content:
            if hasattr(block, "text") and block.text:
                texts.append(block.text)
        return "\n".join(texts)
