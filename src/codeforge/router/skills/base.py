from __future__ import annotations

from abc import ABC, abstractmethod


class Skill(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def intent_triggers(self) -> list[str]: ...

    @property
    @abstractmethod
    def description(self) -> str: ...

    @property
    @abstractmethod
    def required_tools(self) -> list[str]: ...

    @property
    @abstractmethod
    def prompt_template(self) -> str: ...

    @abstractmethod
    def compose(self, context: dict) -> list[dict]: ...
