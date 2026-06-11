from __future__ import annotations

from dataclasses import dataclass, field

from codeforge.security.rule_filter import RuleFilter
from codeforge.security.tool_selfcheck import ToolSelfCheck
from codeforge.security.risk_classifier import RiskClassifier, RiskReport
from codeforge.security.approval import ApprovalGate
from codeforge.security.policy import SecurityPolicy
from codeforge.core.logger import get_logger


@dataclass
class ToolCheckResult:
    decision: str  # "allow" | "block" | "approve"
    layer: str = ""
    reason: str = ""
    risk: RiskReport | None = None


class SecurityGuard:
    """Orchestrates L1-L4 security checks."""

    def __init__(self, policy: SecurityPolicy | None = None) -> None:
        self._policy = policy or SecurityPolicy()
        self._rule_filter = RuleFilter(self._policy)
        self._tool_selfcheck = ToolSelfCheck()
        self._risk_classifier = RiskClassifier(self._policy.risk_threshold)
        self._approval_gate = ApprovalGate(self._policy.approval_timeout)
        self.logger = get_logger("codeforge.security.guard")

    async def pre_filter(self, text: str) -> ToolCheckResult:
        """Phase 1: Check raw user input."""
        result = self._rule_filter.check_command(text)
        if result.decision == "block":
            return ToolCheckResult(
                decision="block", layer="L1",
                reason=f"Input blocked: {result.reason}",
            )
        return ToolCheckResult(decision="allow", layer="L1")

    async def check_tool(self, tool_name: str, params: dict) -> ToolCheckResult:
        """Full L1-L4 check on a tool call."""

        # L1: Rule filter
        if tool_name == "bash":
            l1 = self._rule_filter.check_command(params.get("command", ""))
            if l1.decision == "block":
                return ToolCheckResult(decision="block", layer="L1", reason=l1.reason)
        if "path" in params:
            l1 = self._rule_filter.check_file_access(params["path"])
            if l1.decision == "block":
                return ToolCheckResult(decision="block", layer="L1", reason=l1.reason)

        # L2: Tool self-check
        l2 = self._tool_selfcheck.check(tool_name, params)
        if l2 == "suspicious":
            self.logger.info("L2 suspicious: %s", tool_name)

        # L3: Risk classification
        risk = self._risk_classifier.classify(tool_name, params)

        if risk.score >= self._policy.risk_threshold:
            # L4: Human approval
            approval = await self._approval_gate.request_approval_async(
                tool_name, params,
                {"score": risk.score, "category": risk.category, "reason": risk.reason},
            )
            if approval in ("allow", "allow_all"):
                if approval == "allow_all":
                    self._approval_gate.add_session_allow(tool_name)
                return ToolCheckResult(
                    decision="allow", layer="L4",
                    risk=risk, reason="Human approved",
                )
            return ToolCheckResult(
                decision="block", layer="L4",
                risk=risk, reason="Human denied",
            )

        return ToolCheckResult(decision="allow", layer="L3", risk=risk)
