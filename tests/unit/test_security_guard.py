import pytest
from codeforge.security.guard import SecurityGuard

@pytest.mark.asyncio
async def test_guard_blocks_dangerous_command():
    guard = SecurityGuard()
    result = await guard.check_tool("bash", {"command": "rm -rf /"})
    assert result.decision == "block"
    assert result.layer == "L1"

@pytest.mark.asyncio
async def test_guard_passes_safe_operation():
    guard = SecurityGuard()
    result = await guard.check_tool("read_file", {"path": "/home/user/test.py"})
    assert result.decision == "allow"

@pytest.mark.asyncio
async def test_guard_pre_filter_block():
    guard = SecurityGuard()
    result = await guard.pre_filter("rm -rf /some/path")
    assert result.decision == "block"
