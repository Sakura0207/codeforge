from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

from codeforge.security.policy import SubAgentPolicy
from codeforge.core.logger import get_logger


class SubAgentStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"


@dataclass
class SubAgentTask:
    task_id: str
    role: str
    prompt: str
    policy: SubAgentPolicy
    status: SubAgentStatus = SubAgentStatus.PENDING
    result: str = ""
    error: str = ""
    token_usage: int = 0
    started_at: datetime | None = None
    completed_at: datetime | None = None


class Dispatcher:
    """Manages sub-agent lifecycle: create, run, monitor, collect results."""

    def __init__(self) -> None:
        self.logger = get_logger("codeforge.agent.dispatcher")
        self._tasks: dict[str, SubAgentTask] = {}

    async def dispatch(
        self,
        role: str,
        prompt: str,
        tools: list[str] | None = None,
    ) -> str:
        task_id = f"sa-{uuid.uuid4().hex[:8]}"
        policy = SubAgentPolicy.for_role(role)
        if tools:
            policy.allowed_tools = tools

        task = SubAgentTask(
            task_id=task_id,
            role=role,
            prompt=prompt,
            policy=policy,
            status=SubAgentStatus.RUNNING,
            started_at=datetime.now(),
        )
        self._tasks[task_id] = task

        self.logger.info(
            "Dispatching sub-agent %s (role=%s, tools=%s)",
            task_id, role, policy.allowed_tools,
        )

        try:
            result = await self._run_agent(
                prompt=prompt,
                tools=policy.allowed_tools,
                max_iter=policy.max_iterations,
            )
            task.result = result
            task.status = SubAgentStatus.COMPLETED
            return result
        except Exception as e:
            task.error = str(e)
            task.status = SubAgentStatus.FAILED
            self.logger.error("Sub-agent %s failed: %s", task_id, e)
            return f"Sub-agent failed: {e}"
        finally:
            task.completed_at = datetime.now()

    async def _run_agent(
        self, prompt: str, tools: list[str], max_iter: int
    ) -> str:
        from codeforge.agent.engine import AgentEngine
        engine = AgentEngine(api_key="", model="claude-sonnet-4-20250514")
        return await engine.execute(
            prompt=prompt,
            system=f"You are a {', '.join(tools)} specialist.",
        )

    def get_task(self, task_id: str) -> SubAgentTask | None:
        return self._tasks.get(task_id)

    def list_tasks(self) -> list[SubAgentTask]:
        return list(self._tasks.values())

    def abort(self, task_id: str) -> None:
        if task_id in self._tasks:
            self._tasks[task_id].status = SubAgentStatus.TIMEOUT
            self.logger.info("Aborted sub-agent %s", task_id)
