from codeforge.router.skills.base import Skill


class RefactorSkill(Skill):
    @property
    def name(self) -> str: return "refactor"

    @property
    def intent_triggers(self) -> list[str]:
        return ["refactor", "重构", "重写", "rewrite", "improve", "clean up"]

    @property
    def description(self) -> str:
        return "Refactor code to improve structure, readability, and maintainability"

    @property
    def required_tools(self) -> list[str]:
        return ["read_file", "write_file", "edit_file", "grep", "bash"]

    @property
    def prompt_template(self) -> str:
        return """You are an expert in code refactoring. Follow these principles:
1. Preserve behavior — don't change what the code does
2. Improve readability and structure
3. Extract duplicate code
4. Improve naming and organization
5. Add type hints where appropriate
6. Keep changes minimal and focused"""

    def compose(self, context: dict) -> list[dict]:
        return []
