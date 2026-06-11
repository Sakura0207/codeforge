from __future__ import annotations

from dataclasses import dataclass, field
from codeforge.core.logger import get_logger


@dataclass
class CacheSegment:
    name: str
    content: str
    cache_control: bool = False


class CacheManager:
    def __init__(self) -> None:
        self.logger = get_logger("codeforge.context.cache")
        self._stats: dict[str, dict] = {}

    def record_hit(self, segment: str) -> None:
        if segment not in self._stats:
            self._stats[segment] = {"hits": 0, "misses": 0}
        self._stats[segment]["hits"] += 1

    def record_miss(self, segment: str) -> None:
        if segment not in self._stats:
            self._stats[segment] = {"hits": 0, "misses": 0}
        self._stats[segment]["misses"] += 1

    def get_stats(self) -> dict:
        return dict(self._stats)

    def get_hit_rate(self) -> float:
        total_hits = sum(s["hits"] for s in self._stats.values())
        total = total_hits + sum(s["misses"] for s in self._stats.values())
        return total_hits / total if total > 0 else 0.0

    def build_cache_control_headers(self, segments: list[CacheSegment]) -> list[dict]:
        result = []
        for seg in segments:
            entry = {"type": "text", "text": seg.content}
            if seg.cache_control:
                entry["cache_control"] = {"type": "ephemeral"}
            result.append(entry)
        return result
