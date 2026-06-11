from __future__ import annotations

import os
from pathlib import Path
from codeforge.core.logger import get_logger


class PlaceholderManager:
    def __init__(self) -> None:
        self.logger = get_logger("codeforge.context.placeholder")
        self._resolvers = {
            "{FILE_CONTENT}": self._resolve_file_content,
            "{MEMORY_FULL}": self._resolve_memory_full,
            "{CODEBASE_CONTEXT}": self._resolve_codebase,
            "{SAFETY_REPORT}": self._resolve_safety,
        }

    async def resolve(self, placeholder: str, context: dict) -> str:
        resolver = self._resolvers.get(placeholder)
        if resolver:
            return await resolver(context)
        return placeholder

    def resolve_sync(self, placeholder: str, context: dict) -> str:
        if placeholder in self._resolvers:
            return placeholder
        return placeholder

    async def _resolve_file_content(self, context: dict) -> str:
        path = context.get("path", "")
        if not path or not Path(path).exists():
            return ""
        return Path(path).read_text(encoding="utf-8")

    async def _resolve_memory_full(self, context: dict) -> str:
        entries = context.get("memory_entries", [])
        if not entries:
            return ""
        lines = []
        for e in entries[:3]:
            lines.append(f"- {e.summary}")
        return "\n".join(lines)

    async def _resolve_codebase(self, context: dict) -> str:
        return "Codebase context: " + context.get("codebase_summary", "")

    async def _resolve_safety(self, context: dict) -> str:
        report = context.get("safety_report", {})
        if not report:
            return ""
        return f"Risk: {report.get('score', 0)}, Category: {report.get('category', 'none')}"
