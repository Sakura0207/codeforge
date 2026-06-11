import asyncio
from codeforge.router.atomic_tools.base import AtomicTool, RiskLevel, ToolResult


class BashTool(AtomicTool):
    @property
    def name(self) -> str: return "bash"
    @property
    def description(self) -> str: return "Execute a shell command"
    @property
    def schema(self) -> dict:
        return {
            "name": "bash",
            "description": "Run a shell command",
            "input_schema": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Command to run"},
                    "timeout": {"type": "integer", "description": "Timeout in ms"},
                },
                "required": ["command"],
            },
        }
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.DANGEROUS
    @property
    def requires_approval(self) -> bool: return True

    async def execute(self, params: dict) -> ToolResult:
        try:
            proc = await asyncio.create_subprocess_shell(
                params["command"],
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            timeout = params.get("timeout", 30000) / 1000
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=timeout
            )
            output = stdout.decode() if stdout else ""
            if stderr:
                output += "\nSTDERR:\n" + stderr.decode()
            return ToolResult(success=proc.returncode == 0, output=output)
        except asyncio.TimeoutError:
            return ToolResult(success=False, error="Command timed out")
        except Exception as e:
            return ToolResult(success=False, error=str(e))
