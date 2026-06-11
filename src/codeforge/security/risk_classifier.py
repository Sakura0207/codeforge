from __future__ import annotations

from dataclasses import dataclass

from codeforge.core.logger import get_logger


@dataclass
class RiskReport:
    score: float = 0.0
    category: str = "unknown"
    reason: str = ""


class RiskClassifier:
    """L3: Heuristic risk scoring based on operation context."""

    def __init__(self, threshold: float = 0.7) -> None:
        self._threshold = threshold
        self.logger = get_logger("codeforge.security.risk_classifier")

    def classify(self, tool_name: str, params: dict) -> RiskReport:
        score = 0.0
        reasons = []

        tool_risks = {
            "read_file": 0.1,
            "grep": 0.05,
            "glob": 0.05,
            "write_file": 0.4,
            "edit_file": 0.3,
            "bash": 0.5,
        }
        score += tool_risks.get(tool_name, 0.2)

        if tool_name == "bash":
            cmd = params.get("command", "")
            if any(w in cmd.lower() for w in ["rm", "delete", "remove", "drop"]):
                score += 0.3
                reasons.append("destructive command")
            if "prod" in cmd.lower() or "production" in cmd.lower():
                score += 0.2
                reasons.append("production system")

        path = params.get("path", "")
        if "prod" in path.lower() or "production" in path.lower():
            score += 0.2
            reasons.append("production path")
        if "../" in path:
            score += 0.15
            reasons.append("path traversal")

        score = min(score, 1.0)

        if score >= self._threshold:
            category = "high"
        elif score >= 0.4:
            category = "medium"
        else:
            category = "low"

        self.logger.info("Risk: %s=%.2f (%s)", tool_name, score, category)
        return RiskReport(
            score=score,
            category=category,
            reason="; ".join(reasons) if reasons else "routine operation",
        )
