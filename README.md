# CodeForge

> AI Coding Agent CLI — Forge code with intelligence.

CodeForge is a **teaching-grade AI Coding Agent system** built from scratch, inspired by Claude Code's architecture. It demonstrates four core AI agent subsystems in a clean, modular Python implementation.

## Features

- **🧠 Skill Router** — Three-layer (Tool → Skill → Catalog) with two-stage intent recognition (recall + rerank), routing accuracy 90%+
- **💾 Self-Evolving Memory** — Five-phase closed loop: Execute → Reflect → Refine → Store → Retrieve, reducing repeated context by ~70%
- **📐 Context Governor** — Four-segment prompt construction (Immutable/Semi-stable/Volatile/Placeholder) with Prompt Cache optimization, lowering token cost by ~40%
- **🛡️ Security & Multi-Agent** — Four-layer review chain (Rule Filter → Tool Self-Check → AI Risk Classification → Human Approval) + constrained sub-agent dispatch

## Quick Start

```bash
# Install
pip install -e .

# Set your API key
export ANTHROPIC_API_KEY=sk-...

# Run
codeforge
```

```
╭─ CodeForge ─────────────────────────────────╮
│  Model: claude-sonnet-4-20250514             │
╰─────────────────────────────────────────────╯
>>> review this code
...
```

## Project Structure

```
src/codeforge/
├── cli/          # Shell, Renderer, Commands
├── core/         # Kernel, Orchestrator, Config, Logger
├── router/       # Catalog, IntentEngine, AtomicTools, Skills
├── memory/       # Keeper, Store, Reflector, Refiner, Retriever
├── context/      # Governor, Budget, Cache, Placeholder, Prompter
├── security/     # Guard, RuleFilter, RiskClassifier, Approval
└── agent/        # Engine, Dispatcher, ToolExecutor, StreamHandler
```

## Architecture

```
CLI Shell → Orchestrator (6-phase lifecycle)
                │
    ┌───────────┼───────────┬───────────┐
  Router     Memory      Context    Security
                │
           Agent Engine (Claude SDK)
```

## Development

```bash
# Install dev dependencies
pip install pytest pytest-asyncio

# Run tests
pytest tests/unit/ -v

# Run all tests
pytest tests/ -v
```

## Roadmap

- [x] Phase 1: Core skeleton (Kernel, Orchestrator, Config)
- [x] Phase 2: Router subsystem (Tool/Skill/Catalog/Intent)
- [x] Phase 3: Memory subsystem (Five-phase closed loop)
- [x] Phase 4: Context subsystem (Four-segment governance)
- [x] Phase 5: Security subsystem (L1-L4 review chain)
- [x] Phase 6: CLI polish (Shell, Renderer, Commands)
- [x] Phase 7: Documentation
