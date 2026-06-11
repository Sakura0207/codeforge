from pathlib import Path
from codeforge.router.atomic_tools.base import AtomicTool, RiskLevel, ToolResult


class ReadFileTool(AtomicTool):
    @property
    def name(self) -> str: return "read_file"
    @property
    def description(self) -> str: return "Read the contents of a file"
    @property
    def schema(self) -> dict:
        return {
            "name": "read_file",
            "description": "Read a file from disk",
            "input_schema": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Absolute path to file"}
                },
                "required": ["path"],
            },
        }
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.READONLY
    @property
    def requires_approval(self) -> bool: return False

    async def execute(self, params: dict) -> ToolResult:
        path = Path(params["path"])
        if not path.exists():
            return ToolResult(success=False, error=f"File not found: {path}")
        return ToolResult(success=True, output=path.read_text(encoding="utf-8"))


class WriteFileTool(AtomicTool):
    @property
    def name(self) -> str: return "write_file"
    @property
    def description(self) -> str: return "Write content to a file (overwrites existing)"
    @property
    def schema(self) -> dict:
        return {
            "name": "write_file",
            "description": "Write content to a file",
            "input_schema": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                },
                "required": ["path", "content"],
            },
        }
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.WRITE
    @property
    def requires_approval(self) -> bool: return True

    async def execute(self, params: dict) -> ToolResult:
        path = Path(params["path"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(params["content"], encoding="utf-8")
        return ToolResult(success=True, output=f"Written {len(params['content'])} bytes to {path}")


class EditFileTool(AtomicTool):
    @property
    def name(self) -> str: return "edit_file"
    @property
    def description(self) -> str: return "Edit a file by replacing exact text"
    @property
    def schema(self) -> dict:
        return {
            "name": "edit_file",
            "description": "Find and replace exact text in a file",
            "input_schema": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "old_string": {"type": "string"},
                    "new_string": {"type": "string"},
                },
                "required": ["path", "old_string", "new_string"],
            },
        }
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.WRITE
    @property
    def requires_approval(self) -> bool: return True

    async def execute(self, params: dict) -> ToolResult:
        path = Path(params["path"])
        if not path.exists():
            return ToolResult(success=False, error=f"File not found: {path}")
        content = path.read_text(encoding="utf-8")
        if params["old_string"] not in content:
            return ToolResult(success=False, error="old_string not found in file")
        new_content = content.replace(params["old_string"], params["new_string"], 1)
        path.write_text(new_content, encoding="utf-8")
        return ToolResult(success=True, output=f"Edited {path}")
