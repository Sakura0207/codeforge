from __future__ import annotations

from codeforge.memory.models import ExecutionTrace, ReflectionNote
from codeforge.core.logger import get_logger


class Reflector:
    """Post-task reflection using heuristics."""

    def __init__(self) -> None:
        self.logger = get_logger("codeforge.memory.reflector")

    async def reflect(self, trace: ExecutionTrace) -> ReflectionNote:
        note = ReflectionNote(task_id=trace.task_id)

        if not trace.success and trace.errors:
            note.root_cause = trace.errors[0]
        elif trace.success and trace.token_usage > 10000:
            note.root_cause = "High token usage — consider context optimization"
        else:
            note.root_cause = "Task completed successfully"

        note.route_accuracy = "correct" if trace.success else "wrong"

        if trace.errors:
            note.lesson = f"Avoid: {trace.errors[0]}"
        else:
            note.lesson = f"Useful: {trace.routed_skill} works well for this type of query"

        note.tags = [trace.routed_skill]
        if trace.tool_calls:
            tools_used = {tc.tool_name for tc in trace.tool_calls}
            note.tags.extend(list(tools_used))

        self.logger.info("Reflected task %s: %s", trace.task_id, note.route_accuracy)
        return note
