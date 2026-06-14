from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Any

from codeforge.core.logger import get_logger


class Phase(IntEnum):
    PRE_FILTER = 1
    MEMORY_RETRIEVE = 2
    INTENT_ROUTE = 3
    CONTEXT_BUILD = 4
    EXECUTE = 5
    MEMORY_REFLECT = 6


@dataclass
class PhaseResult:
    user_query: str
    filtered: bool = False
    filter_reason: str = ""
    memories: list[dict] = field(default_factory=list)
    skill_name: str = ""
    skill_confidence: float = 0.0
    prompt: str = ""
    response: str = ""
    trace: dict | None = None
    error: str = ""
    history: list[dict] = field(default_factory=list)


class Orchestrator:
    def __init__(self) -> None:
        self.logger = get_logger("codeforge.orchestrator")
        self._hooks: dict[Phase, list] = {
            phase: [] for phase in Phase
        }

    def register_hook(self, phase: Phase, handler: callable) -> None:
        self._hooks[phase].append(handler)

    async def handle(self, user_query: str, history: list[dict] | None = None) -> PhaseResult:
        result = PhaseResult(user_query=user_query)
        if history:
            result.history = history

        for phase in Phase:
            self.logger.info("Phase %s: %s", phase.value, phase.name)
            for handler in self._hooks[phase]:
                try:
                    await handler(result)
                except Exception as e:
                    self.logger.error("Phase %s error: %s", phase.name, e)
                    result.error = str(e)
                    if phase == Phase.PRE_FILTER:
                        result.filtered = True
                        result.filter_reason = str(e)
                    break
            if result.error and phase < Phase.EXECUTE:
                break

        return result
