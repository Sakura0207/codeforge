from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from codeforge.security.policy import SecurityPolicy
from codeforge.core.logger import get_logger


@dataclass
class FilterResult:
    decision: str  # "pass" | "block" | "escalate"
    reason: str = ""
    layer: str = "L1"


class RuleFilter:
    def __init__(self, policy: SecurityPolicy | None = None) -> None:
        self._policy = policy or SecurityPolicy()
        self.logger = get_logger("codeforge.security.rule_filter")

    def check_command(self, command: str) -> FilterResult:
        cmd_lower = command.lower().strip()
        for blocked in self._policy.blocked_commands:
            # Check if command STARTS WITH or CONTAINS the blocked pattern
            if cmd_lower.startswith(blocked) or blocked in cmd_lower:
                self.logger.warning("BLOCKED command: %s", command[:100])
                return FilterResult(
                    decision="block",
                    reason=f"Command matches blocked pattern: {blocked}",
                )
        return FilterResult(decision="pass")

    def check_file_access(self, file_path: str) -> FilterResult:
        resolved = str(Path(file_path).resolve())
        for blocked in self._policy.blocked_paths:
            expanded = blocked.replace("~", str(Path.home()))
            if blocked in resolved or expanded in resolved:
                self.logger.warning("BLOCKED file access: %s", file_path)
                return FilterResult(
                    decision="block",
                    reason=f"File path matches blocked pattern: {blocked}",
                )
        return FilterResult(decision="pass")
