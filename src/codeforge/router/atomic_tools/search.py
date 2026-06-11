from pathlib import Path
import subprocess
from codeforge.router.atomic_tools.base import AtomicTool, RiskLevel, ToolResult


class GrepTool(AtomicTool):
    @property
    def name(self) -> str: return "grep"
    @property
    def description(self) -> str: return "Search file contents with regex"
    @property
    def schema(self) -> dict:
        return {
            "name": "grep",
            "description": "Search for a pattern in files",
            "input_schema": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string"},
                    "path": {"type": "string", "description": "Directory or file"},
                    "glob": {"type": "string", "description": "File glob filter"},
                },
                "required": ["pattern"],
            },
        }
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.READONLY
    @property
    def requires_approval(self) -> bool: return False

    async def execute(self, params: dict) -> ToolResult:
        cmd = ["rg", params["pattern"]]
        if "path" in params:
            cmd.append(params["path"])
        if "glob" in params:
            cmd.extend(["--glob", params["glob"]])
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return ToolResult(success=True, output=result.stdout or "(no matches)")
        except FileNotFoundError:
            return ToolResult(success=False, error="ripgrep (rg) not found. Install with: cargo install ripgrep")
        except Exception as e:
            return ToolResult(success=False, error=str(e))


class GlobTool(AtomicTool):
    @property
    def name(self) -> str: return "glob"
    @property
    def description(self) -> str: return "Find files matching a glob pattern"
    @property
    def schema(self) -> dict:
        return {
            "name": "glob",
            "description": "List files matching a glob",
            "input_schema": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Glob like **/*.py"},
                    "path": {"type": "string", "description": "Root directory"},
                },
                "required": ["pattern"],
            },
        }
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.READONLY
    @property
    def requires_approval(self) -> bool: return False

    async def execute(self, params: dict) -> ToolResult:
        root = Path(params.get("path", "."))
        matches = list(root.rglob(params["pattern"]))
        output = "\n".join(str(m) for m in matches[:200])
        if len(matches) > 200:
            output += f"\n... and {len(matches) - 200} more"
        return ToolResult(success=True, output=output or "(no matches)")
