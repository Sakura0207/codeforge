from __future__ import annotations

import asyncio
import sys

from codeforge.core.config import load_config
from codeforge.core.kernel import Kernel
from codeforge.core.orchestrator import Orchestrator, Phase
from codeforge.cli.shell import Shell
from codeforge.cli.renderer import Renderer
from codeforge.router.catalog import Catalog
from codeforge.router.intent import IntentEngine
from codeforge.router.skills.code_review import CodeReviewSkill
from codeforge.router.skills.debug import DebugSkill
from codeforge.router.skills.refactor import RefactorSkill
from codeforge.memory.keeper import MemoryKeeper
from codeforge.security.guard import SecurityGuard
from codeforge.core.logger import get_logger


def main() -> None:
    try:
        config = load_config({})
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    asyncio.run(_async_main(config))


async def _async_main(config) -> None:
    logger = get_logger("codeforge.main")
    kernel = Kernel(config)

    # --- Bootstrap services ---
    catalog = Catalog()
    catalog.register_skill(CodeReviewSkill())
    catalog.register_skill(DebugSkill())
    catalog.register_skill(RefactorSkill())
    intent_engine = IntentEngine(catalog)
    memory_keeper = MemoryKeeper(data_dir=config.data_dir)
    security_guard = SecurityGuard()

    orchestrator = Orchestrator()

    # Wire Phase 1: Pre-filter
    async def pre_filter(result):
        check = await security_guard.pre_filter(result.user_query)
        result.filtered = check.decision == "block"
        result.filter_reason = check.reason
    orchestrator.register_hook(Phase.PRE_FILTER, pre_filter)

    # Wire Phase 2: Memory retrieval
    async def memory_retrieve(result):
        memories = await memory_keeper.retrieve(result.user_query)
        result.memories = [{"id": e.id, "summary": e.summary} for e in memories]
    orchestrator.register_hook(Phase.MEMORY_RETRIEVE, memory_retrieve)

    # Wire Phase 3: Intent routing
    async def intent_route(result):
        intent = await intent_engine.route(result.user_query)
        result.skill_name = intent.effective_skill()
        result.skill_confidence = intent.confidence
    orchestrator.register_hook(Phase.INTENT_ROUTE, intent_route)

    # Wire Phase 6: Memory reflection
    async def memory_reflect(result):
        from codeforge.memory.models import ExecutionTrace
        if result.response:
            trace = ExecutionTrace(
                task_id="auto",
                user_query=result.user_query,
                routed_skill=result.skill_name,
                success=not bool(result.error),
                errors=[result.error] if result.error else [],
            )
            result.trace = {"task_id": "auto"}
            await memory_keeper.reflect_and_store(trace)
    orchestrator.register_hook(Phase.MEMORY_REFLECT, memory_reflect)

    renderer = Renderer()
    shell = Shell(orchestrator, renderer)

    await memory_keeper.boot()
    await kernel.boot()
    logger.info("CodeForge v0.1.0 ready")

    try:
        await shell.run()
    finally:
        await memory_keeper.shutdown()
        await kernel.shutdown()


if __name__ == "__main__":
    main()
