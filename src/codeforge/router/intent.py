from __future__ import annotations

from dataclasses import dataclass, field
from codeforge.router.catalog import Catalog
from codeforge.core.logger import get_logger


@dataclass
class IntentResult:
    skill_name: str
    confidence: float
    candidates: list[tuple[str, float]] = field(default_factory=list)
    fallback: bool = False

    def effective_skill(self) -> str:
        if self.confidence >= 0.7 and self.skill_name:
            return self.skill_name
        return "general_purpose"


class IntentEngine:
    def __init__(self, catalog: Catalog, threshold: float = 0.7) -> None:
        self.logger = get_logger("codeforge.router.intent")
        self._catalog = catalog
        self._threshold = threshold

    async def route(self, query: str) -> IntentResult:
        candidates: list[tuple[str, float]] = []

        for name, skill in self._catalog.get_all_skills().items():
            for trigger in skill.intent_triggers:
                if trigger.lower() in query.lower():
                    candidates.append((name, 0.8))
                    break

        if not candidates:
            for name in self._catalog.list_skills():
                candidates.append((name, 0.1))

        candidates.sort(key=lambda x: x[1], reverse=True)
        if candidates:
            best_name, best_score = candidates[0]
            self.logger.info(
                "Routed '%s' -> %s (%.2f)", query, best_name, best_score
            )
            return IntentResult(
                skill_name=best_name,
                confidence=best_score,
                candidates=candidates,
                fallback=best_score < self._threshold,
            )

        return IntentResult(
            skill_name="", confidence=0.0, fallback=True
        )
