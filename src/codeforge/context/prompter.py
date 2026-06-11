from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class AssembledPrompt:
    system: str = ""
    messages: list[dict] = field(default_factory=list)
    tools: list[dict] = field(default_factory=list)
    token_estimate: int = 0


class Prompter:
    def assemble(
        self,
        system: str = "",
        skill_context: str = "",
        memory_context: str = "",
        history: str = "",
        placeholders: dict[str, str] | None = None,
        tool_schemas: list[dict] | None = None,
    ) -> AssembledPrompt:
        _placeholders = placeholders or {}

        system_parts = [system]
        if skill_context:
            system_parts.append(skill_context)
        if memory_context:
            system_parts.append(memory_context)
        full_system = "\n\n".join(system_parts)

        messages = []
        if history:
            messages.append({"role": "user", "content": history})

        for key, val in _placeholders.items():
            messages.append({"role": "user", "content": val})

        return AssembledPrompt(
            system=full_system,
            messages=messages,
            tools=tool_schemas or [],
            token_estimate=len(full_system) // 4 + sum(len(m["content"]) // 4 for m in messages),
        )
