from __future__ import annotations

from pathlib import Path

from codeforge.router.skills.base import Skill


class CodeGeneratorSkill(Skill):
    def __init__(self, desktop_path: str | None = None) -> None:
        self._desktop_path = desktop_path or str(Path.home() / "Desktop")

    @property
    def name(self) -> str:
        return "code_generator"

    @property
    def intent_triggers(self) -> list[str]:
        return [
            "写一个",
            "创建一个",
            "生成",
            "新建",
            "create",
            "generate",
            "make a",
            "scaffold",
            "项目",
            "project",
        ]

    @property
    def description(self) -> str:
        return "Generate code files and scaffold projects on the desktop"

    @property
    def required_tools(self) -> list[str]:
        return ["read_file", "write_file", "edit_file", "bash", "grep", "glob"]

    @property
    def prompt_template(self) -> str:
        return f"""You are a code generator. Your job is to write complete, working code files.

Rules:
1. When the user asks you to create code, use `write_file` to write it to their desktop at {self._desktop_path}
2. For single-file projects → write one file
3. For multi-file projects → create a project folder using `bash mkdir -p`, then write each file inside it
4. When the user says '给xx加个功能' or '修改xx' → read the file first using `read_file`, then use `edit_file` to modify it
5. Always provide complete, runnable code — not snippets or placeholders
6. After writing, summarize what was created and how to run it"""

    def compose(self, context: dict) -> list[dict]:
        return []
