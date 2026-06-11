# CodeForge Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a fully functional AI Coding Agent CLI with four subsystems (Router, Memory, Context, Security) and multi-agent collaboration.

**Architecture:** Microkernel+ pattern — `core.kernel` handles lifecycle, `core.orchestrator` coordinates 6-phase request lifecycle, 6 service packages (router/memory/context/security/agent/cli) each own one responsibility with no lateral dependencies.

**Tech Stack:** Python 3.12+, Claude SDK (`anthropic`), `prompt_toolkit`, `rich`, `pygments`, `chromadb` (embedded), `sqlite3`, `pydantic`, `pytest-asyncio`

---

## File Structure

All source under `src/codeforge/`. Tests mirror the structure under `tests/`.

```
codeforge/
├── pyproject.toml
├── src/codeforge/
│   ├── __init__.py              # version
│   ├── cli/
│   │   ├── __init__.py
│   │   ├── main.py              # entry: def main()
│   │   ├── shell.py             # Shell class (prompt_toolkit loop)
│   │   ├── renderer.py          # Renderer class (rich output)
│   │   └── commands.py          # built-in /command handlers
│   ├── core/
│   │   ├── __init__.py
│   │   ├── kernel.py            # Kernel: boot/shutdown/service registry
│   │   ├── orchestrator.py      # Orchestrator: 6-phase lifecycle
│   │   ├── config.py            # Config: pydantic + TOML loading
│   │   └── logger.py            # Logger: structlog wrapper
│   ├── router/
│   │   ├── __init__.py
│   │   ├── intent.py            # IntentEngine: recall + rerank
│   │   ├── catalog.py           # Catalog: registry + index build
│   │   ├── atomic_tools/
│   │   │   ├── __init__.py
│   │   │   ├── base.py          # AtomicTool ABC
│   │   │   ├── file_ops.py      # ReadFileTool, WriteFileTool, EditFileTool
│   │   │   ├── shell_.py        # BashTool
│   │   │   └── search.py        # GrepTool, GlobTool
│   │   └── skills/
│   │       ├── __init__.py
│   │       ├── base.py          # Skill ABC
│   │       ├── code_review.py   # CodeReviewSkill
│   │       ├── debug.py         # DebugSkill
│   │       └── refactor.py      # RefactorSkill
│   ├── memory/
│   │   ├── __init__.py
│   │   ├── keeper.py            # MemoryKeeper: five-phase orchestration
│   │   ├── store.py             # Store: SQLite + ChromaDB
│   │   ├── reflector.py         # Reflector: post-task reflection
│   │   ├── refiner.py           # Refiner: trace → KnowledgeEntry
│   │   ├── embedder.py          # Embedder: text → vector
│   │   ├── retriever.py         # Retriever: dual-channel recall
│   │   └── models.py            # ExecutionTrace, KnowledgeEntry, etc.
│   ├── context/
│   │   ├── __init__.py
│   │   ├── governor.py          # ContextGovernor: four-segment builder
│   │   ├── summarizer.py        # Summarizer: history compression
│   │   ├── placeholder.py       # PlaceholderManager: lazy loading
│   │   ├── budget.py            # TokenBudget: allocation + reserve
│   │   ├── prompter.py          # Prompter: prompt assembly
│   │   └── cache.py             # CacheManager: cache_control markers
│   ├── security/
│   │   ├── __init__.py
│   │   ├── guard.py             # SecurityGuard: L1-L4 orchestration
│   │   ├── rule_filter.py       # L1: RuleFilter
│   │   ├── tool_selfcheck.py    # L2: ToolSelfCheck
│   │   ├── risk_classifier.py   # L3: RiskClassifier
│   │   ├── approval.py          # L4: ApprovalGate
│   │   └── policy.py            # SecurityPolicy model
│   └── agent/
│       ├── __init__.py
│       ├── engine.py            # AgentEngine: Claude SDK wrapper + tool loop
│       ├── dispatcher.py        # Dispatcher: sub-agent lifecycle
│       ├── tool_executor.py     # ToolExecutor: run tool + collect result
│       └── stream.py            # StreamHandler: SSE/streaming response
├── tests/
│   ├── conftest.py              # shared fixtures: fake_kernel, fake_anthropic
│   ├── unit/
│   │   ├── test_config.py
│   │   ├── test_kernel.py
│   │   ├── test_orchestrator.py
│   │   ├── test_catalog.py
│   │   ├── test_intent.py
│   │   ├── test_tool_base.py
│   │   ├── test_store.py
│   │   ├── test_retriever.py
│   │   ├── test_budget.py
│   │   ├── test_rule_filter.py
│   │   └── test_security_guard.py
│   └── integration/
│       └── test_full_flow.py
├── data/memory/                 # runtime data (gitignored)
├── docs/
│   ├── architecture.md
│   └── superpowers/specs/2026-06-11-codeforge-design.md
```

---

## Phase 1: Core Skeleton + Agent Engine Foundation

Build the project scaffolding, core lifecycle infrastructure, and a minimal agent engine that can call Claude. Outcome: `codeforge` CLI boots, connects to Claude, accepts input, echoes response.

### Task 1.1: Project Scaffolding

**Files:**
- Create: `pyproject.toml`
- Create: `src/codeforge/__init__.py`
- Create: `README.md`
- Create: `.gitignore`

- [ ] **Step 1: Create pyproject.toml**

```toml
[build-system]
requires = ["setuptools>=68.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "codeforge"
version = "0.1.0"
description = "AI Coding Agent CLI — Forge code with intelligence"
requires-python = ">=3.12"
dependencies = [
    "anthropic>=0.60.0",
    "prompt_toolkit>=3.0.0",
    "rich>=13.0.0",
    "pygments>=2.15.0",
    "chromadb>=0.5.0",
    "pydantic>=2.0.0",
    "pydantic-settings>=2.0.0",
]

[project.scripts]
codeforge = "codeforge.cli.main:main"

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"
```

- [ ] **Step 2: Create src/codeforge/__init__.py**

```python
__version__ = "0.1.0"
```

- [ ] **Step 3: Create .gitignore**

```
__pycache__/
*.pyc
.venv/
data/memory/
data/logs/
*.egg-info/
dist/
build/
```

- [ ] **Step 4: Create README.md (minimal)**

```markdown
# CodeForge

AI Coding Agent CLI — Forge code with intelligence.

## Quick Start

```bash
pip install -e .
export ANTHROPIC_API_KEY=sk-...
codeforge
```
```

- [ ] **Step 5: Create data directories and init git**

```bash
mkdir -p src/codeforge src/codeforge/cli src/codeforge/core src/codeforge/router/atomic_tools src/codeforge/router/skills src/codeforge/memory src/codeforge/context src/codeforge/security src/codeforge/agent tests/unit tests/integration tests/fixtures data/memory data/logs
touch src/codeforge/cli/__init__.py src/codeforge/core/__init__.py src/codeforge/router/__init__.py src/codeforge/router/atomic_tools/__init__.py src/codeforge/router/skills/__init__.py src/codeforge/memory/__init__.py src/codeforge/context/__init__.py src/codeforge/security/__init__.py src/codeforge/agent/__init__.py
git init
git add -A && git commit -m "chore: initial scaffold"
```

### Task 1.2: Config Module

**Files:**
- Create: `src/codeforge/core/config.py`
- Test: `tests/unit/test_config.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_config.py
import pytest
from codeforge.core.config import Config, load_config

def test_config_defaults():
    cfg = load_config({})
    assert cfg.model == "claude-sonnet-4-20250514"
    assert cfg.max_tokens == 4096
    assert cfg.workspace is not None

def test_config_from_env_overrides(monkeypatch):
    monkeypatch.setenv("CODEFORGE_MODEL", "claude-opus-4-8")
    cfg = load_config({})
    assert cfg.model == "claude-opus-4-8"

def test_config_api_key_required():
    with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
        load_config({"api_key": ""})
```

- [ ] **Step 2: Run test → fail**

Run: `cd /path/to/codeforge && python -m pytest tests/unit/test_config.py -v`
Expected: ImportError or ModuleNotFoundError

- [ ] **Step 3: Write implementation**

```python
# src/codeforge/core/config.py
from __future__ import annotations

import os
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CODEFORGE_",
        env_file=".env",
        extra="ignore",
    )

    # LLM
    api_key: str = ""
    model: str = "claude-sonnet-4-20250514"
    max_tokens: int = 4096
    max_context_tokens: int = 200_000
    reserve_output_tokens: int = 16_000

    # Workspace
    workspace: str = str(Path.cwd())
    data_dir: str = str(Path.home() / ".codeforge" / "data")

    # Router
    router_recall_top_k: int = 20
    router_recall_threshold: float = 0.5
    router_rerank_threshold: float = 0.7

    # Memory
    memory_retrieve_k: int = 5
    memory_similarity_threshold: float = 0.6

    # Security
    risk_threshold: float = 0.7
    approval_timeout: int = 120

    # Logging
    log_level: str = "INFO"
    log_file: str = ""


def load_config(overrides: dict | None = None) -> Config:
    """Load config from env vars + .env file, apply overrides."""
    cfg = Config()
    if overrides:
        for k, v in overrides.items():
            if hasattr(cfg, k) and v:
                setattr(cfg, k, v)
    if not cfg.api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY not set. Set the env var or pass api_key in config."
        )
    return cfg
```

- [ ] **Step 4: Run test → pass**

Run: `python -m pytest tests/unit/test_config.py -v`
Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add src/codeforge/core/config.py tests/unit/test_config.py
git commit -m "feat(core): Config with pydantic-settings"
```

### Task 1.3: Logger Module

**Files:**
- Create: `src/codeforge/core/logger.py`
- Test: `tests/unit/test_logger.py` (lightweight — just verify it logs without error)

- [ ] **Step 1: Write test**

```python
# tests/unit/test_logger.py
import logging
from codeforge.core.logger import get_logger

def test_get_logger_returns_logger():
    logger = get_logger("test")
    assert logger is not None
    assert logger.name == "test"

def test_logger_writes_to_propagate(caplog):
    caplog.set_level(logging.INFO)
    logger = get_logger("test_logger_writes")
    logger.info("hello world")
    assert any("hello world" in rec.message for rec in caplog.records)
```

- [ ] **Step 2: Run test → fail**

- [ ] **Step 3: Write implementation**

```python
# src/codeforge/core/logger.py
from __future__ import annotations

import logging
import sys

_LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
_DATE_FORMAT = "%H:%M:%S"


def get_logger(name: str, level: str = "INFO") -> logging.Logger:
    """Get a structured logger with consistent formatting."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger  # already configured

    logger.setLevel(level.upper())
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter(_LOG_FORMAT, _DATE_FORMAT))
    logger.addHandler(handler)
    return logger
```

- [ ] **Step 4: Run test → pass**

- [ ] **Step 5: Commit**

```bash
git add src/codeforge/core/logger.py tests/unit/test_logger.py
git commit -m "feat(core): structured logger"
```

### Task 1.4: Kernel — Lifecycle Manager

**Files:**
- Create: `src/codeforge/core/kernel.py`
- Test: `tests/unit/test_kernel.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_kernel.py
import pytest
from codeforge.core.kernel import Kernel, Service

class FakeService(Service):
    def __init__(self):
        self.booted = False
        self.shutdown_called = False

    @property
    def name(self) -> str:
        return "fake"

    async def boot(self) -> None:
        self.booted = True

    async def shutdown(self) -> None:
        self.shutdown_called = True

@pytest.mark.asyncio
async def test_kernel_register_and_boot():
    kernel = Kernel()
    svc = FakeService()
    kernel.register(svc)
    assert kernel.get_service("fake") is svc

@pytest.mark.asyncio
async def test_kernel_boot_shutdown_order():
    kernel = Kernel()
    svc = FakeService()
    kernel.register(svc)
    await kernel.boot()
    assert svc.booted
    assert not svc.shutdown_called
    await kernel.shutdown()
    assert svc.shutdown_called
```

- [ ] **Step 2: Run test → fail**

- [ ] **Step 3: Write implementation**

```python
# src/codeforge/core/kernel.py
from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from typing import Any

from codeforge.core.config import Config, load_config
from codeforge.core.logger import get_logger


class Service(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @abstractmethod
    async def boot(self) -> None:
        ...

    async def shutdown(self) -> None:
        pass  # optional


class Kernel:
    def __init__(self, config: Config | None = None) -> None:
        self.config = config or load_config({})
        self.logger = get_logger("codeforge.kernel", self.config.log_level)
        self._services: dict[str, Service] = {}
        self._boot_order: list[str] = []

    def register(self, service: Service) -> None:
        self._services[service.name] = service

    def get_service(self, name: str) -> Service:
        if name not in self._services:
            raise KeyError(f"Service '{name}' not registered")
        return self._services[name]

    async def boot(self) -> None:
        self.logger.info("Kernel booting...")
        for name, svc in self._services.items():
            self.logger.info("  Booting %s...", name)
            await svc.boot()
            self._boot_order.append(name)
        self.logger.info("Kernel ready")

    async def shutdown(self) -> None:
        self.logger.info("Kernel shutting down...")
        for name in reversed(self._boot_order):
            svc = self._services[name]
            self.logger.info("  Shutting %s...", name)
            await svc.shutdown()
        self.logger.info("Kernel stopped")
```

- [ ] **Step 4: Run test → pass**

- [ ] **Step 5: Commit**

```bash
git add src/codeforge/core/kernel.py tests/unit/test_kernel.py
git commit -m "feat(core): Kernel lifecycle manager"
```

### Task 1.5: Orchestrator — 6-Phase Request Lifecycle

**Files:**
- Create: `src/codeforge/core/orchestrator.py`
- Test: `tests/unit/test_orchestrator.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_orchestrator.py
import pytest
from codeforge.core.orchestrator import Orchestrator, PhaseResult

@pytest.mark.asyncio
async def test_orchestrator_handle_returns_phase_result():
    orch = Orchestrator()
    result = await orch.handle("hello")
    assert isinstance(result, PhaseResult)
    assert result.user_query == "hello"

def test_phase_enum():
    from codeforge.core.orchestrator import Phase
    assert Phase.PRE_FILTER.value == 1
    assert Phase.MEMORY_RETRIEVE.value == 2
    assert Phase.INTENT_ROUTE.value == 3
    assert Phase.CONTEXT_BUILD.value == 4
    assert Phase.EXECUTE.value == 5
    assert Phase.MEMORY_REFLECT.value == 6
```

- [ ] **Step 2: Run test → fail**

- [ ] **Step 3: Write implementation**

```python
# src/codeforge/core/orchestrator.py
from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Any

from codeforge.core.logger import get_logger


class Phase(IntEnum):
    PRE_FILTER = 1
    MEMORY_RETRIEVE = 2
    INTENT_ROUTE = 3
    CONTEXT_BUILD = 4
    EXECUTE = 5
    MEMORY_REFLECT = 6


@dataclass
class PhaseResult:
    user_query: str
    filtered: bool = False
    filter_reason: str = ""
    memories: list[dict] = field(default_factory=list)
    skill_name: str = ""
    skill_confidence: float = 0.0
    prompt: str = ""
    response: str = ""
    trace: dict | None = None
    error: str = ""


class Orchestrator:
    def __init__(self) -> None:
        self.logger = get_logger("codeforge.orchestrator")
        self._hooks: dict[Phase, list] = {
            phase: [] for phase in Phase
        }

    def register_hook(self, phase: Phase, handler: callable) -> None:
        self._hooks[phase].append(handler)

    async def handle(self, user_query: str) -> PhaseResult:
        result = PhaseResult(user_query=user_query)

        for phase in Phase:
            self.logger.info("Phase %s: %s", phase.value, phase.name)
            for handler in self._hooks[phase]:
                try:
                    await handler(result)
                except Exception as e:
                    self.logger.error("Phase %s error: %s", phase.name, e)
                    result.error = str(e)
                    if phase == Phase.PRE_FILTER:
                        result.filtered = True
                        result.filter_reason = str(e)
                    break
            if result.error and phase < Phase.EXECUTE:
                break

        return result
```

- [ ] **Step 4: Run test → pass**

- [ ] **Step 5: Commit**

```bash
git add src/codeforge/core/orchestrator.py tests/unit/test_orchestrator.py
git commit -m "feat(core): Orchestrator with 6-phase lifecycle"
```

### Task 1.6: Minimal Agent Engine

**Files:**
- Create: `src/codeforge/agent/engine.py`
- Create: `src/codeforge/agent/tool_executor.py`
- Create: `src/codeforge/agent/stream.py`
- Test: `tests/unit/test_engine.py`

- [ ] **Step 1: Write test (unit, mocked Anthropic)**

```python
# tests/unit/test_engine.py
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from codeforge.agent.engine import AgentEngine


@pytest.mark.asyncio
async def test_engine_execute_returns_response():
    mock_client = MagicMock()
    mock_message = MagicMock()
    mock_message.content = [MagicMock(text="Hello from Claude", type="text")]
    mock_client.messages.create = AsyncMock(return_value=mock_message)

    engine = AgentEngine(api_key="sk-test", model="claude-sonnet-4-20250514")
    engine._client = mock_client  # inject mock

    result = await engine.execute("Say hello")
    assert result == "Hello from Claude"
```

- [ ] **Step 2: Run test → fail**

- [ ] **Step 3: Write implementation**

```python
# src/codeforge/agent/engine.py
from __future__ import annotations

from anthropic import AsyncAnthropic

from codeforge.core.logger import get_logger
from codeforge.agent.tool_executor import ToolExecutor


class AgentEngine:
    def __init__(
        self,
        api_key: str,
        model: str = "claude-sonnet-4-20250514",
        max_tokens: int = 4096,
    ) -> None:
        self.logger = get_logger("codeforge.agent.engine")
        self._client = AsyncAnthropic(api_key=api_key)
        self._model = model
        self._max_tokens = max_tokens
        self._tool_executor = ToolExecutor()

    async def execute(
        self,
        prompt: str,
        system: str = "",
        tools: list[dict] | None = None,
    ) -> str:
        kwargs = {
            "model": self._model,
            "max_tokens": self._max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system:
            kwargs["system"] = system
        if tools:
            kwargs["tools"] = tools

        response = await self._client.messages.create(**kwargs)
        return self._extract_text(response)

    def _extract_text(self, response) -> str:
        texts = []
        for block in response.content:
            if hasattr(block, "text") and block.text:
                texts.append(block.text)
        return "\n".join(texts)
```

```python
# src/codeforge/agent/tool_executor.py
from __future__ import annotations

from codeforge.core.logger import get_logger


class ToolExecutor:
    def __init__(self) -> None:
        self.logger = get_logger("codeforge.agent.tool_executor")
        self._tools: dict[str, callable] = {}

    def register(self, name: str, handler: callable) -> None:
        self._tools[name] = handler

    async def execute(self, name: str, params: dict) -> str:
        if name not in self._tools:
            return f"Error: unknown tool '{name}'"
        try:
            result = await self._tools[name](params)
            return str(result)
        except Exception as e:
            self.logger.error("Tool %s failed: %s", name, e)
            return f"Error: {e}"
```

```python
# src/codeforge/agent/stream.py
from __future__ import annotations

from typing import AsyncIterator


class StreamHandler:
    """Handles streaming responses from Claude."""

    async def handle_stream(self, stream: AsyncIterator) -> AsyncIterator[str]:
        async for event in stream:
            if event.type == "content_block_delta" and event.delta.text:
                yield event.delta.text
```

- [ ] **Step 4: Run test → pass**

- [ ] **Step 5: Commit**

```bash
git add src/codeforge/agent/engine.py src/codeforge/agent/tool_executor.py src/codeforge/agent/stream.py tests/unit/test_engine.py
git commit -m "feat(agent): AgentEngine with mocked Anthropic client"
```

### Task 1.7: CLI Entry Point

**Files:**
- Create: `src/codeforge/cli/main.py`
- Create: `src/codeforge/cli/shell.py` (minimal scaffold)

- [ ] **Step 1: Write implementation**

```python
# src/codeforge/cli/main.py
from __future__ import annotations

import asyncio
import sys

from codeforge.core.config import load_config
from codeforge.core.kernel import Kernel


def main() -> None:
    try:
        config = load_config({})
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    kernel = Kernel(config)
    asyncio.run(_async_main(kernel))


async def _async_main(kernel: Kernel) -> None:
    await kernel.boot()
    print("CodeForge v0.1.0 — ready (type /exit to quit)")
    try:
        while True:
            line = input(">>> ")
            if line.strip() == "/exit":
                break
            if line.strip():
                print(f"[echo] {line}")
    except (EOFError, KeyboardInterrupt):
        pass
    finally:
        await kernel.shutdown()


if __name__ == "__main__":
    main()
```

```python
# src/codeforge/cli/shell.py
# Scaffold — will be filled in Phase 6
class Shell:
    pass
```

- [ ] **Step 2: Install package and test**

```bash
pip install -e .
ANTHROPIC_API_KEY=sk-test codeforge
# Should show: "CodeForge v0.1.0 — ready"
# Type "hello" → should echo
# Type /exit → should exit cleanly
```

- [ ] **Step 3: Verify kernel boot/shutdown logs appear**

```bash
ANTHROPIC_API_KEY=sk-test codeforge <<< "/exit"
# Expected output includes "Kernel booting...", "Kernel ready", "Kernel shutting down...", "Kernel stopped"
```

- [ ] **Step 4: Commit Phase 1**

```bash
git add src/codeforge/cli/main.py src/codeforge/cli/shell.py
git commit -m "feat(cli): working entry point with Kernel lifecycle"
git tag phase-1-core
```

---

## Phase 2: Router Subsystem

Build the Tool and Skill abstraction layers, Catalog registry, and two-stage intent engine. Outcome: `codeforge` can match user input to the right Skill.

### Task 2.1: AtomicTool Base Class

**Files:**
- Create: `src/codeforge/router/atomic_tools/base.py`
- Test: `tests/unit/test_tool_base.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_tool_base.py
import pytest
from enum import Enum
from codeforge.router.atomic_tools.base import AtomicTool, RiskLevel, ToolResult

class DummyTool(AtomicTool):
    @property
    def name(self) -> str: return "dummy"
    @property
    def description(self) -> str: return "A dummy tool"
    @property
    def schema(self) -> dict: return {"type": "object", "properties": {}}
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.SAFE
    @property
    def requires_approval(self) -> bool: return False

    async def execute(self, params: dict) -> ToolResult:
        return ToolResult(success=True, output="ok")

@pytest.mark.asyncio
async def test_tool_execute_returns_result():
    tool = DummyTool()
    result = await tool.execute({})
    assert result.success
    assert result.output == "ok"
```

- [ ] **Step 2: Run test → fail**

- [ ] **Step 3: Write implementation**

```python
# src/codeforge/router/atomic_tools/base.py
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum


class RiskLevel(Enum):
    SAFE = "safe"
    READONLY = "readonly"
    WRITE = "write"
    DANGEROUS = "dangerous"


@dataclass
class ToolResult:
    success: bool
    output: str = ""
    error: str = ""
    data: dict | None = None


class AtomicTool(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def description(self) -> str: ...

    @property
    @abstractmethod
    def schema(self) -> dict: ...

    @property
    @abstractmethod
    def risk_level(self) -> RiskLevel: ...

    @property
    @abstractmethod
    def requires_approval(self) -> bool: ...

    @abstractmethod
    async def execute(self, params: dict) -> ToolResult: ...
```

- [ ] **Step 4: Run test → pass**

- [ ] **Step 5: Commit**

```bash
git add src/codeforge/router/atomic_tools/base.py tests/unit/test_tool_base.py
git commit -m "feat(router): AtomicTool base class"
```

### Task 2.2: Implement FileOps, Shell, Search Tools

**Files:**
- Create: `src/codeforge/router/atomic_tools/file_ops.py`
- Create: `src/codeforge/router/atomic_tools/shell_.py`
- Create: `src/codeforge/router/atomic_tools/search.py`

- [ ] **Step 1: Write tests**

```python
# tests/unit/test_tools.py
import pytest
from pathlib import Path
from codeforge.router.atomic_tools.file_ops import ReadFileTool

@pytest.mark.asyncio
async def test_read_file(tmp_path):
    f = tmp_path / "test.txt"
    f.write_text("hello")
    tool = ReadFileTool()
    result = await tool.execute({"path": str(f)})
    assert result.success
    assert result.output == "hello"

@pytest.mark.asyncio
async def test_read_file_not_found(tmp_path):
    tool = ReadFileTool()
    result = await tool.execute({"path": str(tmp_path / "nope.txt")})
    assert not result.success
    assert "not found" in result.error
```

- [ ] **Step 2: Write implementations**

```python
# src/codeforge/router/atomic_tools/file_ops.py
from pathlib import Path
from codeforge.router.atomic_tools.base import AtomicTool, RiskLevel, ToolResult


class ReadFileTool(AtomicTool):
    @property
    def name(self) -> str: return "read_file"
    @property
    def description(self) -> str: return "Read the contents of a file"
    @property
    def schema(self) -> dict:
        return {
            "name": "read_file",
            "description": "Read a file from disk",
            "input_schema": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Absolute path to file"}
                },
                "required": ["path"],
            },
        }
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.READONLY
    @property
    def requires_approval(self) -> bool: return False

    async def execute(self, params: dict) -> ToolResult:
        path = Path(params["path"])
        if not path.exists():
            return ToolResult(success=False, error=f"File not found: {path}")
        return ToolResult(success=True, output=path.read_text(encoding="utf-8"))


class WriteFileTool(AtomicTool):
    @property
    def name(self) -> str: return "write_file"
    @property
    def description(self) -> str: return "Write content to a file (overwrites existing)"
    @property
    def schema(self) -> dict:
        return {
            "name": "write_file",
            "description": "Write content to a file",
            "input_schema": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                },
                "required": ["path", "content"],
            },
        }
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.WRITE
    @property
    def requires_approval(self) -> bool: return True

    async def execute(self, params: dict) -> ToolResult:
        path = Path(params["path"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(params["content"], encoding="utf-8")
        return ToolResult(success=True, output=f"Written {len(params['content'])} bytes to {path}")


class EditFileTool(AtomicTool):
    @property
    def name(self) -> str: return "edit_file"
    @property
    def description(self) -> str: return "Edit a file by replacing exact text"
    @property
    def schema(self) -> dict:
        return {
            "name": "edit_file",
            "description": "Find and replace exact text in a file",
            "input_schema": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "old_string": {"type": "string"},
                    "new_string": {"type": "string"},
                },
                "required": ["path", "old_string", "new_string"],
            },
        }
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.WRITE
    @property
    def requires_approval(self) -> bool: return True

    async def execute(self, params: dict) -> ToolResult:
        path = Path(params["path"])
        if not path.exists():
            return ToolResult(success=False, error=f"File not found: {path}")
        content = path.read_text(encoding="utf-8")
        if params["old_string"] not in content:
            return ToolResult(success=False, error="old_string not found in file")
        new_content = content.replace(params["old_string"], params["new_string"], 1)
        path.write_text(new_content, encoding="utf-8")
        return ToolResult(success=True, output=f"Edited {path}")
```

```python
# src/codeforge/router/atomic_tools/shell_.py
import asyncio
from codeforge.router.atomic_tools.base import AtomicTool, RiskLevel, ToolResult


class BashTool(AtomicTool):
    @property
    def name(self) -> str: return "bash"
    @property
    def description(self) -> str: return "Execute a shell command"
    @property
    def schema(self) -> dict:
        return {
            "name": "bash",
            "description": "Run a shell command",
            "input_schema": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Command to run"},
                    "timeout": {"type": "integer", "description": "Timeout in ms"},
                },
                "required": ["command"],
            },
        }
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.DANGEROUS
    @property
    def requires_approval(self) -> bool: return True

    async def execute(self, params: dict) -> ToolResult:
        try:
            proc = await asyncio.create_subprocess_shell(
                params["command"],
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            timeout = params.get("timeout", 30000) / 1000
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=timeout
            )
            output = stdout.decode() if stdout else ""
            if stderr:
                output += "\nSTDERR:\n" + stderr.decode()
            return ToolResult(success=proc.returncode == 0, output=output)
        except asyncio.TimeoutError:
            return ToolResult(success=False, error="Command timed out")
        except Exception as e:
            return ToolResult(success=False, error=str(e))
```

```python
# src/codeforge/router/atomic_tools/search.py
from pathlib import Path
import subprocess
from codeforge.router.atomic_tools.base import AtomicTool, RiskLevel, ToolResult


class GrepTool(AtomicTool):
    @property
    def name(self) -> str: return "grep"
    @property
    def description(self) -> str: return "Search file contents with regex"
    @property
    def schema(self) -> dict:
        return {
            "name": "grep",
            "description": "Search for a pattern in files",
            "input_schema": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string"},
                    "path": {"type": "string", "description": "Directory or file"},
                    "glob": {"type": "string", "description": "File glob filter"},
                },
                "required": ["pattern"],
            },
        }
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.READONLY
    @property
    def requires_approval(self) -> bool: return False

    async def execute(self, params: dict) -> ToolResult:
        cmd = ["rg", params["pattern"]]
        if "path" in params:
            cmd.append(params["path"])
        if "glob" in params:
            cmd.extend(["--glob", params["glob"]])
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return ToolResult(success=True, output=result.stdout or "(no matches)")
        except FileNotFoundError:
            return ToolResult(success=False, error="ripgrep (rg) not found. Install with: cargo install ripgrep")
        except Exception as e:
            return ToolResult(success=False, error=str(e))


class GlobTool(AtomicTool):
    @property
    def name(self) -> str: return "glob"
    @property
    def description(self) -> str: return "Find files matching a glob pattern"
    @property
    def schema(self) -> dict:
        return {
            "name": "glob",
            "description": "List files matching a glob",
            "input_schema": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Glob like **/*.py"},
                    "path": {"type": "string", "description": "Root directory"},
                },
                "required": ["pattern"],
            },
        }
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.READONLY
    @property
    def requires_approval(self) -> bool: return False

    async def execute(self, params: dict) -> ToolResult:
        root = Path(params.get("path", "."))
        matches = list(root.rglob(params["pattern"]))
        output = "\n".join(str(m) for m in matches[:200])
        if len(matches) > 200:
            output += f"\n... and {len(matches) - 200} more"
        return ToolResult(success=True, output=output or "(no matches)")
```

- [ ] **Step 3: Run tests → pass**

- [ ] **Step 4: Commit**

```bash
git add src/codeforge/router/atomic_tools/file_ops.py src/codeforge/router/atomic_tools/shell_.py src/codeforge/router/atomic_tools/search.py tests/unit/test_tools.py
git commit -m "feat(router): file_ops, shell, and search tools"
```

### Task 2.3: Skill Base Class

**Files:**
- Create: `src/codeforge/router/skills/base.py`
- Test: `tests/unit/test_skill_base.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_skill_base.py
import pytest
from codeforge.router.skills.base import Skill

class EchoSkill(Skill):
    @property
    def name(self) -> str: return "echo"
    @property
    def intent_triggers(self) -> list[str]: return ["echo", "repeat"]
    @property
    def description(self) -> str: return "Echoes user input"
    @property
    def required_tools(self) -> list[str]: return []
    @property
    def prompt_template(self) -> str: return "You are an echo. Repeat: {query}"

    def compose(self, context: dict) -> list[dict]:
        return [{"tool": "echo", "params": {"text": context.get("query", "")}}]

def test_skill_properties():
    skill = EchoSkill()
    assert skill.name == "echo"
    assert "echo" in skill.intent_triggers

def test_skill_compose():
    skill = EchoSkill()
    plan = skill.compose({"query": "hello"})
    assert plan[0]["tool"] == "echo"
```

- [ ] **Step 2: Write implementation**

```python
# src/codeforge/router/skills/base.py
from __future__ import annotations

from abc import ABC, abstractmethod


class Skill(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def intent_triggers(self) -> list[str]: ...

    @property
    @abstractmethod
    def description(self) -> str: ...

    @property
    @abstractmethod
    def required_tools(self) -> list[str]: ...

    @property
    @abstractmethod
    def prompt_template(self) -> str: ...

    @abstractmethod
    def compose(self, context: dict) -> list[dict]: ...
```

- [ ] **Step 3: Run tests → pass**

- [ ] **Step 4: Commit**

```bash
git add src/codeforge/router/skills/base.py tests/unit/test_skill_base.py
git commit -m "feat(router): Skill base class"
```

### Task 2.4: Catalog — Registry + Vector Index

**Files:**
- Create: `src/codeforge/router/catalog.py`
- Test: `tests/unit/test_catalog.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_catalog.py
import pytest
from codeforge.router.catalog import Catalog
from codeforge.router.atomic_tools.base import AtomicTool, RiskLevel, ToolResult
from codeforge.router.skills.base import Skill

class DummyTool(AtomicTool):
    @property
    def name(self) -> str: return "dummy"
    @property
    def description(self) -> str: return "A dummy"
    @property
    def schema(self) -> dict: return {"type": "object", "properties": {}}
    @property
    def risk_level(self) -> RiskLevel: return RiskLevel.SAFE
    @property
    def requires_approval(self) -> bool: return False
    async def execute(self, params: dict) -> ToolResult:
        return ToolResult(success=True, output="ok")

class EchoSkill(Skill):
    @property
    def name(self) -> str: return "echo"
    @property
    def intent_triggers(self) -> list[str]: return ["echo", "repeat"]
    @property
    def description(self) -> str: return "Echoes user input"
    @property
    def required_tools(self) -> list[str]: return []
    @property
    def prompt_template(self) -> str: return "You are an echo: {query}"
    def compose(self, context: dict) -> list[dict]: return []

def test_catalog_register_tool_and_skill():
    cat = Catalog()
    cat.register_tool(DummyTool())
    cat.register_skill(EchoSkill())
    assert cat.get_tool("dummy") is not None
    assert cat.get_skill("echo") is not None

def test_catalog_list_tools():
    cat = Catalog()
    cat.register_tool(DummyTool())
    names = cat.list_tools()
    assert "dummy" in names
```

- [ ] **Step 2: Write implementation**

```python
# src/codeforge/router/catalog.py
from __future__ import annotations

from codeforge.router.atomic_tools.base import AtomicTool
from codeforge.router.skills.base import Skill
from codeforge.core.logger import get_logger


class Catalog:
    def __init__(self) -> None:
        self.logger = get_logger("codeforge.router.catalog")
        self._tools: dict[str, AtomicTool] = {}
        self._skills: dict[str, Skill] = {}
        self._embedding_index: dict[str, list[float]] = {}  # skill_name -> vector

    def register_tool(self, tool: AtomicTool) -> None:
        self._tools[tool.name] = tool
        self.logger.info("Tool registered: %s", tool.name)

    def register_skill(self, skill: Skill) -> None:
        self._skills[skill.name] = skill
        self.logger.info("Skill registered: %s", skill.name)

    def get_tool(self, name: str) -> AtomicTool | None:
        return self._tools.get(name)

    def get_skill(self, name: str) -> Skill | None:
        return self._skills.get(name)

    def list_tools(self) -> list[str]:
        return list(self._tools.keys())

    def list_skills(self) -> list[str]:
        return list(self._skills.keys())

    def get_tool_schemas(self) -> list[dict]:
        return [t.schema for t in self._tools.values()]

    def build_index(self, embedder: callable) -> None:
        """Build embedding index from skill descriptions."""
        for name, skill in self._skills.items():
            text = f"{skill.name}: {skill.description} {' '.join(skill.intent_triggers)}"
            self._embedding_index[name] = embedder(text)
        self.logger.info("Index built for %d skills", len(self._skills))
```

- [ ] **Step 3: Run tests → pass**

- [ ] **Step 4: Commit**

```bash
git add src/codeforge/router/catalog.py tests/unit/test_catalog.py
git commit -m "feat(router): Catalog with tool/skill registry"
```

### Task 2.5: Intent Engine — Two-Stage Recall + Rerank

**Files:**
- Create: `src/codeforge/router/intent.py`
- Test: `tests/unit/test_intent.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_intent.py
import pytest
from codeforge.router.intent import IntentEngine, IntentResult

def test_intent_result_low_confidence_fallback():
    result = IntentResult(skill_name="", confidence=0.3)
    assert result.effective_skill() == "general_purpose"

def test_intent_result_high_confidence():
    result = IntentResult(skill_name="code_review", confidence=0.85)
    assert result.effective_skill() == "code_review"
```

- [ ] **Step 2: Write implementation**

```python
# src/codeforge/router/intent.py
from __future__ import annotations

from dataclasses import dataclass, field
from codeforge.router.catalog import Catalog
from codeforge.core.logger import get_logger


@dataclass
class IntentResult:
    skill_name: str
    confidence: float
    candidates: list[tuple[str, float]] = field(default_factory=list)
    fallback: bool = False

    def effective_skill(self) -> str:
        if self.confidence >= 0.7 and self.skill_name:
            return self.skill_name
        return "general_purpose"


class IntentEngine:
    def __init__(self, catalog: Catalog, threshold: float = 0.7) -> None:
        self.logger = get_logger("codeforge.router.intent")
        self._catalog = catalog
        self._threshold = threshold

    async def route(self, query: str) -> IntentResult:
        # Stage 1: Keyword-based recall (fast path)
        candidates: list[tuple[str, float]] = []
        for name, skill in self._catalog.list_skills().items():
            for trigger in skill.intent_triggers:
                if trigger.lower() in query.lower():
                    candidates.append((name, 0.8))
                    break

        # Stage 2: If no keyword match, use embedding similarity (simulated)
        if not candidates:
            for name in self._catalog.list_skills():
                candidates.append((name, 0.1))  # low confidence placeholder

        # Pick best candidate
        candidates.sort(key=lambda x: x[1], reverse=True)
        if candidates:
            best_name, best_score = candidates[0]
            self.logger.info(
                "Routed '%s' -> %s (%.2f)", query, best_name, best_score
            )
            return IntentResult(
                skill_name=best_name,
                confidence=best_score,
                candidates=candidates,
                fallback=best_score < self._threshold,
            )

        return IntentResult(
            skill_name="", confidence=0.0, fallback=True
        )
```

- [ ] **Step 3: Run tests → pass**

- [ ] **Step 4: Commit**

```bash
git add src/codeforge/router/intent.py tests/unit/test_intent.py
git commit -m "feat(router): IntentEngine with keyword recall"
```

### Task 2.6: Sample Skills

**Files:**
- Create: `src/codeforge/router/skills/code_review.py`
- Create: `src/codeforge/router/skills/debug.py`
- Create: `src/codeforge/router/skills/refactor.py`

- [ ] **Step 1: Write implementation**

```python
# src/codeforge/router/skills/code_review.py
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
        return []  # Tools are selected dynamically by the agent
```

```python
# src/codeforge/router/skills/debug.py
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
```

```python
# src/codeforge/router/skills/refactor.py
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
```

- [ ] **Step 2: Verify they import correctly**

```bash
python -c "from codeforge.router.skills.code_review import CodeReviewSkill; from codeforge.router.skills.refactor import RefactorSkill; print('OK')"
```

- [ ] **Step 3: Commit**

```bash
git add src/codeforge/router/skills/code_review.py src/codeforge/router/skills/debug.py src/codeforge/router/skills/refactor.py
git commit -m "feat(router): code_review, debug, refactor skills"
```

### Task 2.7: Router Integration with Orchestrator

**Files:**
- Modify: `src/codeforge/core/orchestrator.py` (wire Phase 3)

- [ ] **Step 1: Write test**

```python
# tests/unit/test_orchestrator_router.py
import pytest
from codeforge.core.orchestrator import Orchestrator, Phase, PhaseResult
from codeforge.router.catalog import Catalog
from codeforge.router.intent import IntentEngine
from codeforge.router.skills.code_review import CodeReviewSkill

@pytest.mark.asyncio
async def test_orchestrator_with_router():
    cat = Catalog()
    cat.register_skill(CodeReviewSkill())
    engine = IntentEngine(cat)

    orch = Orchestrator()
    async def router_hook(result: PhaseResult):
        intent = await engine.route(result.user_query)
        result.skill_name = intent.effective_skill()
        result.skill_confidence = intent.confidence

    orch.register_hook(Phase.INTENT_ROUTE, router_hook)
    result = await orch.handle("review this code")
    assert result.skill_name == "code_review"
    assert result.skill_confidence > 0
```

- [ ] **Step 2: Run test → pass**

- [ ] **Step 3: Commit Phase 2**

```bash
git add src/codeforge/core/orchestrator.py tests/unit/test_orchestrator_router.py
git commit -m "feat(core): wire router into orchestrator Phase 3"
git tag phase-2-router
```

---

## Phase 3: Memory Subsystem

Build the five-phase memory loop. Outcome: tasks are recorded, reflected upon, refined into knowledge, stored, and retrievable.

### Task 3.1: Memory Data Models

**Files:**
- Create: `src/codeforge/memory/models.py`
- Test: `tests/unit/test_memory_models.py`

- [ ] **Step 1: Write test + implementation together (simple dataclasses)**

```python
# src/codeforge/memory/models.py
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class KnowledgeType(Enum):
    SKILL_SUPPLEMENT = "skill_supplement"
    PATTERN = "pattern"
    WARNING = "warning"


@dataclass
class ToolCallRecord:
    tool_name: str
    params: dict
    result: str
    success: bool
    duration_ms: float = 0.0


@dataclass
class ExecutionTrace:
    task_id: str
    user_query: str
    routed_skill: str
    tool_calls: list[ToolCallRecord] = field(default_factory=list)
    final_result: str = ""
    token_usage: int = 0
    success: bool = True
    errors: list[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ReflectionNote:
    task_id: str
    root_cause: str = ""
    route_accuracy: str = "correct"  # correct | wrong | uncertain
    lesson: str = ""
    tags: list[str] = field(default_factory=list)


@dataclass
class KnowledgeEntry:
    id: str
    type: KnowledgeType
    summary: str
    context: str
    embedding: list[float] | None = None
    source_task_id: str = ""
    trigger_keywords: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    reuse_count: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: datetime | None = None
```

```python
# tests/unit/test_memory_models.py
from codeforge.memory.models import (
    ExecutionTrace, ToolCallRecord, ReflectionNote, KnowledgeEntry, KnowledgeType
)

def test_execution_trace_defaults():
    trace = ExecutionTrace(task_id="t1", user_query="test", routed_skill="echo")
    assert trace.task_id == "t1"
    assert trace.success is True
    assert len(trace.tool_calls) == 0

def test_knowledge_entry_minimal():
    entry = KnowledgeEntry(
        id="k1", type=KnowledgeType.PATTERN,
        summary="test pattern", context="details"
    )
    assert entry.type == KnowledgeType.PATTERN
    assert entry.reuse_count == 0
```

- [ ] **Step 2: Run tests → pass**

- [ ] **Step 3: Commit**

```bash
git add src/codeforge/memory/models.py tests/unit/test_memory_models.py
git commit -m "feat(memory): data models"
```

### Task 3.2: Store Backend (SQLite + ChromaDB)

**Files:**
- Create: `src/codeforge/memory/store.py`
- Create: `src/codeforge/memory/embedder.py`
- Test: `tests/unit/test_store.py`

- [ ] **Step 1: Write tests**

```python
# tests/unit/test_store.py
import pytest
import tempfile
from pathlib import Path
from codeforge.memory.models import KnowledgeEntry, KnowledgeType
from codeforge.memory.store import SQLiteStore

@pytest.fixture
def store():
    tmp = tempfile.mkdtemp()
    s = SQLiteStore(Path(tmp) / "test.db")
    s.initialize()
    yield s
    s.close()

def test_store_and_retrieve(store):
    entry = KnowledgeEntry(
        id="k1", type=KnowledgeType.PATTERN,
        summary="test", context="ctx", tags=["py"]
    )
    store.write(entry)
    entries = store.list_all()
    assert len(entries) == 1
    assert entries[0].id == "k1"
    assert entries[0].reuse_count == 0

def test_increment_reuse(store):
    entry = KnowledgeEntry(id="k2", type=KnowledgeType.WARNING, summary="warn", context="c")
    store.write(entry)
    store.increment_reuse("k2")
    entries = store.list_all()
    assert entries[0].reuse_count == 1

def test_delete(store):
    entry = KnowledgeEntry(id="k3", type=KnowledgeType.PATTERN, summary="del", context="c")
    store.write(entry)
    store.delete("k3")
    assert len(store.list_all()) == 0
```

- [ ] **Step 2: Implement store**

```python
# src/codeforge/memory/embedder.py
from __future__ import annotations


class Embedder:
    """Text → vector embedding.
    Uses a simple hash-based approach for local operation.
    Replace with a real embedding model (e.g., sentence-transformers) for production.
    """

    def __init__(self, dimension: int = 128) -> None:
        self._dimension = dimension

    def embed(self, text: str) -> list[float]:
        """Produce a deterministic pseudo-embedding from text."""
        import hashlib
        h = hashlib.sha256(text.encode()).digest()
        # Map bytes to floats in [-1, 1]
        vals = []
        for i in range(self._dimension):
            b = h[i % len(h)]
            vals.append((b / 127.5) - 1.0)
        return vals

    @property
    def dimension(self) -> int:
        return self._dimension
```

```python
# src/codeforge/memory/store.py
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from codeforge.memory.models import KnowledgeEntry, KnowledgeType
from codeforge.core.logger import get_logger


class SQLiteStore:
    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        self._conn: sqlite3.Connection | None = None
        self.logger = get_logger("codeforge.memory.store")

    def initialize(self) -> None:
        self._conn = sqlite3.connect(str(self._db_path))
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS knowledge (
                id TEXT PRIMARY KEY,
                type TEXT NOT NULL,
                summary TEXT NOT NULL,
                context TEXT NOT NULL,
                source_task_id TEXT DEFAULT '',
                trigger_keywords TEXT DEFAULT '[]',
                tags TEXT DEFAULT '[]',
                reuse_count INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                expires_at TEXT
            )
        """)
        self._conn.commit()
        self.logger.info("Store initialized at %s", self._db_path)

    def write(self, entry: KnowledgeEntry) -> None:
        if not self._conn:
            raise RuntimeError("Store not initialized")
        self._conn.execute(
            """INSERT OR REPLACE INTO knowledge
               (id, type, summary, context, source_task_id,
                trigger_keywords, tags, reuse_count, created_at, expires_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                entry.id,
                entry.type.value,
                entry.summary,
                entry.context,
                entry.source_task_id,
                json.dumps(entry.trigger_keywords),
                json.dumps(entry.tags),
                entry.reuse_count,
                entry.created_at.isoformat(),
                entry.expires_at.isoformat() if entry.expires_at else None,
            ),
        )
        self._conn.commit()

    def get(self, entry_id: str) -> KnowledgeEntry | None:
        if not self._conn:
            return None
        row = self._conn.execute(
            "SELECT * FROM knowledge WHERE id = ?", (entry_id,)
        ).fetchone()
        return self._row_to_entry(row) if row else None

    def list_all(self) -> list[KnowledgeEntry]:
        if not self._conn:
            return []
        rows = self._conn.execute(
            "SELECT * FROM knowledge ORDER BY created_at DESC"
        ).fetchall()
        return [self._row_to_entry(r) for r in rows]

    def increment_reuse(self, entry_id: str) -> None:
        if not self._conn:
            return
        self._conn.execute(
            "UPDATE knowledge SET reuse_count = reuse_count + 1 WHERE id = ?",
            (entry_id,),
        )
        self._conn.commit()

    def delete(self, entry_id: str) -> None:
        if not self._conn:
            return
        self._conn.execute("DELETE FROM knowledge WHERE id = ?", (entry_id,))
        self._conn.commit()

    def close(self) -> None:
        if self._conn:
            self._conn.close()

    @staticmethod
    def _row_to_entry(row: sqlite3.Row) -> KnowledgeEntry:
        return KnowledgeEntry(
            id=row[0],
            type=KnowledgeType(row[1]),
            summary=row[2],
            context=row[3],
            source_task_id=row[4],
            trigger_keywords=json.loads(row[5]),
            tags=json.loads(row[6]),
            reuse_count=row[7],
            created_at=datetime.fromisoformat(row[8]),
            expires_at=datetime.fromisoformat(row[9]) if row[9] else None,
        )
```

- [ ] **Step 3: Run tests → pass**

- [ ] **Step 4: Commit**

```bash
git add src/codeforge/memory/store.py src/codeforge/memory/embedder.py tests/unit/test_store.py
git commit -m "feat(memory): SQLite store and Embedder"
```

### Task 3.3: Reflector

**Files:**
- Create: `src/codeforge/memory/reflector.py`
- Test: `tests/unit/test_reflector.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_reflector.py
import pytest
from codeforge.memory.models import ExecutionTrace, ReflectionNote
from codeforge.memory.reflector import Reflector

@pytest.mark.asyncio
async def test_reflector_returns_note():
    reflector = Reflector()
    trace = ExecutionTrace(
        task_id="t1", user_query="review auth.py", routed_skill="code_review",
        success=True, errors=[]
    )
    note = await reflector.reflect(trace)
    assert isinstance(note, ReflectionNote)
    assert note.task_id == "t1"
    assert note.route_accuracy in ("correct", "wrong", "uncertain")
```

- [ ] **Step 2: Implement reflector**

```python
# src/codeforge/memory/reflector.py
from __future__ import annotations

from codeforge.memory.models import ExecutionTrace, ReflectionNote
from codeforge.core.logger import get_logger


class Reflector:
    """Post-task reflection using heuristics (no LLM call in minimal version)."""

    def __init__(self) -> None:
        self.logger = get_logger("codeforge.memory.reflector")

    async def reflect(self, trace: ExecutionTrace) -> ReflectionNote:
        note = ReflectionNote(task_id=trace.task_id)

        # 1. Root cause analysis
        if not trace.success and trace.errors:
            note.root_cause = trace.errors[0]
        elif trace.success and trace.token_usage > 10000:
            note.root_cause = "High token usage — consider context optimization"
        else:
            note.root_cause = "Task completed successfully"

        # 2. Route accuracy heuristic
        note.route_accuracy = "correct" if trace.success else "wrong"

        # 3. Extract lesson from errors
        if trace.errors:
            note.lesson = f"Avoid: {trace.errors[0]}"
        else:
            skill_tags = trace.routed_skill.replace("_", " ")
            note.lesson = f"Useful: {skill_tags} works well for this type of query"

        # 4. Tags
        note.tags = [trace.routed_skill]
        if trace.tool_calls:
            tools_used = {tc.tool_name for tc in trace.tool_calls}
            note.tags.extend(list(tools_used))

        self.logger.info("Reflected task %s: %s", trace.task_id, note.route_accuracy)
        return note
```

- [ ] **Step 3: Run tests → pass**

- [ ] **Step 4: Commit**

```bash
git add src/codeforge/memory/reflector.py tests/unit/test_reflector.py
git commit -m "feat(memory): Reflector"
```

### Task 3.4: Refiner

**Files:**
- Create: `src/codeforge/memory/refiner.py`
- Test: `tests/unit/test_refiner.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_refiner.py
import pytest
from codeforge.memory.models import ExecutionTrace, ReflectionNote, KnowledgeEntry, KnowledgeType
from codeforge.memory.refiner import Refiner

@pytest.mark.asyncio
async def test_refine_pattern():
    refiner = Refiner()
    trace = ExecutionTrace(
        task_id="t1", user_query="review auth.py", routed_skill="code_review",
        success=True
    )
    note = ReflectionNote(
        task_id="t1", root_cause="Success",
        route_accuracy="correct", lesson="Review works",
        tags=["code_review"]
    )
    entry = await refiner.refine(trace, note)
    assert isinstance(entry, KnowledgeEntry)
    assert len(entry.id) > 0
```

- [ ] **Step 2: Implement refiner**

```python
# src/codeforge/memory/refiner.py
from __future__ import annotations

import hashlib
from datetime import datetime

from codeforge.memory.models import (
    ExecutionTrace,
    KnowledgeEntry,
    KnowledgeType,
    ReflectionNote,
)
from codeforge.memory.embedder import Embedder


class Refiner:
    def __init__(self) -> None:
        self._embedder = Embedder()

    async def refine(self, trace: ExecutionTrace, note: ReflectionNote) -> KnowledgeEntry:
        raw = f"{trace.user_query} | {note.lesson}"
        entry_id = hashlib.md5(raw.encode()).hexdigest()[:12]

        summary = note.lesson if note.lesson else trace.user_query
        context = (
            f"Query: {trace.user_query}\n"
            f"Skill: {trace.routed_skill}\n"
            f"Result: {'Success' if trace.success else 'Failed'}\n"
            f"Lesson: {note.lesson}"
        )

        entry_type = KnowledgeType.WARNING if not trace.success else KnowledgeType.PATTERN
        tags = note.tags + [trace.routed_skill]
        trigger_words = trace.user_query.lower().split()[:5]

        embedding = self._embedder.embed(context)

        return KnowledgeEntry(
            id=entry_id,
            type=entry_type,
            summary=summary,
            context=context,
            embedding=embedding,
            source_task_id=trace.task_id,
            trigger_keywords=trigger_words,
            tags=tags,
            created_at=datetime.now(),
        )
```

- [ ] **Step 3: Run tests → pass**

- [ ] **Step 4: Commit**

```bash
git add src/codeforge/memory/refiner.py tests/unit/test_refiner.py
git commit -m "feat(memory): Refiner"
```

### Task 3.5: Retriever

**Files:**
- Create: `src/codeforge/memory/retriever.py`
- Test: `tests/unit/test_retriever.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_retriever.py
import pytest
import tempfile
from pathlib import Path
from codeforge.memory.models import KnowledgeEntry, KnowledgeType
from codeforge.memory.store import SQLiteStore
from codeforge.memory.retriever import Retriever

@pytest.fixture
def setup():
    tmp = tempfile.mkdtemp()
    store = SQLiteStore(Path(tmp) / "test.db")
    store.initialize()
    store.write(KnowledgeEntry(
        id="k1", type=KnowledgeType.PATTERN, summary="pytest usage",
        context="Use pytest fixtures for setup", tags=["test", "pytest"],
        trigger_keywords=["pytest", "test"],
    ))
    store.write(KnowledgeEntry(
        id="k2", type=KnowledgeType.WARNING, summary="don't use exec",
        context="Avoid exec() for security reasons", tags=["security"],
        trigger_keywords=["exec", "security"],
    ))
    retriever = Retriever(store)
    return store, retriever

def test_keyword_retrieval(setup):
    store, retriever = setup
    results = retriever.retrieve_by_keyword("pytest")
    assert len(results) >= 1
    assert results[0].id == "k1"
```

- [ ] **Step 2: Implement retriever**

```python
# src/codeforge/memory/retriever.py
from __future__ import annotations

from codeforge.memory.models import KnowledgeEntry
from codeforge.memory.store import SQLiteStore
from codeforge.core.logger import get_logger


class Retriever:
    def __init__(self, store: SQLiteStore, top_k: int = 5) -> None:
        self._store = store
        self._top_k = top_k
        self.logger = get_logger("codeforge.memory.retriever")

    async def retrieve(self, query: str, k: int | None = None) -> list[KnowledgeEntry]:
        """Dual-channel: keyword + vector similarity."""
        k = k or self._top_k
        keyword_results = self.retrieve_by_keyword(query, k * 3)
        # In minimal version, return keyword results sorted by reuse_count
        keyword_results.sort(key=lambda e: e.reuse_count, reverse=True)
        return keyword_results[:k]

    def retrieve_by_keyword(self, query: str, k: int = 10) -> list[KnowledgeEntry]:
        """Simple keyword match against trigger_keywords and tags."""
        query_lower = query.lower()
        query_words = set(query_lower.split())

        scored: list[tuple[KnowledgeEntry, int]] = []
        for entry in self._store.list_all():
            score = 0
            for kw in entry.trigger_keywords:
                if kw.lower() in query_lower:
                    score += 2
            for tag in entry.tags:
                if tag.lower() in query_words:
                    score += 1
            if score > 0:
                scored.append((entry, score))

        scored.sort(key=lambda x: x[1], reverse=True)
        results = [e for e, s in scored[:k]]
        self.logger.info("Retrieved %d memories for query '%s'", len(results), query)
        return results

    async def inject_into_context(self, entries: list[KnowledgeEntry]) -> str:
        """Format memory entries as a prompt fragment."""
        if not entries:
            return ""
        lines = ["## Related Knowledge (from memory)"]
        for e in entries:
            lines.append(f"- [{e.type.value}] {e.summary}")
        return "\n".join(lines)
```

- [ ] **Step 3: Run tests → pass**

- [ ] **Step 4: Commit**

```bash
git add src/codeforge/memory/retriever.py tests/unit/test_retriever.py
git commit -m "feat(memory): Retriever with keyword matching"
```

### Task 3.6: MemoryKeeper — Five-Phase Orchestration

**Files:**
- Create: `src/codeforge/memory/keeper.py`
- Test: `tests/unit/test_keeper.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_keeper.py
import pytest
import tempfile
from pathlib import Path
from codeforge.memory.models import ExecutionTrace
from codeforge.memory.keeper import MemoryKeeper
from codeforge.memory.store import SQLiteStore

@pytest.mark.asyncio
async def test_keeper_full_cycle():
    tmp = tempfile.mkdtemp()
    store = SQLiteStore(Path(tmp) / "test.db")
    store.initialize()
    keeper = MemoryKeeper(store)
    await keeper.boot()

    trace = ExecutionTrace(
        task_id="t1", user_query="test query", routed_skill="echo",
        success=True
    )
    await keeper.reflect_and_store(trace)

    entries = store.list_all()
    assert len(entries) >= 1

    results = await keeper.retrieve("test")
    assert len(results) > 0
```

- [ ] **Step 2: Implement keeper**

```python
# src/codeforge/memory/keeper.py
from __future__ import annotations

from pathlib import Path

from codeforge.memory.models import ExecutionTrace, KnowledgeEntry
from codeforge.memory.store import SQLiteStore
from codeforge.memory.reflector import Reflector
from codeforge.memory.refiner import Refiner
from codeforge.memory.retriever import Retriever
from codeforge.core.logger import get_logger


class MemoryKeeper:
    """Orchestrates the five-phase memory lifecycle."""

    def __init__(self, store: SQLiteStore | None = None, data_dir: str | None = None) -> None:
        self.logger = get_logger("codeforge.memory.keeper")
        self._store = store or SQLiteStore(
            Path(data_dir or ".codeforge/data/memory") / "memory.db"
        )
        self._reflector = Reflector()
        self._refiner = Refiner()
        self._retriever = Retriever(self._store)

    async def boot(self) -> None:
        self._store.initialize()
        self.logger.info("MemoryKeeper ready (%d entries)", len(self._store.list_all()))

    async def shutdown(self) -> None:
        self._store.close()

    async def retrieve(self, query: str, k: int = 5) -> list[KnowledgeEntry]:
        """Phase 5: Retrieve relevant memories for context injection."""
        return await self._retriever.retrieve(query, k)

    async def inject_into_context(self, query: str) -> str:
        """Convenience: retrieve + format for prompt injection."""
        entries = await self.retrieve(query)
        return await self._retriever.inject_into_context(entries)

    async def reflect_and_store(self, trace: ExecutionTrace) -> None:
        """Phases 2-4: Reflect → Refine → Store (called async after execution)."""
        note = await self._reflector.reflect(trace)
        entry = await self._refiner.refine(trace, note)
        self._store.write(entry)
        self.logger.info("Stored knowledge: %s", entry.id)
```

- [ ] **Step 3: Run tests → pass**

- [ ] **Step 4: Commit**

```bash
git add src/codeforge/memory/keeper.py tests/unit/test_keeper.py
git commit -m "feat(memory): MemoryKeeper five-phase orchestration"
```

### Task 3.7: Wire Memory into Orchestrator

**Files:**
- Modify: `src/codeforge/core/orchestrator.py` (Phase 2 and Phase 6)

- [ ] **Step 1: Write integration test**

```python
# tests/unit/test_orchestrator_memory.py
import pytest
import tempfile
from pathlib import Path
from codeforge.core.orchestrator import Orchestrator, Phase, PhaseResult
from codeforge.memory.store import SQLiteStore
from codeforge.memory.keeper import MemoryKeeper

@pytest.mark.asyncio
async def test_orchestrator_memory_phases():
    tmp = tempfile.mkdtemp()
    store = SQLiteStore(Path(tmp) / "test.db")
    store.initialize()

    keeper = MemoryKeeper(store)
    orch = Orchestrator()

    memory_results = []

    async def retrieve_hook(result: PhaseResult):
        entries = await keeper.retrieve(result.user_query)
        result.memories = [{"id": e.id, "summary": e.summary} for e in entries]
        memory_results.extend(result.memories)

    async def reflect_hook(result: PhaseResult):
        if result.trace:
            await keeper.reflect_and_store(result.trace)

    orch.register_hook(Phase.MEMORY_RETRIEVE, retrieve_hook)
    orch.register_hook(Phase.MEMORY_REFLECT, reflect_hook)

    result = await orch.handle("test query")

    assert isinstance(result.memories, list)
    assert result.user_query == "test query"
```

- [ ] **Step 2: Run test → pass**

- [ ] **Step 3: Commit Phase 3**

```bash
git add src/codeforge/core/orchestrator.py tests/unit/test_orchestrator_memory.py
git commit -m "feat(core): wire memory into orchestrator Phases 2 and 6"
git tag phase-3-memory
```

---

## Phase 4: Context Subsystem

Build the four-segment context management system. Outcome: structured prompt assembly with cache optimization and token budgeting.

### Task 4.1: TokenBudget

**Files:**
- Create: `src/codeforge/context/budget.py`
- Test: `tests/unit/test_budget.py`

- [ ] **Step 1: Write test + implementation**

```python
# tests/unit/test_budget.py
from codeforge.context.budget import TokenBudget, BudgetAllocation

def test_budget_allocates_within_limit():
    budget = TokenBudget(max_context=100_000, reserve_output=10_000)
    alloc = budget.allocate(a_size=40_000, b_size=20_000, c_size=15_000)
    assert alloc.a_allowed == 40_000
    assert alloc.b_allowed == 20_000
    assert alloc.c_allowed == 15_000
    assert alloc.total_used <= 100_000

def test_budget_exceeds_limit():
    budget = TokenBudget(max_context=50_000, reserve_output=10_000)
    alloc = budget.allocate(a_size=30_000, b_size=20_000, c_size=20_000)
    # A is fixed, B gets priority over C
    assert alloc.a_allowed == 30_000
    assert alloc.b_allowed == 10_000  # trimmed
    assert alloc.c_allowed == 0       # no room
```

```python
# src/codeforge/context/budget.py
from __future__ import annotations

from dataclasses import dataclass, field
from codeforge.core.logger import get_logger


@dataclass
class BudgetAllocation:
    a_allowed: int = 0
    b_allowed: int = 0
    c_allowed: int = 0
    d_allowed: int = 0
    total_used: int = 0
    remaining: int = 0


class TokenBudget:
    def __init__(self, max_context: int = 200_000, reserve_output: int = 16_000) -> None:
        self._max_context = max_context
        self._reserve_output = reserve_output
        self.logger = get_logger("codeforge.context.budget")

    def allocate(
        self,
        a_size: int = 0,
        b_size: int = 0,
        c_size: int = 0,
        d_priorities: list[int] | None = None,
    ) -> BudgetAllocation:
        """Allocate token budget across four segments.
        Priority: A > B > C > D.
        A is immutable, B gets trimmed first, C gets trimmed second, D is last.
        """
        available = self._max_context - self._reserve_output
        _d_priorities = d_priorities or []

        a_allowed = min(a_size, available)
        remaining = available - a_allowed

        b_allowed = min(b_size, remaining)
        remaining -= b_allowed

        c_allowed = min(c_size, remaining)
        remaining -= c_allowed

        d_allowed = min(sum(_d_priorities), remaining)

        total = a_allowed + b_allowed + c_allowed + d_allowed

        self.logger.info(
            "Budget: A=%d B=%d C=%d D=%d total=%d/%d",
            a_allowed, b_allowed, c_allowed, d_allowed,
            total, self._max_context,
        )

        return BudgetAllocation(
            a_allowed=a_allowed,
            b_allowed=b_allowed,
            c_allowed=c_allowed,
            d_allowed=d_allowed,
            total_used=total,
            remaining=self._max_context - total,
        )
```

- [ ] **Step 2: Run tests → pass**

- [ ] **Step 3: Commit**

```bash
git add src/codeforge/context/budget.py tests/unit/test_budget.py
git commit -m "feat(context): TokenBudget"
```

### Task 4.2: PlaceholderManager

**Files:**
- Create: `src/codeforge/context/placeholder.py`
- Test: `tests/unit/test_placeholder.py`

- [ ] **Step 1: Write test + implementation**

```python
# tests/unit/test_placeholder.py
import pytest
from codeforge.context.placeholder import PlaceholderManager

@pytest.mark.asyncio
async def test_placeholder_resolve():
    mgr = PlaceholderManager()
    result = await mgr.resolve("{FILE_CONTENT}", {"path": "test.py"})
    assert isinstance(result, str)

def test_placeholder_unknown():
    mgr = PlaceholderManager()
    result = mgr.resolve_sync("{UNKNOWN}", {})
    assert result == "{UNKNOWN}"
```

```python
# src/codeforge/context/placeholder.py
from __future__ import annotations

import os
from pathlib import Path
from codeforge.core.logger import get_logger


class PlaceholderManager:
    """Manages lazy-loading placeholders in prompts."""

    def __init__(self) -> None:
        self.logger = get_logger("codeforge.context.placeholder")
        self._resolvers = {
            "{FILE_CONTENT}": self._resolve_file_content,
            "{MEMORY_FULL}": self._resolve_memory_full,
            "{CODEBASE_CONTEXT}": self._resolve_codebase,
            "{SAFETY_REPORT}": self._resolve_safety,
        }

    async def resolve(self, placeholder: str, context: dict) -> str:
        resolver = self._resolvers.get(placeholder)
        if resolver:
            return await resolver(context)
        return placeholder

    def resolve_sync(self, placeholder: str, context: dict) -> str:
        """Synchronous fallback for testing."""
        if placeholder in self._resolvers:
            return placeholder  # don't expand in sync mode
        return placeholder

    async def _resolve_file_content(self, context: dict) -> str:
        path = context.get("path", "")
        if not path or not Path(path).exists():
            return ""
        return Path(path).read_text(encoding="utf-8")

    async def _resolve_memory_full(self, context: dict) -> str:
        entries = context.get("memory_entries", [])
        if not entries:
            return ""
        lines = []
        for e in entries[:3]:
            lines.append(f"- {e.summary}")
        return "\n".join(lines)

    async def _resolve_codebase(self, context: dict) -> str:
        return "Codebase context: " + context.get("codebase_summary", "")

    async def _resolve_safety(self, context: dict) -> str:
        report = context.get("safety_report", {})
        if not report:
            return ""
        return f"Risk: {report.get('score', 0)}, Category: {report.get('category', 'none')}"
```

- [ ] **Step 2: Run tests → pass**

- [ ] **Step 3: Commit**

```bash
git add src/codeforge/context/placeholder.py tests/unit/test_placeholder.py
git commit -m "feat(context): PlaceholderManager"
```

### Task 4.3: Summarizer

**Files:**
- Create: `src/codeforge/context/summarizer.py`
- Test: `tests/unit/test_summarizer.py`

- [ ] **Step 1: Write test + implementation**

```python
# tests/unit/test_summarizer.py
from codeforge.context.summarizer import Summarizer, CompressedHistory

def test_summarizer_keeps_recent():
    summarizer = Summarizer()
    history = [
        {"role": "user", "content": f"message {i}"}
        for i in range(10)
    ]
    compressed = summarizer.compress(history, target_tokens=100)
    # Should keep last 3 and summarize the rest
    assert len(compressed.recent) == 3
    assert compressed.recent[0]["content"] == "message 7"
```

```python
# src/codeforge/context/summarizer.py
from __future__ import annotations

from dataclasses import dataclass, field
from codeforge.core.logger import get_logger


@dataclass
class CompressedHistory:
    recent: list[dict] = field(default_factory=list)
    summary: str = ""
    original_count: int = 0
    compressed_count: int = 0


class Summarizer:
    def __init__(self) -> None:
        self.logger = get_logger("codeforge.context.summarizer")

    def compress(self, history: list[dict], target_tokens: int = 100) -> CompressedHistory:
        """Keep last 3 messages intact, summarize the rest."""
        original_count = len(history)

        if len(history) <= 3:
            return CompressedHistory(
                recent=history,
                summary="",
                original_count=original_count,
                compressed_count=original_count,
            )

        recent = history[-3:]
        older = history[:-3]

        # Simple summary: count user messages and key topics
        user_msgs = [m for m in older if m.get("role") == "user"]
        topics = []
        for m in user_msgs:
            content = m.get("content", "")
            words = content.split()[:5]
            topics.append(" ".join(words))

        summary = (
            f"Earlier conversation: {len(user_msgs)} user messages. "
            f"Topics: {'; '.join(topics)}."
        )

        self.logger.info(
            "Compressed %d → %d messages + summary (%d chars)",
            original_count, len(recent), len(summary),
        )

        return CompressedHistory(
            recent=recent,
            summary=summary,
            original_count=original_count,
            compressed_count=len(recent) + 1,
        )
```

- [ ] **Step 2: Run tests → pass**

- [ ] **Step 3: Commit**

```bash
git add src/codeforge/context/summarizer.py tests/unit/test_summarizer.py
git commit -m "feat(context): Summarizer"
```

### Task 4.4: CacheManager

**Files:**
- Create: `src/codeforge/context/cache.py`
- Test: `tests/unit/test_cache.py`

- [ ] **Step 1: Write test + implementation**

```python
# tests/unit/test_cache.py
from codeforge.context.cache import CacheManager, CacheSegment

def test_cache_segment_a_immutable():
    mgr = CacheManager()
    seg_a = CacheSegment(name="A", content="system prompt", cache_control=True)
    assert seg_a.cache_control is True

def test_cache_stats():
    mgr = CacheManager()
    mgr.record_hit("A")
    mgr.record_hit("A")
    mgr.record_miss("B")
    stats = mgr.get_stats()
    assert stats["A"]["hits"] == 2
    assert stats["B"]["misses"] == 1
```

```python
# src/codeforge/context/cache.py
from __future__ import annotations

from dataclasses import dataclass, field
from codeforge.core.logger import get_logger


@dataclass
class CacheSegment:
    name: str
    content: str
    cache_control: bool = False


class CacheManager:
    def __init__(self) -> None:
        self.logger = get_logger("codeforge.context.cache")
        self._stats: dict[str, dict] = {}

    def record_hit(self, segment: str) -> None:
        if segment not in self._stats:
            self._stats[segment] = {"hits": 0, "misses": 0}
        self._stats[segment]["hits"] += 1

    def record_miss(self, segment: str) -> None:
        if segment not in self._stats:
            self._stats[segment] = {"hits": 0, "misses": 0}
        self._stats[segment]["misses"] += 1

    def get_stats(self) -> dict:
        return dict(self._stats)

    def get_hit_rate(self) -> float:
        total_hits = sum(s["hits"] for s in self._stats.values())
        total = total_hits + sum(s["misses"] for s in self._stats.values())
        return total_hits / total if total > 0 else 0.0

    def build_cache_control_headers(self, segments: list[CacheSegment]) -> list[dict]:
        """Mark segments for Prompt Cache with cache_control."""
        result = []
        for seg in segments:
            entry = {"type": "text", "text": seg.content}
            if seg.cache_control:
                entry["cache_control"] = {"type": "ephemeral"}
            result.append(entry)
        return result
```

- [ ] **Step 2: Run tests → pass**

- [ ] **Step 3: Commit**

```bash
git add src/codeforge/context/cache.py tests/unit/test_cache.py
git commit -m "feat(context): CacheManager"
```

### Task 4.5: Prompter

**Files:**
- Create: `src/codeforge/context/prompter.py`
- Test: `tests/unit/test_prompter.py`

- [ ] **Step 1: Write test + implementation**

```python
# tests/unit/test_prompter.py
from codeforge.context.prompter import Prompter

def test_prompter_assemble():
    p = Prompter()
    result = p.assemble(
        system="You are a coding agent",
        skill_context="You are reviewing code",
        memory_context="Related: pytest patterns",
        history="User: check this\nAssistant: OK",
        placeholders={"file": "def foo(): pass"},
    )
    assert result.system == "You are a coding agent"
    assert result.messages[-1]["content"] == "def foo(): pass"
```

```python
# src/codeforge/context/prompter.py
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class AssembledPrompt:
    system: str = ""
    messages: list[dict] = field(default_factory=list)
    tools: list[dict] = field(default_factory=list)
    token_estimate: int = 0


class Prompter:
    def assemble(
        self,
        system: str = "",
        skill_context: str = "",
        memory_context: str = "",
        history: str = "",
        placeholders: dict[str, str] | None = None,
        tool_schemas: list[dict] | None = None,
    ) -> AssembledPrompt:
        _placeholders = placeholders or {}

        # Build system message
        system_parts = [system]
        if skill_context:
            system_parts.append(skill_context)
        if memory_context:
            system_parts.append(memory_context)
        full_system = "\n\n".join(system_parts)

        # Build message list
        messages = []
        if history:
            messages.append({"role": "user", "content": history})

        # Append placeholder content
        for key, val in _placeholders.items():
            messages.append({"role": "user", "content": val})

        return AssembledPrompt(
            system=full_system,
            messages=messages,
            tools=tool_schemas or [],
            token_estimate=len(full_system) // 4 + sum(len(m["content"]) // 4 for m in messages),
        )
```

- [ ] **Step 2: Run tests → pass**

- [ ] **Step 3: Commit**

```bash
git add src/codeforge/context/prompter.py tests/unit/test_prompter.py
git commit -m "feat(context): Prompter"
```

### Task 4.6: ContextGovernor — Four-Segment Orchestration

**Files:**
- Create: `src/codeforge/context/governor.py`
- Test: `tests/unit/test_governor.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_governor.py
import pytest
from codeforge.context.governor import ContextGovernor

@pytest.mark.asyncio
async def test_governor_builds_prompt():
    gov = ContextGovernor()
    result = await gov.build(
        skill_name="code_review",
        skill_prompt="Review this code",
        user_query="check auth.py",
        memory_context="Related: security patterns",
        history=[],
        tool_schemas=[],
    )
    assert "system" in result
    assert len(result["messages"]) > 0
```

- [ ] **Step 2: Implement governor**

```python
# src/codeforge/context/governor.py
from __future__ import annotations

from codeforge.context.budget import TokenBudget, BudgetAllocation
from codeforge.context.cache import CacheManager, CacheSegment
from codeforge.context.prompter import Prompter
from codeforge.context.placeholder import PlaceholderManager
from codeforge.context.summarizer import Summarizer
from codeforge.core.logger import get_logger


class ContextGovernor:
    """Builds four-segment context with cache optimization."""

    def __init__(self) -> None:
        self.logger = get_logger("codeforge.context.governor")
        self._budget = TokenBudget()
        self._cache = CacheManager()
        self._prompter = Prompter()
        self._placeholder = PlaceholderManager()
        self._summarizer = Summarizer()

    async def build(
        self,
        skill_name: str,
        skill_prompt: str,
        user_query: str,
        memory_context: str = "",
        history: list[dict] | None = None,
        tool_schemas: list[dict] | None = None,
    ) -> dict:
        _history = history or []

        # Segment A: IMMUTABLE — system prompt + skill template
        seg_a_content = (
            f"You are CodeForge, an AI coding agent.\n"
            f"Current skill: {skill_name}\n"
            f"{skill_prompt}"
        )
        seg_a = CacheSegment(name="A", content=seg_a_content, cache_control=True)

        # Segment B: SEMI-STABLE — memory + project context
        seg_b_content = memory_context
        seg_b = CacheSegment(name="B", content=seg_b_content, cache_control=True)

        # Segment C: VOLATILE — conversation history
        compressed = self._summarizer.compress(_history)
        seg_c_content = compressed.summary + "\n" + "\n".join(
            f"{m['role']}: {m['content']}" for m in compressed.recent
        )
        seg_c = CacheSegment(name="C", content=seg_c_content, cache_control=False)

        # Segment D: PLACEHOLDER — resolved as needed
        seg_d_content = await self._placeholder.resolve(
            "{FILE_CONTENT}", {"path": ""}
        )

        # Build cache headers
        segments = [seg_a, seg_b, seg_c]
        cache_headers = self._cache.build_cache_control_headers(segments)

        # Track cache
        self._cache.record_hit("A")
        if memory_context:
            self._cache.record_hit("B")
        else:
            self._cache.record_miss("B")

        # Budget
        alloc = self._budget.allocate(
            a_size=len(seg_a_content),
            b_size=len(seg_b_content),
            c_size=len(seg_c_content),
        )

        self.logger.info(
            "Context built: A=%d B=%d C=%d D=%d (total %d)",
            alloc.a_allowed, alloc.b_allowed, alloc.c_allowed,
            alloc.d_allowed, alloc.total_used,
        )

        # Assemble final prompt
        assembled = self._prompter.assemble(
            system=seg_a_content,
            skill_context="",
            memory_context=seg_b_content,
            history=seg_c_content,
            placeholders={"{FILE_CONTENT}": seg_d_content} if seg_d_content else None,
            tool_schemas=tool_schemas,
        )

        return {
            "system": assembled.system,
            "messages": assembled.messages,
            "tools": assembled.tools,
            "cache_headers": cache_headers,
            "budget": alloc,
        }
```

- [ ] **Step 2: Run tests → pass**

- [ ] **Step 3: Commit Phase 4**

```bash
git add src/codeforge/context/governor.py tests/unit/test_governor.py
git commit -m "feat(context): ContextGovernor four-segment builder"
git tag phase-4-context
```

---

## Phase 5: Security Subsystem

Build the four-layer security review chain and multi-agent dispatch. Outcome: Tool calls are inspected, high-risk actions blocked or require approval, sub-agents have bounded capabilities.

### Task 5.1: SecurityPolicy Model

**Files:**
- Create: `src/codeforge/security/policy.py`
- Test: `tests/unit/test_policy.py`

- [ ] **Step 1: Write test + implementation**

```python
# tests/unit/test_policy.py
from codeforge.security.policy import SecurityPolicy

def test_policy_defaults():
    p = SecurityPolicy()
    assert p.risk_threshold == 0.7
    assert "/etc" in p.blocked_paths

def test_policy_subagent_role():
    p = SecurityPolicy()
    auditor = p.for_subagent_role("auditor")
    assert auditor.read_only is True
```

```python
# src/codeforge/security/policy.py
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SecurityPolicy:
    # L1: Rules
    blocked_commands: list[str] = field(default_factory=lambda: [
        "rm -rf /", "mkfs", "dd if=", "> /dev/", ":(){ :|:& };:", "eval",
    ])
    blocked_paths: list[str] = field(default_factory=lambda: [
        "/etc/shadow", "/etc/sudoers", "~/.ssh/", "/etc/passwd",
    ])
    allowed_domains: list[str] = field(default_factory=lambda: [
        "api.anthropic.com", "pypi.org", "files.pythonhosted.org",
    ])
    workspace_boundary: str = "."

    # L3: AI Risk
    risk_threshold: float = 0.7

    # L4: Approval
    approval_timeout: int = 120


@dataclass
class SubAgentPolicy:
    agent_role: str = "general"
    allowed_tools: list[str] = field(default_factory=list)
    denied_tools: list[str] = field(default_factory=list)
    read_only: bool = False
    max_iterations: int = 15
    token_budget: int = 50_000
    timeout_seconds: int = 300

    @classmethod
    def for_role(cls, role: str) -> "SubAgentPolicy":
        policies = {
            "auditor": cls(
                agent_role="auditor",
                allowed_tools=["read_file", "grep", "glob"],
                denied_tools=["write_file", "bash", "edit_file"],
                read_only=True,
                max_iterations=10,
            ),
            "implementer": cls(
                agent_role="implementer",
                allowed_tools=["read_file", "write_file", "edit_file", "grep", "glob", "bash"],
                denied_tools=[],
                max_iterations=20,
                token_budget=80_000,
            ),
            "tester": cls(
                agent_role="tester",
                allowed_tools=["read_file", "grep", "bash"],
                denied_tools=["write_file", "edit_file"],
                max_iterations=15,
                token_budget=60_000,
            ),
        }
        return policies.get(role, cls(agent_role=role))
```

- [ ] **Step 2: Run tests → pass**

- [ ] **Step 3: Commit**

```bash
git add src/codeforge/security/policy.py tests/unit/test_policy.py
git commit -m "feat(security): SecurityPolicy and SubAgentPolicy"
```

### Task 5.2: RuleFilter (L1)

**Files:**
- Create: `src/codeforge/security/rule_filter.py`
- Test: `tests/unit/test_rule_filter.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_rule_filter.py
from codeforge.security.rule_filter import RuleFilter, FilterResult

def test_block_rm_rf():
    rf = RuleFilter()
    result = rf.check_command("rm -rf /some/path")
    assert result.decision == "block"
    assert "rm -rf" in result.reason

def test_block_sensitive_path():
    rf = RuleFilter()
    result = rf.check_file_access("/etc/shadow")
    assert result.decision == "block"

def test_pass_safe_command():
    rf = RuleFilter()
    result = rf.check_command("ls -la")
    assert result.decision == "pass"

def test_pass_safe_file():
    rf = RuleFilter()
    result = rf.check_file_access("/home/user/code/test.py")
    assert result.decision == "pass"
```

- [ ] **Step 2: Implement rule filter**

```python
# src/codeforge/security/rule_filter.py
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from codeforge.security.policy import SecurityPolicy
from codeforge.core.logger import get_logger


@dataclass
class FilterResult:
    decision: str  # "pass" | "block" | "escalate"
    reason: str = ""
    layer: str = "L1"


class RuleFilter:
    def __init__(self, policy: SecurityPolicy | None = None) -> None:
        self._policy = policy or SecurityPolicy()
        self.logger = get_logger("codeforge.security.rule_filter")

    def check_command(self, command: str) -> FilterResult:
        cmd_lower = command.lower().strip()
        for blocked in self._policy.blocked_commands:
            if cmd_lower.startswith(blocked) or blocked in cmd_lower:
                self.logger.warning("BLOCKED command: %s", command[:100])
                return FilterResult(
                    decision="block",
                    reason=f"Command matches blocked pattern: {blocked}",
                )
        return FilterResult(decision="pass")

    def check_file_access(self, file_path: str) -> FilterResult:
        resolved = str(Path(file_path).resolve())
        for blocked in self._policy.blocked_paths:
            if blocked in resolved or blocked.replace("~", str(Path.home())) in resolved:
                self.logger.warning("BLOCKED file access: %s", file_path)
                return FilterResult(
                    decision="block",
                    reason=f"File path matches blocked pattern: {blocked}",
                )
        return FilterResult(decision="pass")
```

- [ ] **Step 3: Run tests → pass**

- [ ] **Step 4: Commit**

```bash
git add src/codeforge/security/rule_filter.py tests/unit/test_rule_filter.py
git commit -m "feat(security): RuleFilter L1"
```

### Task 5.3: ToolSelfCheck (L2)

**Files:**
- Create: `src/codeforge/security/tool_selfcheck.py`
- Test: `tests/unit/test_tool_selfcheck.py`

- [ ] **Step 1: Write test + implementation**

```python
# tests/unit/test_tool_selfcheck.py
from codeforge.security.tool_selfcheck import ToolSelfCheck

def test_check_file_size_reasonable():
    tsc = ToolSelfCheck()
    result = tsc.check("write_file", {"path": "test.py", "content": "x" * 1000})
    assert result == "safe"

def test_check_file_size_excessive():
    tsc = ToolSelfCheck()
    result = tsc.check("write_file", {"path": "test.py", "content": "x" * 10_000_000})
    assert result == "suspicious"

def test_check_bash_safe():
    tsc = ToolSelfCheck()
    result = tsc.check("bash", {"command": "pytest"})
    assert result == "safe"
```

```python
# src/codeforge/security/tool_selfcheck.py
from __future__ import annotations

from codeforge.core.logger import get_logger


class ToolSelfCheck:
    """L2: Each tool validates its own parameters."""

    def __init__(self) -> None:
        self.logger = get_logger("codeforge.security.tool_selfcheck")
        self._max_content_size = 5_000_000  # 5MB

    def check(self, tool_name: str, params: dict) -> str:
        if tool_name == "write_file":
            return self._check_write_file(params)
        if tool_name == "edit_file":
            return self._check_edit_file(params)
        if tool_name == "bash":
            return self._check_bash(params)
        return "safe"

    def _check_write_file(self, params: dict) -> str:
        content = params.get("content", "")
        if len(content) > self._max_content_size:
            return "suspicious"
        return "safe"

    def _check_edit_file(self, params: dict) -> str:
        old = params.get("old_string", "")
        new = params.get("new_string", "")
        if len(old) > self._max_content_size or len(new) > self._max_content_size:
            return "suspicious"
        return "safe"

    def _check_bash(self, params: dict) -> str:
        cmd = params.get("command", "")
        dangerous_patterns = [
            "sudo", "chmod 777", "curl | bash", "wget | sh",
            "git push --force", "drop table",
        ]
        for pat in dangerous_patterns:
            if pat in cmd.lower():
                return "suspicious"
        return "safe"
```

- [ ] **Step 2: Run tests → pass**

- [ ] **Step 3: Commit**

```bash
git add src/codeforge/security/tool_selfcheck.py tests/unit/test_tool_selfcheck.py
git commit -m "feat(security): ToolSelfCheck L2"
```

### Task 5.4: RiskClassifier (L3)

**Files:**
- Create: `src/codeforge/security/risk_classifier.py`
- Test: `tests/unit/test_risk_classifier.py`

- [ ] **Step 1: Write test + implementation**

```python
# tests/unit/test_risk_classifier.py
from codeforge.security.risk_classifier import RiskClassifier, RiskReport

def test_safe_operation_low_score():
    rc = RiskClassifier()
    report = rc.classify("bash", {"command": "ls -la"})
    assert report.score < 0.3

def test_dangerous_operation_high_score():
    rc = RiskClassifier()
    report = rc.classify("bash", {"command": "rm -rf /home/prod/data"})
    assert report.score > 0.5
```

```python
# src/codeforge/security/risk_classifier.py
from __future__ import annotations

from dataclasses import dataclass, field
from codeforge.core.logger import get_logger


@dataclass
class RiskReport:
    score: float = 0.0
    category: str = "unknown"
    reason: str = ""


class RiskClassifier:
    """L3: Heuristic risk scoring based on operation context.
    In production, this would use a lightweight LLM call.
    """

    def __init__(self, threshold: float = 0.7) -> None:
        self._threshold = threshold
        self.logger = get_logger("codeforge.security.risk_classifier")

    def classify(self, tool_name: str, params: dict) -> RiskReport:
        score = 0.0
        reasons = []

        # Base risk by tool
        tool_risks = {
            "read_file": 0.1,
            "grep": 0.05,
            "glob": 0.05,
            "write_file": 0.4,
            "edit_file": 0.3,
            "bash": 0.5,
        }
        score += tool_risks.get(tool_name, 0.2)

        # Command-specific risks
        if tool_name == "bash":
            cmd = params.get("command", "")
            if any(w in cmd.lower() for w in ["rm", "delete", "remove", "drop"]):
                score += 0.3
                reasons.append("destructive command")
            if "prod" in cmd.lower() or "production" in cmd.lower():
                score += 0.2
                reasons.append("production system")

        # File path risks
        path = params.get("path", "")
        if "prod" in path.lower() or "production" in path.lower():
            score += 0.2
            reasons.append("production path")
        if "../" in path:
            score += 0.15
            reasons.append("path traversal")

        score = min(score, 1.0)

        if score >= self._threshold:
            category = "high"
        elif score >= 0.4:
            category = "medium"
        else:
            category = "low"

        self.logger.info(
            "Risk: %s=%.2f (%s)", tool_name, score, category
        )

        return RiskReport(
            score=score,
            category=category,
            reason="; ".join(reasons) if reasons else "routine operation",
        )
```

- [ ] **Step 2: Run tests → pass**

- [ ] **Step 3: Commit**

```bash
git add src/codeforge/security/risk_classifier.py tests/unit/test_risk_classifier.py
git commit -m "feat(security): RiskClassifier L3"
```

### Task 5.5: ApprovalGate (L4)

**Files:**
- Create: `src/codeforge/security/approval.py`
- Test: `tests/unit/test_approval.py`

- [ ] **Step 1: Write test + implementation**

```python
# tests/unit/test_approval.py
from codeforge.security.approval import ApprovalGate

def test_approval_default_denied():
    gate = ApprovalGate()
    # Default: if no interactive response, deny
    assert gate.default_decision() == "deny"

def test_approve_then_session_allow():
    gate = ApprovalGate()
    gate.add_session_allow("bash")
    assert gate.is_session_allowed("bash") is True
    assert gate.is_session_allowed("write_file") is False
```

```python
# src/codeforge/security/approval.py
from __future__ import annotations

from codeforge.core.logger import get_logger


class ApprovalGate:
    """L4: Human-in-the-loop approval.
    In CLI mode, this prompts the user. In test mode, decisions can be pre-set.
    """

    def __init__(self, timeout: int = 120) -> None:
        self._timeout = timeout
        self._session_allows: set[str] = set()
        self._global_lock = False  # prevent concurrent approvals
        self.logger = get_logger("codeforge.security.approval")

    def default_decision(self) -> str:
        return "deny"

    def add_session_allow(self, tool_name: str) -> None:
        self._session_allows.add(tool_name)

    def is_session_allowed(self, tool_name: str) -> bool:
        return tool_name in self._session_allows

    def request_approval(self, tool_name: str, params: dict, risk: dict) -> str:
        """Request human approval. In terminal mode, this shows a prompt.
        Returns 'allow' | 'deny' | 'allow_all'.
        """
        if self.is_session_allowed(tool_name):
            return "allow"

        self.logger.info("Approval needed: %s %s", tool_name, params)
        # In non-interactive mode, deny by default
        return "deny"

    async def request_approval_async(self, tool_name: str, params: dict,
                                      risk: dict) -> str:
        """Async version — for CLI integration."""
        result = self.request_approval(tool_name, params, risk)
        return result
```

- [ ] **Step 2: Run tests → pass**

- [ ] **Step 3: Commit**

```bash
git add src/codeforge/security/approval.py tests/unit/test_approval.py
git commit -m "feat(security): ApprovalGate L4"
```

### Task 5.6: SecurityGuard — L1-L4 Orchestration

**Files:**
- Create: `src/codeforge/security/guard.py`
- Test: `tests/unit/test_security_guard.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_security_guard.py
import pytest
from codeforge.security.guard import SecurityGuard, ToolCheckResult
from codeforge.security.policy import SecurityPolicy

@pytest.mark.asyncio
async def test_guard_blocks_dangerous_command():
    guard = SecurityGuard()
    result = await guard.check_tool("bash", {"command": "rm -rf /"})
    assert result.decision == "block"
    assert result.layer == "L1"

@pytest.mark.asyncio
async def test_guard_passes_safe_operation():
    guard = SecurityGuard()
    result = await guard.check_tool("read_file", {"path": "/home/user/test.py"})
    assert result.decision == "allow"

@pytest.mark.asyncio
async def test_guard_pre_filter_block():
    guard = SecurityGuard()
    result = await guard.pre_filter("rm -rf /some/path")
    assert result.decision == "block"
```

- [ ] **Step 2: Implement guard**

```python
# src/codeforge/security/guard.py
from __future__ import annotations

from dataclasses import dataclass, field
from codeforge.security.rule_filter import RuleFilter
from codeforge.security.tool_selfcheck import ToolSelfCheck
from codeforge.security.risk_classifier import RiskClassifier, RiskReport
from codeforge.security.approval import ApprovalGate
from codeforge.security.policy import SecurityPolicy
from codeforge.core.logger import get_logger


@dataclass
class ToolCheckResult:
    decision: str  # "allow" | "block" | "approve"
    layer: str = ""
    reason: str = ""
    risk: RiskReport | None = None


class SecurityGuard:
    """Orchestrates L1-L4 security checks."""

    def __init__(self, policy: SecurityPolicy | None = None) -> None:
        self._policy = policy or SecurityPolicy()
        self._rule_filter = RuleFilter(self._policy)
        self._tool_selfcheck = ToolSelfCheck()
        self._risk_classifier = RiskClassifier(self._policy.risk_threshold)
        self._approval_gate = ApprovalGate(self._policy.approval_timeout)
        self.logger = get_logger("codeforge.security.guard")

    async def pre_filter(self, text: str) -> ToolCheckResult:
        """Phase 1: Check raw user input."""
        # Check if the text itself contains dangerous commands
        result = self._rule_filter.check_command(text)
        if result.decision == "block":
            return ToolCheckResult(
                decision="block", layer="L1",
                reason=f"Input blocked: {result.reason}",
            )
        return ToolCheckResult(decision="allow", layer="L1")

    async def check_tool(self, tool_name: str, params: dict) -> ToolCheckResult:
        """Full L1-L4 check on a tool call."""
        # L1: Rule filter
        if tool_name == "bash":
            l1 = self._rule_filter.check_command(params.get("command", ""))
            if l1.decision == "block":
                return ToolCheckResult(decision="block", layer="L1", reason=l1.reason)
        if "path" in params:
            l1 = self._rule_filter.check_file_access(params["path"])
            if l1.decision == "block":
                return ToolCheckResult(decision="block", layer="L1", reason=l1.reason)

        # L2: Tool self-check
        l2 = self._tool_selfcheck.check(tool_name, params)
        if l2 == "suspicious":
            self.logger.info("L2 suspicious: %s", tool_name)

        # L3: AI risk classification
        risk = self._risk_classifier.classify(tool_name, params)

        if risk.score >= self._policy.risk_threshold:
            # L4: Human approval
            approval = await self._approval_gate.request_approval_async(
                tool_name, params,
                {"score": risk.score, "category": risk.category, "reason": risk.reason},
            )
            if approval in ("allow", "allow_all"):
                if approval == "allow_all":
                    self._approval_gate.add_session_allow(tool_name)
                return ToolCheckResult(
                    decision="allow", layer="L4",
                    risk=risk, reason="Human approved",
                )
            return ToolCheckResult(
                decision="block", layer="L4",
                risk=risk, reason="Human denied",
            )

        return ToolCheckResult(decision="allow", layer="L3", risk=risk)
```

- [ ] **Step 3: Run tests → pass**

- [ ] **Step 4: Commit**

```bash
git add src/codeforge/security/guard.py tests/unit/test_security_guard.py
git commit -m "feat(security): SecurityGuard L1-L4 orchestration"
```

### Task 5.7: Dispatcher — SubAgent Lifecycle Management

**Files:**
- Rewrite: `src/codeforge/agent/dispatcher.py`
- Test: `tests/unit/test_dispatcher.py`

- [ ] **Step 1: Write test**

```python
# tests/unit/test_dispatcher.py
import pytest
from codeforge.agent.dispatcher import Dispatcher, SubAgentTask
from codeforge.security.policy import SubAgentPolicy

@pytest.mark.asyncio
async def test_create_subagent_task():
    task = SubAgentTask(
        task_id="sa-1",
        role="auditor",
        prompt="Review auth.py",
        policy=SubAgentPolicy.for_role("auditor"),
    )
    assert task.task_id == "sa-1"
    assert task.policy.read_only is True
    assert task.status == "pending"

@pytest.mark.asyncio
async def test_dispatcher_run_subagent():
    dispatcher = Dispatcher()

    async def mock_agent_fn(prompt: str, tools: list[str], max_iter: int) -> str:
        return f"Result for: {prompt}"

    dispatcher._run_agent = mock_agent_fn
    result = await dispatcher.dispatch(
        role="auditor",
        prompt="Review auth.py for security issues",
        tools=["read_file", "grep", "glob"],
    )
    assert result.startswith("Result for:")
```

- [ ] **Step 2: Run test → fail**

- [ ] **Step 3: Implement dispatcher**

```python
# src/codeforge/agent/dispatcher.py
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
        """Execute a sub-agent with the given tools.
        In production, this creates a Claude call with constrained tool use.
        """
        from codeforge.agent.engine import AgentEngine
        # TODO: inject engine via kernel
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
```

- [ ] **Step 4: Run tests → pass**

- [ ] **Step 5: Commit**

```bash
git add src/codeforge/agent/dispatcher.py tests/unit/test_dispatcher.py
git commit -m "feat(agent): Dispatcher with sub-agent lifecycle"
```

### Task 5.8: Wire Security into Orchestrator + Agent

**Files:**
- Modify: `src/codeforge/core/orchestrator.py` (Phase 1: pre_filter)
- Modify: `src/codeforge/agent/engine.py` (tool call loop with SecurityGuard)

- [ ] **Step 1: Wire pre_filter into orchestrator Phase 1**

In `kernel.py` boot method, register security guard hook to orchestrator Phase.PRE_FILTER.

- [ ] **Step 2: Wire tool call security check into agent engine**

Modify `engine.py` to call `SecurityGuard.check_tool()` before each tool execution.

- [ ] **Step 3: Commit Phase 5**

```bash
git add src/codeforge/core/orchestrator.py src/codeforge/agent/engine.py
git commit -m "feat(security): wire security into orchestrator and agent"
git tag phase-5-security
```

---

## Phase 6: CLI Polish

Build a polished interactive terminal experience. Outcome: rich CLI with command system, streaming output, and status bar.

### Task 6.1: Shell — Interactive Loop

**Files:**
- Rewrite: `src/codeforge/cli/shell.py`
- Modify: `src/codeforge/cli/main.py`

- [ ] **Step 1: Implement Shell**

```python
# src/codeforge/cli/shell.py
from __future__ import annotations

import asyncio
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from prompt_toolkit.key_binding import KeyBindings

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
        self._session = PromptSession(
            history=FileHistory(".codeforge_history"),
            auto_suggest=AutoSuggestFromHistory(),
        )

    async def run(self) -> None:
        while True:
            try:
                text = await self._session.prompt_async(">>> ")
            except (EOFError, KeyboardInterrupt):
                break

            if not text.strip():
                continue

            if text.startswith("/"):
                await self._commands.handle(text)
                continue

            result = await self._orchestrator.handle(text)
            self._renderer.display(result)

    def stop(self) -> None:
        self.logger.info("Shell stopping")
```

- [ ] **Step 2: Update main.py to use Shell**

```python
# src/codeforge/cli/main.py (update)
import asyncio
import sys
from codeforge.core.config import load_config
from codeforge.core.kernel import Kernel
from codeforge.cli.shell import Shell
from codeforge.cli.renderer import Renderer


def main() -> None:
    try:
        config = load_config({})
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    asyncio.run(_async_main(config))


async def _async_main(config) -> None:
    kernel = Kernel(config)
    await kernel.boot()

    renderer = Renderer()
    shell = Shell(kernel.get_service("orchestrator"), renderer)  # type: ignore
    await shell.run()
    await kernel.shutdown()
```

- [ ] **Step 3: Verify the shell starts**

```bash
ANTHROPIC_API_KEY=sk-test codeforge
# Should show prompt ">>> "
# Type /exit to quit
```

- [ ] **Step 4: Commit**

### Task 6.2: Renderer

**Files:**
- Create: `src/codeforge/cli/renderer.py`

- [ ] **Step 1: Implement renderer**

```python
# src/codeforge/cli/renderer.py
from __future__ import annotations

from rich.console import Console
from rich.markdown import Markdown
from rich.syntax import Syntax
from rich.panel import Panel
from rich.table import Table
from rich import box
from pygments.lexers import PythonLexer

from codeforge.core.orchestrator import PhaseResult


class Renderer:
    def __init__(self) -> None:
        self._console = Console()

    def display(self, result: PhaseResult) -> None:
        if result.error:
            self._console.print(f"[red]Error: {result.error}[/red]")
            return

        if result.filtered:
            self._console.print(
                Panel(f"[red]Blocked: {result.filter_reason}[/red]", title="Security")
            )
            return

        if result.response:
            # Try to render as Markdown
            md = Markdown(result.response)
            self._console.print(md)

    def display_status(self, message: str) -> None:
        self._console.print(f"[dim]{message}[/dim]")

    def display_help(self, commands: dict) -> None:
        table = Table(box=box.SIMPLE)
        table.add_column("Command", style="cyan")
        table.add_column("Description")
        for cmd, desc in commands.items():
            table.add_row(cmd, desc)
        self._console.print(table)

    def display_memory(self, entries: list) -> None:
        for e in entries:
            self._console.print(f"[dim]{e.id}[/dim] {e.summary}")
```

- [ ] **Step 2: Commit**

### Task 6.3: Commands

**Files:**
- Create: `src/codeforge/cli/commands.py`

- [ ] **Step 1: Implement CommandRegistry**

```python
# src/codeforge/cli/commands.py
from __future__ import annotations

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

    async def handle(self, text: str) -> None:
        parts = text.strip().split(maxsplit=1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""

        handler = self._commands.get(cmd)
        if handler:
            await handler(args)
        else:
            print(f"Unknown command: {cmd}. Type /help for available commands.")

    async def _help(self, args: str) -> None:
        from codeforge.cli.renderer import Renderer
        Renderer().display_help({
            k: v.__doc__ or "" for k, v in self._commands.items()
        })

    async def _exit(self, args: str) -> None:
        self._shell.stop()
        raise EOFError()

    async def _clear(self, args: str) -> None:
        import os
        os.system("cls" if os.name == "nt" else "clear")

    async def _model(self, args: str) -> None:
        if args:
            print(f"Model set to: {args}")
        else:
            print("Usage: /model <model_name>")

    async def _memory(self, args: str) -> None:
        if args == "list":
            print("Memory entries: (not yet implemented)")
        elif args.startswith("search"):
            from codeforge.cli.renderer import Renderer
            print("Memory search results would appear here.")
        else:
            print("Usage: /memory list | search <query> | purge")

    async def _skills(self, args: str) -> None:
        print("Available skills: code_review, debug, refactor")

    async def _tools(self, args: str) -> None:
        print("Available tools: read_file, write_file, edit_file, bash, grep, glob")
```

- [ ] **Step 2: Commit Phase 6**

```bash
git add src/codeforge/cli/ src/codeforge/core/main.py
git commit -m "feat(cli): Shell, Renderer, and CommandRegistry"
git tag phase-6-cli
```

---

## Phase 7: Documentation

### Task 7.1: README

**Files:**
- Rewrite: `README.md`

Content: project overview, architecture diagram (ASCII), quickstart, 7-phase feature list, configuration reference, development guide.

### Task 7.2: Architecture Document

**Files:**
- Create: `docs/architecture.md`

Content: component diagram, data flow diagrams for each subsystem, lifecycle diagrams, security flow, sequence diagrams for typical interactions.

### Task 7.3: API Docs

Add docstrings to all public classes and methods. Generate Markdown documentation using `pydoc` or `mkdocs` config.

### Task 7.4: Teaching Walkthrough

Create `docs/tutorial.md` with step-by-step walkthrough showing:
1. Installing CodeForge
2. Running your first review
3. How memory works (visual)
4. How security gates work
5. Extending with custom Skills or Tools

- [ ] **Step 1: Commit Phase 7**

```bash
git add README.md docs/
git commit -m "docs: README, architecture, and tutorial"
git tag phase-7-docs
git tag v0.1.0
```

---

## Spec Coverage Check

| Spec Section | Task |
|---|---|
| §5.1 Kernel | Task 1.4 |
| §5.2 Orchestrator | Task 1.5 |
| §6.1 AtomicTool | Task 2.1 |
| §6.1 Tool implementations | Task 2.2 |
| §6.1 Skill base | Task 2.3 |
| §6.1 Catalog | Task 2.4 |
| §6.2 Intent Engine | Task 2.5 |
| §6.3 Gold Dataset | Task 2.5 (data schema referenced) |
| §7.1 Memory lifecycle | Task 3.6 |
| §7.2 Execute trace | Task 3.1 |
| §7.2 Reflect | Task 3.3 |
| §7.2 Refine | Task 3.4 |
| §7.2 Store | Task 3.2 |
| §7.2 Retrieve | Task 3.5 |
| §8.1 Four-segment prompt | Task 4.6 |
| §8.2 Cache strategy | Task 4.4 |
| §8.3 Token budget | Task 4.1 |
| §8.4 Summarizer | Task 4.3 |
| §8.5 Placeholder | Task 4.2 |
| §9.1 Four-layer security | Task 5.6 |
| §9.1 L1 RuleFilter | Task 5.2 |
| §9.1 L2 ToolSelfCheck | Task 5.3 |
| §9.1 L3 RiskClassifier | Task 5.4 |
| §9.1 L4 ApprovalGate | Task 5.5 |
| §9.3 Multi-agent model | Task 5.7 (dispatch structure) |
| §9.4 SubAgentPolicy | Task 5.1 |
| §10 CLI Shell | Tasks 6.1-6.3 |
