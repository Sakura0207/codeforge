from __future__ import annotations

from codeforge.router.atomic_tools.base import AtomicTool
from codeforge.router.skills.base import Skill
from codeforge.core.logger import get_logger


class Catalog:
    def __init__(self) -> None:
        self.logger = get_logger("codeforge.router.catalog")
        self._tools: dict[str, AtomicTool] = {}
        self._skills: dict[str, Skill] = {}
        self._embedding_index: dict[str, list[float]] = {}

    def register_tool(self, tool: AtomicTool) -> None:
        self._tools[tool.name] = tool
        self.logger.info("Tool registered: %s", tool.name)

    def register_skill(self, skill: Skill) -> None:
        self._skills[skill.name] = skill
        self.logger.info("Skill registered: %s", skill.name)

    def get_tool(self, name: str) -> AtomicTool | None:
        return self._tools.get(name)

    def get_skill(self, name: str) -> Skill | None:
        return self._skills.get(name)

    def list_tools(self) -> list[str]:
        return list(self._tools.keys())

    def list_skills(self) -> list[str]:
        return list(self._skills.keys())

    def get_tool_schemas(self) -> list[dict]:
        return [t.schema for t in self._tools.values()]

    def get_all_skills(self) -> dict[str, Skill]:
        return dict(self._skills)

    def build_index(self, embedder: callable) -> None:
        for name, skill in self._skills.items():
            text = f"{skill.name}: {skill.description} {' '.join(skill.intent_triggers)}"
            self._embedding_index[name] = embedder(text)
        self.logger.info("Index built for %d skills", len(self._skills))
