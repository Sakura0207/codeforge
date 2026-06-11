from codeforge.router.skills.base import Skill


class CodeReviewSkill(Skill):
    @property
    def name(self) -> str: return "code_review"

    @property
    def intent_triggers(self) -> list[str]:
        return ["review", "审查", "检查代码", "code review", "review this"]

    @property
    def description(self) -> str:
        return "Review code for bugs, security issues, and style problems"

    @property
    def required_tools(self) -> list[str]:
        return ["read_file", "grep", "glob"]

    @property
    def prompt_template(self) -> str:
        return """You are an expert code reviewer. Review the code for:
1. Bugs and logic errors
2. Security vulnerabilities
3. Performance issues
4. Code style and maintainability
5. Missing tests

Provide a structured report with severity levels."""

    def compose(self, context: dict) -> list[dict]:
        return []
