from __future__ import annotations

from codeforge.context.budget import TokenBudget
from codeforge.context.cache import CacheManager, CacheSegment
from codeforge.context.prompter import Prompter
from codeforge.context.placeholder import PlaceholderManager
from codeforge.context.summarizer import Summarizer
from codeforge.core.logger import get_logger


class ContextGovernor:
    """Builds four-segment context with cache optimization."""

    def __init__(self) -> None:
        self.logger = get_logger("codeforge.context.governor")
        self._budget = TokenBudget()
        self._cache = CacheManager()
        self._prompter = Prompter()
        self._placeholder = PlaceholderManager()
        self._summarizer = Summarizer()

    async def build(
        self,
        skill_name: str,
        skill_prompt: str,
        user_query: str,
        memory_context: str = "",
        history: list[dict] | None = None,
        tool_schemas: list[dict] | None = None,
    ) -> dict:
        _history = history or []

        # Segment A: IMMUTABLE — system + skill
        seg_a_content = (
            f"You are CodeForge, an AI coding agent.\n"
            f"Current skill: {skill_name}\n"
            f"{skill_prompt}"
        )
        seg_a = CacheSegment(name="A", content=seg_a_content, cache_control=True)

        # Segment B: SEMI-STABLE — memory
        seg_b_content = memory_context
        seg_b = CacheSegment(name="B", content=seg_b_content, cache_control=bool(memory_context))

        # Segment C: VOLATILE — history
        compressed = self._summarizer.compress(_history)
        seg_c_content = compressed.summary + "\n" + "\n".join(
            f"{m['role']}: {m['content']}" for m in compressed.recent
        )
        seg_c = CacheSegment(name="C", content=seg_c_content, cache_control=False)

        # Segment D: PLACEHOLDER
        seg_d_content = await self._placeholder.resolve(
            "{FILE_CONTENT}", {"path": ""}
        )

        segments = [seg_a, seg_b, seg_c]
        cache_headers = self._cache.build_cache_control_headers(segments)

        self._cache.record_hit("A")
        if memory_context:
            self._cache.record_hit("B")
        else:
            self._cache.record_miss("B")

        alloc = self._budget.allocate(
            a_size=len(seg_a_content),
            b_size=len(seg_b_content),
            c_size=len(seg_c_content),
        )

        self.logger.info(
            "Context built: A=%d B=%d C=%d D=%d (total %d)",
            alloc.a_allowed, alloc.b_allowed, alloc.c_allowed,
            alloc.d_allowed, alloc.total_used,
        )

        assembled = self._prompter.assemble(
            system=seg_a_content,
            skill_context="",
            memory_context=seg_b_content,
            history=seg_c_content,
            placeholders={"{FILE_CONTENT}": seg_d_content} if seg_d_content else None,
            tool_schemas=tool_schemas,
        )

        return {
            "system": assembled.system,
            "messages": assembled.messages,
            "tools": assembled.tools,
            "cache_headers": cache_headers,
            "budget": alloc,
        }
