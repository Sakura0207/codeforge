import pytest
from pathlib import Path
from codeforge.router.atomic_tools.file_ops import ReadFileTool, WriteFileTool, EditFileTool

@pytest.mark.asyncio
async def test_read_file(tmp_path):
    f = tmp_path / "test.txt"
    f.write_text("hello")
    tool = ReadFileTool()
    result = await tool.execute({"path": str(f)})
    assert result.success
    assert result.output == "hello"

@pytest.mark.asyncio
async def test_read_file_not_found(tmp_path):
    tool = ReadFileTool()
    result = await tool.execute({"path": str(tmp_path / "nope.txt")})
    assert not result.success
    assert "not found" in result.error

@pytest.mark.asyncio
async def test_write_file(tmp_path):
    f = tmp_path / "out.txt"
    tool = WriteFileTool()
    result = await tool.execute({"path": str(f), "content": "hello"})
    assert result.success
    assert f.read_text() == "hello"

@pytest.mark.asyncio
async def test_edit_file(tmp_path):
    f = tmp_path / "edit.txt"
    f.write_text("hello world")
    tool = EditFileTool()
    result = await tool.execute({"path": str(f), "old_string": "hello", "new_string": "goodbye"})
    assert result.success
    assert f.read_text() == "goodbye world"

@pytest.mark.asyncio
async def test_glob(tmp_path):
    (tmp_path / "a.py").write_text("")
    (tmp_path / "b.py").write_text("")
    from codeforge.router.atomic_tools.search import GlobTool
    tool = GlobTool()
    result = await tool.execute({"pattern": "*.py", "path": str(tmp_path)})
    assert result.success
    assert "a.py" in result.output
    assert "b.py" in result.output
