from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

from codeforge.core.config import load_config
from codeforge.core.kernel import Kernel
from codeforge.core.orchestrator import Orchestrator, Phase
from codeforge.cli.shell import Shell
from codeforge.cli.renderer import Renderer
from codeforge.router.catalog import Catalog
from codeforge.router.intent import IntentEngine
from codeforge.router.skills.code_review import CodeReviewSkill
from codeforge.router.skills.code_generator import CodeGeneratorSkill
from codeforge.router.skills.debug import DebugSkill
from codeforge.router.skills.refactor import RefactorSkill
from codeforge.router.atomic_tools.file_ops import ReadFileTool, WriteFileTool, EditFileTool
from codeforge.router.atomic_tools.shell_ import BashTool
from codeforge.router.atomic_tools.search import GrepTool, GlobTool
from codeforge.memory.keeper import MemoryKeeper
from codeforge.security.guard import SecurityGuard
from codeforge.agent.engine import AgentEngine
from codeforge.agent.deepseek_engine import DeepSeekEngine
from codeforge.context.governor import ContextGovernor
from codeforge.core.logger import get_logger


def _strip_system(messages: list[dict]) -> list[dict]:
    """Remove system-role messages from a message list."""
    return [m for m in messages if m.get("role") != "system"]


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

    # Register tools
    for tool_cls in (ReadFileTool, WriteFileTool, EditFileTool, BashTool, GrepTool, GlobTool):
        catalog.register_tool(tool_cls())

    catalog.register_skill(CodeReviewSkill())
    catalog.register_skill(DebugSkill())
    catalog.register_skill(RefactorSkill())
    desktop = str(Path.home() / "Desktop")
    catalog.register_skill(CodeGeneratorSkill(desktop_path=desktop))
    intent_engine = IntentEngine(catalog)
    memory_keeper = MemoryKeeper(data_dir=config.data_dir)
    security_guard = SecurityGuard()

    governor = ContextGovernor()

    # Patch: inject tool-use best practices into system prompt
    _tool_prompt = (
        "\n\n=== Tool Use Best Practices ===\n"
        "1. When you call a tool, wait for the result before deciding the next action.\n"
        "2. After completing all necessary tool calls, ALWAYS give a final text response.\n"
        "3. Do not call tools after the task is done — just respond directly.\n"
        "4. If a tool returns an error, fix the issue and retry, or explain the limitation.\n"
        "5. Keep responses concise. Say what you did, not step-by-step internal reasoning.\n"
    )

    # Pick the right engine based on provider
    if config.provider == "deepseek":
        agent_engine = DeepSeekEngine(
            api_key=config.api_key,
            model=config.model,
            max_tokens=config.max_tokens,
        )
        logger.info("Using DeepSeek engine (model=%s)", config.model)
    else:
        agent_engine = AgentEngine(
            api_key=config.api_key,
            model=config.model,
            max_tokens=config.max_tokens,
        )
        logger.info("Using Anthropic engine (model=%s)", config.model)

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

    # Wire Phase 4: Context building
    async def build_context(result):
        skill = catalog.get_skill(result.skill_name)
        skill_prompt = skill.prompt_template if skill else ""
        memory_str = await memory_keeper.inject_into_context(result.user_query)

        ctx = await governor.build(
            skill_name=result.skill_name,
            skill_prompt=skill_prompt + _tool_prompt,
            user_query=result.user_query,
            memory_context=memory_str,
        )
        result.prompt = ctx["system"]
    orchestrator.register_hook(Phase.CONTEXT_BUILD, build_context)

    # Wire Phase 5: Execute — tool-use loop
    MAX_TOOL_ROUNDS = 25

    async def execute(result):
        if result.filtered or result.error:
            return
        try:
            tool_schemas = catalog.get_tool_schemas()
            messages = list(result.history)
            if not messages or messages[-1].get("role") != "user":
                messages.append({"role": "user", "content": result.user_query})
            else:
                messages[-1]["content"] = result.user_query

            from codeforge.agent.tool_monitor import ToolLoopMonitor
            monitor = ToolLoopMonitor()

            for _round in range(MAX_TOOL_ROUNDS):
                # 检测是否需要催促收尾
                if monitor.should_nudge():
                    messages.append({
                        "role": "user",
                        "content": monitor.nudge_message(),
                    })

                response = await agent_engine.send(
                    messages=messages,
                    system=result.prompt,
                    tools=tool_schemas if tool_schemas else None,
                )

                if not response.tool_calls:
                    result.response = response.content
                    result.history = _strip_system(messages) + [
                        {"role": "assistant", "content": response.content}
                    ]
                    return

                # Append assistant response with tool_calls to message history
                assistant_msg = {"role": "assistant", "content": response.content or None}
                # OpenAI format: tool_calls go on the assistant message
                assistant_msg["tool_calls"] = [
                    {
                        "id": tc["id"],
                        "type": tc.get("type", "function"),
                        "function": {
                            "name": tc["function"]["name"],
                            "arguments": tc["function"]["arguments"],
                        },
                    }
                    for tc in response.tool_calls
                ]
                messages.append(assistant_msg)

                # 记录本轮工具调用
                tool_list = [
                    (tc["function"]["name"], tc["function"]["arguments"])
                    for tc in response.tool_calls
                ]
                monitor.record_round(response.content or "", tool_list)

                # Process each tool call
                for tc in response.tool_calls:
                    tool_name = tc["function"]["name"]
                    try:
                        args = json.loads(tc["function"]["arguments"])
                    except json.JSONDecodeError:
                        args = {}

                    # 重复检测：同一工具+参数调多次则跳过
                    if monitor.check_repetition(tool_name, args):
                        logger.info("Skipping repeated tool call: %s %s", tool_name, args)
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tc["id"],
                            "content": "[Skipped — this tool was already called with the same parameters]",
                        })
                        continue

                    tool = catalog.get_tool(tool_name)
                    if not tool:
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tc["id"],
                            "content": f"Unknown tool: {tool_name}",
                        })
                        continue

                    # Security check (L1-L4)
                    check = await security_guard.check_tool(tool_name, args)
                    if check.decision == "block":
                        logger.info("Tool blocked by %s: %s", check.layer, check.reason)
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tc["id"],
                            "content": f"[Security {check.layer}] {check.reason}",
                        })
                        continue

                    # Execute tool
                    tool_result = await tool.execute(args)
                    logger.info("Tool %s → success=%s", tool_name, tool_result.success)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": tool_result.output if tool_result.success else f"Error: {tool_result.error}",
                    })

            # 兜圈检测：两轮输出完全一样则强制截断
            if monitor.is_stuck():
                logger.warning("LLM stuck in tool loop — forcing final response")
                result.response = (
                    "The assistant appeared to be cycling. "
                    "Here is the task result based on what was accomplished:\n"
                    + (messages[-1]["content"] if messages else "No output.")
                )
                result.history = _strip_system(messages) + [
                    {"role": "assistant", "content": result.response}
                ]
                return

            result.response = "Reached maximum tool call rounds without a final response."
            result.history = _strip_system(messages)
        except Exception as e:
            result.error = str(e)
            logger.error("Execute phase error: %s", e)
    orchestrator.register_hook(Phase.EXECUTE, execute)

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

    # Wire interactive L4 approval (prompts user in terminal)
    desktop_path = str(Path.home() / "Desktop")

    def approval_handler(tool_name: str, params: dict, risk: dict) -> str:
        # Auto-allow write_file/edit_file to desktop path
        if tool_name in ("write_file", "edit_file") and "path" in params:
            if params["path"].startswith(desktop_path):
                return "allow"
        renderer.display_status(
            f"⚠️  Tool '{tool_name}' needs approval "
            f"(risk: {risk.get('score', '?'):.2f}, {risk.get('category', '?')})"
        )
        print(f"   Params: {params}")
        ans = input("   Approve? (y/N/a=allow all): ").strip().lower()
        if ans == "a":
            return "allow_all"
        elif ans == "y":
            return "allow"
        return "deny"
    security_guard.set_approval_handler(approval_handler)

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
