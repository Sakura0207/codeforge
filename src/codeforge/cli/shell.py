from __future__ import annotations

import asyncio
import sys

from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory

from codeforge.core.orchestrator import Orchestrator
from codeforge.core.logger import get_logger
from codeforge.cli.renderer import Renderer
from codeforge.cli.commands import CommandRegistry


class Shell:
    def __init__(self, orchestrator: Orchestrator, renderer: Renderer) -> None:
        self.logger = get_logger("codeforge.cli.shell")
        self._orchestrator = orchestrator
        self._renderer = renderer
        self._commands = CommandRegistry(self)
        self._history: list[dict] = []
        self._running = False
        try:
            self._session = PromptSession(
                history=FileHistory(".codeforge_history"),
                auto_suggest=AutoSuggestFromHistory(),
            )
        except Exception:
            self._session = None

    async def run(self) -> None:
        self._running = True
        while self._running:
            try:
                if self._session:
                    text = await self._session.prompt_async(">>> ")
                else:
                    text = input(">>> ")
            except (EOFError, KeyboardInterrupt):
                break

            if not text or not text.strip():
                continue

            if text.startswith("/"):
                try:
                    await self._commands.handle(text)
                except EOFError:
                    break
                continue

            result = await self._orchestrator.handle(text, history=self._history)
            self._history = result.history
            self._renderer.display(result)

    def stop(self) -> None:
        self._running = False
        self.logger.info("Shell stopping")
