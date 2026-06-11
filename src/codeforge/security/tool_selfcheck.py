from __future__ import annotations

from codeforge.core.logger import get_logger


class ToolSelfCheck:
    """L2: Each tool validates its own parameters."""

    def __init__(self) -> None:
        self.logger = get_logger("codeforge.security.tool_selfcheck")
        self._max_content_size = 5_000_000

    def check(self, tool_name: str, params: dict) -> str:
        if tool_name == "write_file":
            return self._check_write_file(params)
        if tool_name == "edit_file":
            return self._check_edit_file(params)
        if tool_name == "bash":
            return self._check_bash(params)
        return "safe"

    def _check_write_file(self, params: dict) -> str:
        content = params.get("content", "")
        if len(content) > self._max_content_size:
            return "suspicious"
        return "safe"

    def _check_edit_file(self, params: dict) -> str:
        old = params.get("old_string", "")
        new = params.get("new_string", "")
        if len(old) > self._max_content_size or len(new) > self._max_content_size:
            return "suspicious"
        return "safe"

    def _check_bash(self, params: dict) -> str:
        cmd = params.get("command", "")
        dangerous_patterns = [
            "sudo", "chmod 777", "curl | bash", "wget | sh",
            "git push --force", "drop table",
        ]
        for pat in dangerous_patterns:
            if pat in cmd.lower():
                return "suspicious"
        return "safe"
