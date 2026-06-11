from __future__ import annotations

import os

from codeforge.core.logger import get_logger


class CommandRegistry:
    def __init__(self, shell) -> None:
        self._shell = shell
        self.logger = get_logger("codeforge.cli.commands")
        self._commands = {
            "/help": self._help,
            "/exit": self._exit,
            "/clear": self._clear,
            "/model": self._model,
            "/memory": self._memory,
            "/skills": self._skills,
            "/tools": self._tools,
        }

    def get_descriptions(self) -> dict:
        return {
            "/help": "显示帮助信息",
            "/exit": "退出 CodeForge",
            "/clear": "清屏",
            "/model": "切换模型 (opus/sonnet/haiku)",
            "/memory": "记忆管理 (list/search/purge)",
            "/skills": "列出可用 Skill",
            "/tools": "列出原子 Tool",
        }

    async def handle(self, text: str) -> None:
        parts = text.strip().split(maxsplit=1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""

        handler = self._commands.get(cmd)
        if handler:
            await handler(args)
        else:
            print(f"未知命令: {cmd}. 输入 /help 查看可用命令。")

    async def _help(self, args: str) -> None:
        from codeforge.cli.renderer import Renderer
        Renderer().display_help(self.get_descriptions())

    async def _exit(self, args: str) -> None:
        self._shell.stop()
        raise EOFError()

    async def _clear(self, args: str) -> None:
        os.system("cls" if os.name == "nt" else "clear")

    async def _model(self, args: str) -> None:
        if args:
            print(f"Model set to: {args}")
        else:
            print("Usage: /model <model_name>")

    async def _memory(self, args: str) -> None:
        if args == "list":
            print("记忆条目: (待集成 MemoryKeeper)")
        elif args.startswith("search"):
            print("搜索: (待集成 MemoryKeeper)")
        else:
            print("Usage: /memory list | search <query> | purge")

    async def _skills(self, args: str) -> None:
        print("可用 Skills: code_review, debug, refactor")

    async def _tools(self, args: str) -> None:
        print("可用 Tools: read_file, write_file, edit_file, bash, grep, glob")
