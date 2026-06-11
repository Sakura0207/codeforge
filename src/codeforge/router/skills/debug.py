from codeforge.router.skills.base import Skill


class DebugSkill(Skill):
    @property
    def name(self) -> str: return "debug"

    @property
    def intent_triggers(self) -> list[str]:
        return ["debug", "bug", "修复", "fix", "broken", "error", "错误"]

    @property
    def description(self) -> str:
        return "Debug and fix issues in code"

    @property
    def required_tools(self) -> list[str]:
        return ["read_file", "grep", "glob", "bash", "edit_file"]

    @property
    def prompt_template(self) -> str:
        return """You are an expert debugger. Follow this process:
1. Understand the error/issue
2. Reproduce if possible
3. Find the root cause
4. Implement the fix
5. Verify the fix

Be thorough and explain your reasoning."""

    def compose(self, context: dict) -> list[dict]:
        return []
