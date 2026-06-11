from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum


class RiskLevel(Enum):
    SAFE = "safe"
    READONLY = "readonly"
    WRITE = "write"
    DANGEROUS = "dangerous"


@dataclass
class ToolResult:
    success: bool
    output: str = ""
    error: str = ""
    data: dict | None = None


class AtomicTool(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def description(self) -> str: ...

    @property
    @abstractmethod
    def schema(self) -> dict: ...

    @property
    @abstractmethod
    def risk_level(self) -> RiskLevel: ...

    @property
    @abstractmethod
    def requires_approval(self) -> bool: ...

    @abstractmethod
    async def execute(self, params: dict) -> ToolResult: ...
