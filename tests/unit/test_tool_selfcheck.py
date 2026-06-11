from codeforge.security.tool_selfcheck import ToolSelfCheck

def test_check_file_size_reasonable():
    tsc = ToolSelfCheck()
    result = tsc.check("write_file", {"path": "test.py", "content": "x" * 1000})
    assert result == "safe"

def test_check_file_size_excessive():
    tsc = ToolSelfCheck()
    result = tsc.check("write_file", {"path": "test.py", "content": "x" * 10_000_000})
    assert result == "suspicious"

def test_check_bash_safe():
    tsc = ToolSelfCheck()
    result = tsc.check("bash", {"command": "pytest"})
    assert result == "safe"
