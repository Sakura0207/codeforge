# CodeForge — AI Coding Agent 系统设计文档

> 状态: 设计阶段 | 日期: 2026-06-11 | 作者: DevMind Team

## 1. 项目定位

CodeForge 是一个**教学级开源 AI Coding Agent CLI 系统**，参考 Claude Code 架构思路从零搭建，支持编码任务处理、上下文管理与多子 Agent 协同。纯 Python 实现，基于 Claude SDK。

**口号:** "Forge code with intelligence"

**目标:**
- 拿出一套可开源、可教学、带完整文档的参考实现
- 清晰展示分层路由、记忆闭环、上下文治理、多Agent安全审查四大子系统
- 模块边界清晰，每个子系统可独立阅读、测试和替换

## 2. 技术栈

| 维度 | 选择 | 理由 |
|------|------|------|
| 语言 | Python 3.12+ | 与 Claude SDK 生态最佳匹配 |
| LLM SDK | `anthropic` (Claude SDK) | Prompt Cache、Tool Use、Streaming |
| CLI 框架 | `prompt_toolkit` + `rich` | 交互式终端、Markdown 渲染 |
| 终端渲染 | `pygments` | 代码语法高亮 |
| 配置管理 | `pydantic` + `tomllib` | 类型安全配置 |
| 向量索引 | `chromadb` (嵌入式) | 轻量、无需外部服务 |
| 文档存储 | `sqlite3` (标准库) | 零依赖持久化 |
| 测试 | `pytest` + `pytest-asyncio` | 异步测试支持 |

## 3. 架构总览

采用**微核增强版 (Microkernel+)** 架构——在经典微核基础上引入轻量级 Orchestrator 编排请求生命周期。

```
┌──────────────────────────────────────────────────────────┐
│                      CLI Shell                           │
│              prompt_toolkit + rich + pygments             │
└────────────────────────┬─────────────────────────────────┘
                         │
┌────────────────────────▼─────────────────────────────────┐
│                  Core (Kernel + Orchestrator)             │
│     生命周期管理 / 请求编排 / 配置 / 日志                   │
└──┬──────────────┬─────────────┬──────────────┬───────────┘
   │              │              │              │
   ▼              ▼              ▼              ▼
┌──────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐
│Router│  │  Memory  │  │ Context  │  │   Security   │
│      │  │          │  │          │  │   & Multi-   │
│三层  │  │ 五阶段   │  │ 四段式   │  │   Agent      │
│解耦  │  │ 闭环     │  │ 上下文   │  │   四层审查    │
│二阶段│  │ 双引擎   │  │ 缓存友好 │  │   主-子协作   │
│召回  │  │ 存储     │  │ 占位符   │  │   约束执行    │
└──────┘  └──────────┘  └──────────┘  └──────────────┘
   │              │              │              │
   └──────────────┴──────┬───────┴──────────────┘
                         │
              ┌──────────▼──────────┐
              │   Agent Engine      │
              │ Claude SDK / Tools  │
              │ Streaming / SubAgt  │
              └─────────────────────┘
```

**边界规则:**
- 7 个顶层包各有唯一职责
- `core` 是唯一被所有包依赖的模块
- 包间禁止横向依赖（如 `router → memory`）
- 跨子系统协作统一走 `core.orchestrator` 编排

## 4. 目录结构

```
codeforge/
├── cli/                       # CLI Shell 层
│   ├── __init__.py
│   ├── main.py                # 入口点
│   ├── shell.py               # 交互式终端
│   ├── renderer.py            # 输出渲染
│   └── commands.py            # 内置命令
│
├── core/                      # 内核 + 编排
│   ├── __init__.py
│   ├── kernel.py              # 生命周期管理、服务注册
│   ├── orchestrator.py        # 请求生命周期编排
│   ├── config.py              # 配置管理
│   └── logger.py              # 结构化日志
│
├── router/                    # Skill Router 子系统
│   ├── __init__.py
│   ├── intent.py              # 意图识别引擎
│   ├── catalog.py             # Tool/Skill 目录注册中心
│   ├── atomic_tools/          # 原子 Tool 层
│   │   ├── __init__.py
│   │   ├── base.py            # Tool 基类
│   │   ├── file_ops.py        # 文件读写编
│   │   ├── shell.py           # Shell 执行
│   │   └── search.py          # 代码搜索
│   └── skills/                # 高层 Skill 层
│       ├── __init__.py
│       ├── base.py            # Skill 基类
│       ├── code_review.py     # 代码审查 Skill
│       ├── debug.py           # 调试 Skill
│       └── refactor.py        # 重构 Skill
│
├── memory/                    # 自进化记忆子系统
│   ├── __init__.py
│   ├── keeper.py              # 五阶段闭环编排
│   ├── store.py               # 存储后端
│   ├── reflector.py           # 反思器
│   ├── refiner.py             # 提炼器
│   ├── embedder.py            # 嵌入编码
│   ├── retriever.py           # 检索器
│   └── models.py              # 记忆数据模型
│
├── context/                   # 上下文治理子系统
│   ├── __init__.py
│   ├── governor.py            # 上下文编排
│   ├── summarizer.py          # 结构化摘要
│   ├── placeholder.py         # 缓存友好占位符
│   ├── budget.py              # Token 预算控制
│   ├── prompter.py            # Prompt 组装
│   └── cache.py               # 缓存命中追踪
│
├── security/                  # 安全与多Agent协作
│   ├── __init__.py
│   ├── guard.py               # 四层审查编排
│   ├── rule_filter.py         # L1: 规则过滤
│   ├── tool_selfcheck.py      # L2: Tool 自检
│   ├── risk_classifier.py     # L3: AI 风险分类
│   ├── approval.py            # L4: 人工确认
│   └── policy.py              # 安全策略定义
│
├── agent/                     # Agent 引擎
│   ├── __init__.py
│   ├── engine.py              # 主 Agent 执行引擎
│   ├── dispatcher.py          # 子Agent 分发管理
│   ├── tool_executor.py       # Tool Calling 执行
│   └── stream.py              # 流式响应处理
│
├── data/                      # 运行时数据（gitignore）
│   ├── memory/                # 持久化记忆文件
│   └── logs/                  # 执行日志
│
├── tests/                     # 测试
│   ├── unit/
│   ├── integration/
│   └── fixtures/
│
├── pyproject.toml
└── docs/
    └── architecture.md
```

## 5. Core：Kernel & Orchestrator

### 5.1 Kernel

职责：**创建一切、管理生命周期、不参与业务决策。**

```python
class Kernel:
    config: Config
    logger: Logger
    services: dict[str, Service]

    def boot(self) -> None:
        """依次初始化 6 个 Service"""
        # Config 加载 → Logger 就绪 → MemoryKeeper → SkillRouter
        # → ContextGovernor → SecurityGuard → AgentEngine

    def shutdown(self) -> None:
        """逆序安全关闭，确保 memory.store 刷盘"""
```

启动顺序（依赖顺序）:
1. Config 加载（pyproject.toml + 环境变量）
2. Logger 就绪
3. MemoryKeeper（需先于 Router，因 Router 可能查文档记忆）
4. SkillRouter（加载 Catalog，构建向量索引）
5. ContextGovernor
6. SecurityGuard（加载规则库 + 风险词典）
7. AgentEngine（注入 Claude SDK client，关联 Tool/Skill 注册表）

### 5.2 Orchestrator

职责：**定义一次请求的完整生命周期，按序调用各 Service，处理反馈闭环。**

六阶段请求生命周期：

```
用户输入
  │
  ├─ Phase 1: 安保预检
  │   SecurityGuard.pre_filter(text)
  │   → 规则层扫描，阻断/放行/标记
  │
  ├─ Phase 2: 记忆召回
  │   MemoryKeeper.retrieve(text)
  │   → 查相似历史任务 → 结构化经验列表
  │
  ├─ Phase 3: 意图路由
  │   SkillRouter.route(text)
  │   → 二阶段召回+精排 → 最佳匹配 Skill
  │
  ├─ Phase 4: 上下文组装
  │   ContextGovernor.build(skill, memory, history)
  │   → 四段式 Prompt 拼接 + 缓存优化
  │
  ├─ Phase 5: 执行（可多轮循环）
  │   AgentEngine.execute(context)
  │   → 每轮 Tool Call 前: SecurityGuard.check_tool()
  │   → 子 Agent: Dispatcher.spawn()
  │   → 返回执行结果 + 轨迹
  │
  └─ Phase 6: 记忆沉淀（异步非阻塞）
      MemoryKeeper.reflect_and_store(trace, result)
      → 反思 → 提炼 → 存储 → 索引更新
```

**设计要点:**
- Phase 5 是唯一可多轮的阶段（Agent 循环 Tool Calling）
- Phase 6 异步非阻塞——不阻塞用户看到结果
- Orchestrator 不含业务逻辑，只按序调用 Service 接口
- 各 Phase 的输入/输出类型固定，方便替换 Service 实现

## 6. Skill Router 子系统

核心特性：**三层解耦 + 二阶段意图识别**，路由准确率 90%+

### 6.1 三层架构

```
Catalog（目录注册中心）
  ├── Skill Layer（高层 Skill）
  │     组合多个 Tool，有明确的意图描述和触发条件
  │     例: "代码审查" "重构函数" "修 Bug"
  │
  └── Tool Layer（原子 Tool）
        最小可执行单元，每个 Tool 有 JSON Schema 和风险等级
        例: Read / Write / Edit / Bash / Grep / Glob
```

**AtomicTool 基类:**

```python
class AtomicTool:
    name: str              # "read_file"
    description: str       # LLM 可读的功能描述
    schema: dict           # JSON Schema (Claude tool_use 输入)
    risk_level: RiskLevel  # SAFE | READONLY | WRITE | DANGEROUS
    requires_approval: bool

    async def execute(self, params: dict) -> ToolResult: ...
```

**Skill 基类:**

```python
class Skill:
    name: str              # "code_review"
    intent_triggers: list[str]  # ["审查代码", "review this", ...]
    description: str       # 详细描述（用于 embedding 索引）
    required_tools: list[str]  # ["read_file", "grep", "write_file"]
    prompt_template: str   # Skill 专属 System Prompt 片段

    def compose(self, context: dict) -> SkillPlan: ...
```

### 6.2 二阶段意图识别

```
用户输入: "帮我看下 auth.py 有没有安全问题"
  │
  ├─ Stage 1: 粗召回 (Recall)
  │   - 输入 embedding → 向量索引 Top-20
  │   - 关键词 TF-IDF 补充通道（防止小众表达遗漏）
  │   - 本地 chromadb，毫秒级
  │
  ├─ Stage 2: 精排 (Rerank)
  │   - 取 Top-20 候选
  │   - 轻量 LLM (Haiku) pairwise 打分: 1-5 分
  │   - 返回最高分 Skill + confidence
  │   - 分数低于阈值 → 回退 GeneralPurpose Skill
  │
  ▼
最佳匹配: "security_review" Skill (4.8/5)
```

### 6.3 Gold Dataset 格式

用于路由评测：

```json
{
  "query": "帮我看下 auth.py 有没有安全问题",
  "expected_skill": "security_review",
  "distractors": ["code_review", "debug", "refactor"],
  "difficulty": "medium"
}
```

## 7. 自进化记忆系统

核心特性：**五阶段闭环**，重复描述成本下降 70%

### 7.1 五阶段流程

```
执行 (Execute) → 反思 (Reflect) → 提炼 (Refine) → 存储 (Store) → 复用 (Retrieve)
  ↑                                                                      │
  └────────────────── 下次同类任务 ──────────────────────────────────────┘
```

### 7.2 各阶段详设

#### Stage 1: 执行 (Execute)
Agent 正常执行任务，MemoryKeeper 不介入，仅收集 ExecutionTrace：

```python
@dataclass
class ExecutionTrace:
    task_id: str
    user_query: str
    routed_skill: str
    tool_calls: list[ToolCallRecord]
    final_result: str
    token_usage: int
    success: bool
    errors: list[str]
    timestamp: datetime
```

#### Stage 2: 反思 (Reflect)
用 Haiku 模型做三问分析：

```python
class Reflector:
    async def reflect(self, trace: ExecutionTrace) -> ReflectionNote:
        """
        三问:
        1. 任务成功/失败的根因？
        2. 路由是否正确？
        3. 有什么可以改进的？

        返回: ReflectionNote(root_cause, route_accuracy, lesson, tags)
        """
```

#### Stage 3: 提炼 (Refine)
原始轨迹 + 反思 → 压缩为结构化知识：

```python
@dataclass
class KnowledgeEntry:
    id: str                    # hash(task_query + timestamp)
    type: KnowledgeType        # SKILL_SUPPLEMENT | PATTERN | WARNING
    summary: str               # 一句话总结
    context: str               # 完整上下文
    embedding: list[float]     # 向量编码
    source_task_id: str        # 追溯来源
    trigger_keywords: list[str]
    tags: list[str]
    reuse_count: int = 0       # 复用计数
    created_at: datetime
    expires_at: datetime | None
```

三类输出:
- **SKILL_SUPPLEMENT** — 追加到 Skill 目录
- **PATTERN** — "遇到 X 类问题，用 Y 方法，注意 Z"
- **WARNING** — "对 XX 文件不要执行 DD 操作"

#### Stage 4: 存储 (Store)
双引擎架构：

```
Store
├── SQLite — KnowledgeEntry 全量字段，按类型/标签/时间查询
└── ChromaDB — embedding 向量索引，毫秒级 Top-K 召回
```

写入: Refiner 输出 → SQLite 写入 → 向量索引增量更新

#### Stage 5: 复用 (Retrieve)
Orchestrator Phase 2 调用：

```python
class Retriever:
    async def retrieve(self, query: str, k: int = 5) -> list[KnowledgeEntry]:
        """双通道召回:
        1. 向量相似度 → Top-15
        2. 关键词/Tag 精确匹配 → Top-10
        3. 合并去重，按 (相似度 × 复用次数 × 时效衰减) 排序
        4. 返回 Top-K
        """

    async def inject_into_context(self, entries, governor) -> str:
        """记忆 → Prompt 可用上下文片段"""
```

### 7.3 记忆治理

- **衰减:** reuse_count 低的记忆按时间衰减权重
- **合并:** 相似度 > 0.95 的新旧记忆自动合并，reuse_count 累加
- **手动管理:** `/memory list` `/memory search` `/memory purge`

## 8. 上下文治理子系统

核心特性：**四段式上下文 + 缓存友好占位符**，Token 开销降低 40%

### 8.1 四段式 Prompt 结构

```
┌─────────────────────────────────────────────┐
│  Segment A: IMMUTABLE（缓存永驻区）           │
│  - System Prompt（角色定义）                  │
│  - 当前 Skill 的 prompt_template             │
│  - 安全策略注入                              │
│  - Tool Schema 定义                          │
│  特点: 内容稳定 → Claude Prompt Cache 完全命中 │
├─────────────────────────────────────────────┤
│  Segment B: SEMI-STABLE（半稳定区）           │
│  - 项目级上下文（文件树摘要、依赖图骨架）       │
│  - 记忆召回注入（KnowledgeEntry 摘要列表）     │
│  特点: 随任务变化但幅度可控                   │
├─────────────────────────────────────────────┤
│  Segment C: VOLATILE（易变区）                │
│  - 压缩后的对话历史（关键轮次）                │
│  - 本次 Tool Call 结果                       │
│  - 当前任务进度                               │
│  特点: 每轮必变，不做缓存                      │
├─────────────────────────────────────────────┤
│  Segment D: PLACEHOLDER（占位符区）            │
│  - {FILE_CONTENT}        ← 按需填入           │
│  - {MEMORY_FULL}         ← 按需展开           │
│  - {CODEBASE_CONTEXT}    ← 按需注入           │
│  - {SAFETY_REPORT}       ← 安全审查结果        │
│  特点: 占位符本身被缓存，内容延迟加载           │
└─────────────────────────────────────────────┘
```

### 8.2 缓存策略

```python
class CacheManager:
    def compute_segments(self, ...) -> PromptSegments:
        """
        Segment A: 标记 cache_control 断点
        Segment B: 标记新的 cache_control 断点
        Segment C+D: 动态部分，不标记

        Segment A 的 hash 仅在 Skill 切换或 Tool 集变更时才变化
        → 大部分请求中 A 段完全命中
        """
```

**缓存命中效果预估:**

| 场景 | A 段命中 | B 段命中 | 节省比例 |
|------|---------|---------|---------|
| 同 Skill 连续多轮 | ✓ | ✓ | ~50% |
| 同 Skill 新任务 | ✓ | ✗ | ~35% |
| 不同 Skill 首次 | ✗ | ✗ | 0% (cold start) |
| 子 Agent (继承 A) | ✓ | ✗ | ~30% |

### 8.3 Token 预算控制

```python
class TokenBudget:
    max_context: int = 200_000
    reserve_for_output: int = 16_000

    def allocate(self, segments: PromptSegments) -> BudgetAllocation:
        """按优先级分配:
        1. Segment A: 固定
        2. Segment B: 按需求
        3. Segment C: 剩余 − reserve
        4. Segment D: 按 placeholder 优先级逐项填入
        """
```

### 8.4 结构化摘要器

```python
class Summarizer:
    async def compress(self, history, target_tokens) -> CompressedHistory:
        """
        策略:
        1. 保留最近 3 轮完整对话
        2. 较早轮次 → 轻量模型生成结构化摘要:
           - 用户问了什么
           - Agent 做了什么关键操作
           - 改了什么文件
           - 是否有未解决问题
        3. 摘要格式稳定 → 可被 Segment B 缓存
        """
```

### 8.5 Placeholder 延迟加载

```python
class PlaceholderManager:
    placeholders = {
        "{FILE_CONTENT}": FileLoader(max_files=5),
        "{MEMORY_FULL}": MemoryExpander(max_entries=3),
        "{CODEBASE_CONTEXT}": CodebaseExplorer(auto_inject=True),
        "{SAFETY_REPORT}": SafetyReporter(),
    }

    async def resolve(self, name: str, context: dict) -> str:
        """仅当 LLM 明确需要时才展开 placeholder 内容"""
```

## 9. 安全与多Agent协作子系统

核心特性：**四层审查 + 主-子约束执行**

### 9.1 四层安全审查

```
Tool Call 请求
  │
  ├─ L1: 规则过滤器 (RuleFilter)
  │   确定性匹配，无 LLM 调用，纳秒级
  │   - 高危命令黑名单
  │   - 敏感路径保护
  │   - 网络调用白名单
  │   - workspace 边界约束
  │   输出: BLOCK | PASS | ESCALATE
  │   保证: BLOCK 的操作 100% 不到达下一层
  │
  ├─ L2: Tool 自检 (ToolSelfCheck)
  │   每个 Tool 自己的安全校验
  │   - 参数合理性
  │   - 边界条件
  │   - 上下文一致性
  │   输出: SAFE | SUSPICIOUS | DANGEROUS
  │
  ├─ L3: AI 风险分类 (RiskClassifier)
  │   轻量模型 (Haiku) 语义级风险判断
  │   - 操作的业务意图是否合理？
  │   - 是否存在隐式风险？
  │   输出: RiskReport(score, category, reason)
  │   阈值 > 0.7 → 进入 L4
  │
  └─ L4: 人工确认 (ApprovalGate)
      交互式确认:
      - 展示操作 + 参数 + 风险评分
      - 用户: [Allow] [Allow All] [Deny] [Modify]
      - "Allow All" 仅当前 Skill 会话有效
      - 120s 超时自动拒绝
```

### 9.2 安全策略

```python
@dataclass
class SecurityPolicy:
    # L1: 规则层
    blocked_commands: list[str]
    blocked_paths: list[str]
    allowed_domains: list[str]
    workspace_boundary: str

    # L3: AI 分类层
    risk_threshold: float = 0.7
    risk_categories: dict

    # L4: 确认层
    session_allow_all: set[str]
    approval_timeout: int = 120
```

### 9.3 多Agent协作模型

```
用户输入: "重构整个项目的认证模块"
  │
  ├─ 主 Agent (Planner)
  │   完整 Tool 集 + 子Agent管理权限
  │   职责: 理解意图 → 拆解子任务 → 分派 → 整合结果
  │
  ├─ 拆解为子任务:
  │   Subtask A: 审计现有 auth 代码
  │   Subtask B: 设计新 auth 接口
  │   Subtask C: 实现新 auth（安全约束环境）
  │   Subtask D: 迁移调用方代码
  │   Subtask E: 运行测试验证
  │
  └─ 子 Agent（可并行执行）
      每个子 Agent:
      - 继承主 Agent 的 Context A+B 段
      - 拥有受限 Tool 集
      - 有独立 Token 预算
      - 可选的隔离工作区 (worktree)
```

### 9.4 子Agent安全约束

```python
class SubAgentPolicy:
    agent_role: str           # "auditor" | "implementer" | "tester"
    allowed_tools: list[str]  # 白名单
    denied_tools: list[str]   # 黑名单
    read_only: bool = False
    max_iterations: int = 15
    token_budget: int = 50_000
    timeout_seconds: int = 300
    workspace: str | None     # 隔离工作区路径

    @classmethod
    def for_role(cls, role: str) -> "SubAgentPolicy":
        """按角色返回预设策略"""
```

**关键安全规则:** 子Agent 永远不能绕过安全审查——所有 Tool Call 必须经过主 Agent 的 SecurityGuard。并行子Agent 的 L4 确认统一走主 Agent 通道，全局锁防止同时弹出多个确认提示。

## 10. CLI Shell

### 10.1 交互模型

```
$ codeforge
╭─ CodeForge ─────────────────────────────────╮
│  Model: claude-opus-4-8  |  Skill: auto     │
│  Tokens: 0 used  |  Memory: 127 entries     │
╰─────────────────────────────────────────────╯
>>> 帮我看下 auth.py 有没有安全问题

[Router] → skill:security_review  (0.92)
[Memory] → 3 related memories loaded
[Agent]  → 正在审查 auth.py...

## 🔒 安全审查报告：auth.py
...
[✓] 审查完成  |  tokens: 4.2k  |  time: 3.2s

>>> █
```

### 10.2 内置命令

| 命令 | 功能 |
|------|------|
| `/help` | 显示帮助 |
| `/model` | 切换模型 (opus/sonnet/haiku) |
| `/memory` | 记忆管理 (list/search/purge/export) |
| `/skills` | 列出可用 Skill |
| `/tools` | 列出原子 Tool |
| `/clear` | 重置对话历史 |
| `/undo` | 撤销上次文件修改 |
| `/diff` | 查看当前会话改动 |
| `/config` | 查看/修改配置 |
| `/exit` | 退出 |

### 10.3 输入处理

```python
class Shell:
    def run(self):
        while True:
            user_input = self.prompt()
            if user_input.startswith("/"):
                self.handle_command(user_input)    # 内置命令，不走编排
            else:
                response = await self.orchestrator.handle(user_input)
                self.renderer.display(response)
```

### 10.4 渲染能力

- Markdown → 终端富文本（标题/粗体/列表/代码块带语法高亮）
- Diff 片段 → 绿色+/红色−
- 进度 → 实时流式输出（打字机效果）
- 状态行 → 底部固定状态栏

## 11. 关键数据流

### 11.1 典型请求完整流程

```
1. 用户输入 → Shell
2. Shell → Orchestrator.handle(text)
3. Orchestrator:
   a. SecurityGuard.pre_filter(text)      → 文本安全检查
   b. MemoryKeeper.retrieve(text)         → 召回相关记忆
   c. SkillRouter.route(text)             → 意图识别
   d. ContextGovernor.build(...)          → 四段式 Prompt
   e. AgentEngine.execute(context):       → 执行（可能多轮）
      - 每轮 Tool Call → SecurityGuard.check_tool()
      - 子Agent 需要时 → Dispatcher.spawn()
   f. MemoryKeeper.reflect_and_store(...) → 记忆沉淀（异步）
4. Orchestrator → Shell
5. Shell → Renderer → 终端输出
```

### 11.2 异步记忆沉淀

```
AgentEngine.execute() 完成
  │
  ├─→ Orchestrator 立即返回结果给 Shell  (不等待记忆)
  │
  └─→ 后台: MemoryKeeper.reflect_and_store(trace)
       ├─ Reflector.reflect(trace)      → ReflectionNote
       ├─ Refiner.refine(trace, note)   → KnowledgeEntry
       ├─ Store.write(entry)            → SQLite
       └─ Store.update_index(entry)     → ChromaDB
```

## 12. 实现阶段划分

| 阶段 | 内容 | 产物 |
|------|------|------|
| Phase 1: 骨架 | Core (Kernel, Orchestrator, Config, Logger) + Agent Engine 基础 | 可启动的空壳 CLI |
| Phase 2: Router | Tool 基类 + Skill 基类 + Catalog + Intent 引擎 + Gold Dataset | 路由可用，含评测 |
| Phase 3: Memory | Keeper + Reflector + Refiner + Store + Retriever + 五阶段闭环 | 记忆可回忆自进化 |
| Phase 4: Context | Governor + Summarizer + Placeholder + Budget + Cache | 上下文治理就绪 |
| Phase 5: Security | RuleFilter + ToolSelfCheck + RiskClassifier + Approval + SubAgentDispatch | 安全审查 + 多Agent |
| Phase 6: CLI | Shell + Renderer + Commands + 交互体验打磨 | 完整可用产品 |
| Phase 7: 文档 | README + architecture.md + API docs + 教学材料 | 可开源发布 |

---

## 附录

### A. 术语表

| 术语 | 定义 |
|------|------|
| AtomicTool | 最小可执行单元，如 ReadFile、Bash |
| Skill | 多个 Tool 的组合，对应一个编码能力 |
| Catalog | Tool 和 Skill 的注册中心 + 向量索引 |
| Intent Recognition | 将用户自然语言映射到最佳 Skill |
| ExecutionTrace | 单次任务执行的完整记录 |
| KnowledgeEntry | 从执行中提炼的结构化可复用知识 |
| Context Governor | 上下文治理的总控制器 |
| Placeholder | Prompt 中的延迟加载占位符 |
| SecurityGuard | 四层安全审查编排器 |
| SubAgent | 被主 Agent 派发的受限执行 Agent |

### B. 关键指标

| 指标 | 目标 | 测量方法 |
|------|------|----------|
| 路由准确率 | 90%+ | Gold Dataset 自动化测试 |
| 重复描述成本下降 | 70% | 同类任务前后对比 |
| Token 开销降低 | 40% | Cache 命中率 × 单次节省 |
| 高风险拦截率 | 100% (L1) | 规则层覆盖测试 |
