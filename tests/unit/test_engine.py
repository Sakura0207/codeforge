import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from codeforge.agent.engine import AgentEngine


@pytest.mark.asyncio
async def test_engine_execute_returns_response():
    mock_client = MagicMock()
    mock_message = MagicMock()
    mock_block = MagicMock()
    mock_block.text = "Hello from Claude"
    mock_block.type = "text"
    mock_message.content = [mock_block]
    mock_client.messages.create = AsyncMock(return_value=mock_message)

    engine = AgentEngine(api_key="sk-test", model="claude-sonnet-4-20250514")
    engine._client = mock_client  # inject mock

    result = await engine.execute("Say hello")
    assert result == "Hello from Claude"
