import pytest
from codeforge.context.placeholder import PlaceholderManager

@pytest.mark.asyncio
async def test_placeholder_resolve():
    mgr = PlaceholderManager()
    result = await mgr.resolve("{FILE_CONTENT}", {"path": ""})
    assert isinstance(result, str)

def test_placeholder_unknown():
    mgr = PlaceholderManager()
    result = mgr.resolve_sync("{UNKNOWN}", {})
    assert result == "{UNKNOWN}"
