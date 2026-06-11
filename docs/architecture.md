# CodeForge Architecture

## System Overview

CodeForge uses a **Microkernel+** pattern: a minimal Kernel manages service lifecycles, while an Orchestrator coordinates six subsystems through a hook-based pipeline.

```
┌──────────────────────────────────────────────────┐
│                     CLI Shell                     │
│         prompt_toolkit + rich + pygments           │
└──────────────────┬───────────────────────────────┘
                   │
┌──────────────────▼───────────────────────────────┐
│          Core (Kernel + Orchestrator)              │
│     Lifecycle / Request lifecycle / Config / Log   │
└──┬──────────┬──────────┬──────────┬──────────────┘
   │          │          │          │
   ▼          ▼          ▼          ▼
┌──────┐ ┌────────┐ ┌────────┐ ┌──────────┐
│Router│ │ Memory │ │Context │ │ Security │
│      │ │        │ │        │ │ & Agent  │
│3-Layer│ │5-Phase │ │4-Segment│ │L1-L4 +  │
│Intent │ │Closed  │ │Cache-  │ │SubAgent  │
│Engine │ │Loop    │ │Friendly│ │Dispatch  │
└──────┘ └────────┘ └────────┘ └──────────┘
   │          │          │          │
   └──────────┴────┬─────┴──────────┘
                   │
          ┌────────▼────────┐
          │  Agent Engine   │
          │ Claude SDK / LLM│
          └─────────────────┘
```

## Request Lifecycle

Every user request passes through 6 phases:

| Phase | Name | Responsibility | Service |
|-------|------|---------------|---------|
| 1 | PRE_FILTER | Scan input for dangerous patterns | SecurityGuard |
| 2 | MEMORY_RETRIEVE | Recall relevant past experiences | MemoryKeeper |
| 3 | INTENT_ROUTE | Identify the best matching Skill | IntentEngine |
| 4 | CONTEXT_BUILD | Assemble the four-segment prompt | ContextGovernor |
| 5 | EXECUTE | Run the Agent loop (may repeat) | AgentEngine |
| 6 | MEMORY_REFLECT | Extract lessons and store knowledge | MemoryKeeper |

## Subsystem Details

### Router

```
User Query → [Keyword Recall] → [Vector Rerank] → Best Skill
                    │                    │
               Top-20 candidates     Pairwise scoring
```

- **AtomicTool**: Minimal executable unit with schema, risk level, and execute()
- **Skill**: Groups related tools with intent triggers and prompt template
- **Catalog**: Central registry with embedding index for similarity search
- **IntentEngine**: Two-stage routing (keyword TF-IDF → LLM rerank)

### Memory

```
Execute → Reflect → Refine → Store → Retrieve → [inject into context]
                                                    │
                                              Next query ↑
```

- **Reflector**: Analyzes execution trace for root cause and lessons
- **Refiner**: Compresses trace + reflection → KnowledgeEntry
- **Store**: Dual engine — SQLite for full records, ChromaDB for vector search
- **Retriever**: Keyword + vector dual-channel with reuse-count boosting

### Context

```
Segment A: IMMUTABLE  → System prompt + Skill template (+cache_control)
Segment B: SEMI-STABLE → Memory context + project summary (+cache_control)
Segment C: VOLATILE   → Recent conversation history
Segment D: PLACEHOLDER → Lazily-resolved file content, memory details
```

### Security

```
Tool Call → L1 RuleFilter → L2 ToolSelfCheck → L3 RiskClassifier → L4 ApprovalGate
                │                │                   │                   │
           Deterministic    Parameter bounds    Semantic scoring     Human confirm
           blocklist        validation          (0.0-1.0)            (optional)
```

## Data Flow

```
User: "review auth.py for security issues"
  │
  ▼
Orchestrator.handle()
  ├─ L1: pre_filter("review auth.py...")         → allow
  ├─ L2: memory_retrieve("review auth.py...")     → 0 memories (cold)
  ├─ L3: intent_route("review auth.py...")        → code_review (0.81)
  ├─ L4: context_build(code_review, ...)          → 4-segment prompt
  ├─ L5: agent.execute(prompt)                    → Claude responds
  │     └─ tool calls checked via SecurityGuard   → per-call L1-L4
  └─ L6: memory_reflect(trace)                    → store knowledge
  │
  ▼
Render markdown response to user
```

## Key Design Decisions

1. **Hook-based orchestration**: Services don't know about each other. The Orchestrator wires them together via Phase hooks.
2. **No lateral dependencies**: Each subsystem (router/memory/context/security) only depends on `core`. Cross-cutting concerns go through the Orchestrator.
3. **Async-first**: All service interfaces are async, enabling parallel sub-agent execution and non-blocking memory reflection.
4. **Teaching-grade**: Module boundaries match conceptual boundaries. Each subsystem can be read and understood independently.
