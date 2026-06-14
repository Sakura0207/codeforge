from __future__ import annotations

import json
from dataclasses import dataclass


@dataclass
class ToolRoundRecord:
    """One round of tool calls from the LLM."""
    assistant_content: str
    tool_calls: list[tuple[str, str]]  # [(tool_name, json_args), ...]


class ToolLoopMonitor:
    """Monitors LLM tool-use loop health.

    Three detectors:
    1. NudgeDetector — LLM makes many tool-only rounds without final response
    2. RepeatDetector — LLM calls same tool+params repeatedly
    3. StuckDetector — LLM produces identical output across consecutive rounds
    """

    def __init__(
        self,
        nudge_after: int = 5,
        repeat_limit: int = 3,
    ) -> None:
        if nudge_after < 1:
            raise ValueError("nudge_after must be >= 1")
        if repeat_limit < 1:
            raise ValueError("repeat_limit must be >= 1")
        self._nudge_after = nudge_after
        self._repeat_limit = repeat_limit
        self._rounds: list[ToolRoundRecord] = []
        self._call_log: dict[str, int] = {}
        self._has_nudged = False

    def record_round(
        self,
        content: str,
        tool_calls: list[tuple[str, str]],
    ) -> None:
        """Record one round of LLM output for subsequent analysis."""
        self._rounds.append(ToolRoundRecord(content, tool_calls))

    def should_nudge(self) -> bool:
        """Check if LLM has been making tool-only calls without finalising.

        Returns True once when the last N rounds all had empty/none content.
        Subsequent calls return False to avoid repeated nudging.
        """
        if self._has_nudged:
            return False
        if len(self._rounds) < self._nudge_after:
            return False
        recent = self._rounds[-self._nudge_after:]
        if all(not r.assistant_content for r in recent):
            self._has_nudged = True
            return True
        return False

    def check_repetition(self, tool_name: str, params: dict) -> bool:
        """Check if this tool+params pair has been called too many times.

        Increments the internal counter for this (tool, params) pair
        and returns True if the count reaches the repeat_limit.
        """
        key = f"{tool_name}:{json.dumps(params, sort_keys=True)}"
        self._call_log[key] = self._call_log.get(key, 0) + 1
        return self._call_log[key] >= self._repeat_limit

    def is_stuck(self) -> bool:
        """Check if the last two LLM rounds are identical.

        Compares both assistant_content and the complete tool_calls list.
        Returns True only when both match exactly.
        """
        if len(self._rounds) < 2:
            return False
        r1 = self._rounds[-2]
        r2 = self._rounds[-1]
        return r1.assistant_content == r2.assistant_content and r1.tool_calls == r2.tool_calls

    @staticmethod
    def nudge_message() -> str:
        return (
            "[System Notice] You have been using tools for multiple rounds "
            "without giving a final response. Please finish the current task "
            "and respond directly."
        )
