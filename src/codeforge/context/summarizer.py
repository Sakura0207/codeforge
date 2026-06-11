from __future__ import annotations

from dataclasses import dataclass, field
from codeforge.core.logger import get_logger


@dataclass
class CompressedHistory:
    recent: list[dict] = field(default_factory=list)
    summary: str = ""
    original_count: int = 0
    compressed_count: int = 0


class Summarizer:
    def __init__(self) -> None:
        self.logger = get_logger("codeforge.context.summarizer")

    def compress(self, history: list[dict], target_tokens: int = 100) -> CompressedHistory:
        original_count = len(history)

        if len(history) <= 3:
            return CompressedHistory(
                recent=history,
                summary="",
                original_count=original_count,
                compressed_count=original_count,
            )

        recent = history[-3:]
        older = history[:-3]

        user_msgs = [m for m in older if m.get("role") == "user"]
        topics = []
        for m in user_msgs:
            content = m.get("content", "")
            words = content.split()[:5]
            topics.append(" ".join(words))

        summary = (
            f"Earlier conversation: {len(user_msgs)} user messages. "
            f"Topics: {'; '.join(topics)}."
        )

        self.logger.info(
            "Compressed %d -> %d messages + summary (%d chars)",
            original_count, len(recent), len(summary),
        )

        return CompressedHistory(
            recent=recent,
            summary=summary,
            original_count=original_count,
            compressed_count=len(recent) + 1,
        )
