from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class KnowledgeType(Enum):
    SKILL_SUPPLEMENT = "skill_supplement"
    PATTERN = "pattern"
    WARNING = "warning"


@dataclass
class ToolCallRecord:
    tool_name: str
    params: dict
    result: str
    success: bool
    duration_ms: float = 0.0


@dataclass
class ExecutionTrace:
    task_id: str
    user_query: str
    routed_skill: str
    tool_calls: list[ToolCallRecord] = field(default_factory=list)
    final_result: str = ""
    token_usage: int = 0
    success: bool = True
    errors: list[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ReflectionNote:
    task_id: str
    root_cause: str = ""
    route_accuracy: str = "correct"
    lesson: str = ""
    tags: list[str] = field(default_factory=list)


@dataclass
class KnowledgeEntry:
    id: str
    type: KnowledgeType
    summary: str
    context: str
    embedding: list[float] | None = None
    source_task_id: str = ""
    trigger_keywords: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    reuse_count: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: datetime | None = None
