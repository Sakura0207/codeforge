from __future__ import annotations

from codeforge.core.logger import get_logger


class ApprovalGate:
    """L4: Human-in-the-loop approval."""

    def __init__(self, timeout: int = 120) -> None:
        self._timeout = timeout
        self._session_allows: set[str] = set()
        self.logger = get_logger("codeforge.security.approval")

    def default_decision(self) -> str:
        return "deny"

    def add_session_allow(self, tool_name: str) -> None:
        self._session_allows.add(tool_name)

    def is_session_allowed(self, tool_name: str) -> bool:
        return tool_name in self._session_allows

    def request_approval(self, tool_name: str, params: dict, risk: dict) -> str:
        if self.is_session_allowed(tool_name):
            return "allow"
        self.logger.info("Approval needed: %s %s", tool_name, params)
        return "deny"

    async def request_approval_async(self, tool_name: str, params: dict,
                                      risk: dict) -> str:
        return self.request_approval(tool_name, params, risk)
