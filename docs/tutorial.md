# CodeForge Tutorial

## 1. Installation

```bash
git clone <repo-url> codeforge
cd codeforge
python -m venv .venv
.venv/Scripts/pip install -e .
.venv/Scripts/pip install pytest pytest-asyncio

# Set your API key
export ANTHROPIC_API_KEY=sk-...
```

## 2. First Run

```bash
codeforge
```

You'll see:
```
[INFO] codeforge.router.catalog: Skill registered: code_review
[INFO] codeforge.router.catalog: Skill registered: debug
[INFO] codeforge.router.catalog: Skill registered: refactor
[INFO] codeforge.memory.store: Store initialized
[INFO] codeforge.kernel: Kernel ready
[INFO] codeforge.main: CodeForge v0.1.0 ready
>>> █
```

Type `review this code` — the Orchestrator will route through all 6 phases and respond.

## 3. How Routing Works

Type `/skills` to see available Skills:

| Skill | Triggers | Tools |
|-------|----------|-------|
| code_review | "review", "审查", "check code" | read_file, grep, glob |
| debug | "debug", "bug", "fix", "error" | read_file, grep, bash, edit_file |
| refactor | "refactor", "重构", "rewrite" | read_file, write_file, edit_file, bash |

The router has two stages:

1. **Keyword recall**: Scans the query for trigger words (e.g., "review" → code_review)
2. **Confidence check**: If confidence < 0.7, falls back to `general_purpose`

## 4. Adding a Custom Skill

```python
# src/codeforge/router/skills/format_code.py
from codeforge.router.skills.base import Skill

class FormatCodeSkill(Skill):
    @property
    def name(self) -> str: return "format_code"

    @property
    def intent_triggers(self) -> list[str]:
        return ["format", "格式化", "beautify", "prettify"]

    @property
    def description(self) -> str:
        return "Format and beautify code files"

    @property
    def required_tools(self) -> list[str]:
        return ["read_file", "write_file", "bash"]

    @property
    def prompt_template(self) -> str:
        return "You are a code formatter. Format the code according to best practices."

    def compose(self, context: dict) -> list[dict]:
        return []

# Register it in main.py:
# catalog.register_skill(FormatCodeSkill())
```

Now `>>> format this file` will route to your custom Skill.

## 5. Understanding the Memory System

Type a query, then check memory:

```
>>> /memory list
```

Each task goes through:
1. **Execute** — Agent runs the task
2. **Reflect** — Analyzes what happened
3. **Refine** — Compresses to a KnowledgeEntry
4. **Store** — Saves to SQLite
5. **Retrieve** — On next similar query, recall is automatic

The `MemoryKeeper` in `src/codeforge/memory/keeper.py` orchestrates this cycle.

## 6. Security in Action

Try a dangerous command:

```
>>> delete everything
```

The SecurityGuard blocks it at L1 (RuleFilter):
```
╭─ Security ──────────────────────────────╮
│  Blocked: Command matches blocked pattern│
╰──────────────────────────────────────────╯
```

The four-layer chain:
- **L1**: Blocklist match (deterministic, no LLM)
- **L2**: Parameter validation (size, format checks)
- **L3**: Semantic risk scoring (0.0-1.0)
- **L4**: Human approval prompt (if score > threshold)

## 7. Running Tests

```bash
# All unit tests
pytest tests/unit/ -v

# Specific module
pytest tests/unit/test_intent.py -v

# Full test suite
pytest tests/ -v
```

## 8. Architecture Walkthrough

See [architecture.md](architecture.md) for detailed diagrams and data flows.

Key files to read:
- `src/codeforge/core/orchestrator.py` — The central pipeline
- `src/codeforge/router/intent.py` — Two-stage routing
- `src/codeforge/memory/keeper.py` — Memory lifecycle
- `src/codeforge/context/governor.py` — Four-segment prompt
- `src/codeforge/security/guard.py` — L1-L4 chain
