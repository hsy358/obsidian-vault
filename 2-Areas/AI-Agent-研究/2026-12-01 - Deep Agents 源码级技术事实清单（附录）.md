---
title: Deep Agents 源码级技术事实清单（附录，完整版）
date: 2026-12-01
type: appendix
subject: github.com/langchain-ai/deepagents @ 0.7.43（MIT）
parent_note: 2026-12-01 - Deep Agents 分析 - LangChain 官方生产级 Agent Harness 与德勤借鉴点.md
tags: [Deep-Agents, LangGraph, LangChain, 源码分析, 附录, 威胁模型, Middleware, Backend, 德勤项目]
method: 2026-12-01 实际下载 deepagents-0.7.43-py3-none-any.whl 解包源码（59 个 .py，约 32,215 行）+ GitHub API 实时查询 + 官方文档 .md 原文
---

> 本文件是主笔记《2026-12-01 - Deep Agents 分析》的**完整证据附录**，保留全部源码级细节与证据链接。
> 主笔记是提炼后的结论；本附录是可核查的原始事实清单。
> 未找到的项一律标注"未找到"，不编。

# Deep Agents — 源码级技术事实清单（2026-12-01）

> 调研时点：2026-12-01。所有版本号、API、文件路径均来自当日拉取的 PyPI wheel 源码 + GitHub API（`main` 分支）+ 官方文档。
> 源码获取方式：`pip download deepagents==0.7.43` 解包 wheel（本报告所有 Python 结论均直接读自该源码），GitHub 侧用 `api.github.com/repos/langchain-ai/deepagents/git/trees/main?recursive=1`（raw.githubusercontent 在本机被墙，已绕过）。

---

## A. 仓库与工程事实

### A1. 版本与依赖

| 项 | Python (`deepagents`) | TypeScript (`deepagents`) |
|---|---|---|
| 最新版 | **0.7.43**（2026-11-28 发布） | **1.17.1**（2026-11-24 发布） |
| 仓库 | `github.com/langchain-ai/deepagents`（monorepo，MIT） | `github.com/langchain-ai/deepagentsjs`（独立仓库，MIT） |
| 创建时间 | 2025-07-27 | 2025-08-04 |
| Stars / Forks | 31,700 / 4,186 | 1,657 / 317 |
| Open issues | 238（搜索 API 口径 179） | 145 |
| Python 版本 | `>=3.11,<4.0`（classifier 到 3.14） | Node 侧 ESM（`"type": "module"`） |
| 依赖下限 | `langchain>=1.5.2,<2.0.0`、`langchain-core>=1.8.5`、`langgraph>=1.2.24,<2.0.0`、`langsmith>=0.16.2` | peerDeps：`langchain@^1.6.4`、`@langchain/core@^1.3.7`、`@langchain/langgraph@^1.6.1`、`@langchain/langgraph-checkpoint@^1.2.0`、`langsmith>=0.11.0 <1.0.0` |
| 成熟度 | `Development Status :: 4 - Beta` | npm dist-tags 同时有 `beta/1.0.0-beta.2`、`rc/1.13.4-rc.0`、`alpha/1.9.0-alpha.1` — 标签较乱 |

**结论**：**必须 LangChain 1.x + LangGraph 1.x**（硬性 floor）。Deep Agents 本质是 LangChain 1.x `create_agent()` 之上的封装层，不是独立 runtime。TS 版 `deepagents@1.17.1` 的版本号与 Python `0.7.43` **不对齐**，两边是独立发版节奏（Python 0.x，TS 1.x）。

> ⚠️ 注意 monorepo 里还有 `deepagents-code`（PyPI `deepagents-code==0.2.16`，CLI 产品，类似 Claude Code）和 `deepagents-talon`（`0.1.2`，多渠道机器人）。这些不是 harness SDK 本体。

证据：[PyPI JSON](https://pypi.org/pypi/deepagents/json)、[npm registry](https://registry.npmjs.org/deepagents)、[GitHub API repo](https://api.github.com/repos/langchain-ai/deepagents)、[METADATA in wheel](https://pypi.org/pypi/deepagents/0.7.43/json)、[deepagentsjs repo](https://api.github.com/repos/langchain-ai/deepagentsjs)

### A2. 仓库目录结构

Monorepo（release-please + pnpm workspace）：

```
libs/
├── deepagents/     ← Python SDK（174 文件）
├── code/           ← Deep Agents Code CLI (deepagents-code)
├── talon/          ← deepagents-talon（Discord/Slack/Telegram/WhatsApp 渠道）
├── acp/            ← Agent Client Protocol
├── partners/       ← 第三方 sandbox 适配（daytona / modal / runloop / vercel / e2b）
├── evals/          ← 评测集 + 统一记分卡
└── openwiki/ (根级) ← 仓库 wiki 生成
```

**`libs/deepagents/deepagents/` 包内模块**（wheel 实测，共 59 个 .py，约 32,215 行）：

| 模块 | 行数 | 职责（一句话） |
|---|---|---|
| `graph.py` | 1,049 | 唯一公开入口 `create_deep_agent()`，负责组装 middleware 栈 / backend / subagent 图 / prompt |
| `middleware/` | 15,410 | 全部 harness 能力（见 B 节） |
| `backends/` | 10,274 | 可插拔文件系统 + 沙箱执行后端（见 C 节） |
| `profiles/` | 4,577 | Harness/Provider Profile：按模型打 system prompt / 工具集 / middleware 补丁 |
| `_models.py` | — | `resolve_model()` / provider 别名映射 / OpenRouter 版本检查 |
| `_tools.py` | — | 内置工具工具工厂 |
| `_excluded_middleware.py` | — | profile 级 middleware 排除的校验与「审计」（非审计账本，见 E 节） |
| `_api/deprecation.py` | — | 弃用告警 |

`middleware/` 内部细分：`filesystem.py`(178KB 最大)、`async_subagents.py`(79KB)、`summarization.py`(104KB)、`skills.py`(57KB)、`rubric.py`(62KB)、`subagents.py`(51KB)、`memory.py`、`patch_tool_calls.py`、`unsupported_content.py`，加一批私有辅助模块 `_blob_offload / _fs_interrupt / _message_eviction / _overflow_clip / _parent_notifier / _prompt_caching / _skill_tools / _tool_disclosure / _tool_exclusion / _video`。

证据：[git tree API](https://api.github.com/repos/langchain-ai/deepagents/git/trees/main?recursive=1)、[libs/deepagents/deepagents/](https://github.com/langchain-ai/deepagents/tree/main/libs/deepagents/deepagents)

### A3. `create_deep_agent()` 完整签名

```python
def create_deep_agent(
    model: str | BaseChatModel | None = None,
    tools: Sequence[BaseTool | Callable | dict[str, Any]] | None = None,
    *,
    system_prompt: str | SystemMessage | None = None,
    middleware: Sequence[AgentMiddleware[StateT_co, ContextT]] = (),
    subagents: Sequence[SubAgent | CompiledSubAgent | AsyncSubAgent] | None = None,
    skills: list[str] | None = None,
    memory: list[str] | None = None,
    permissions: list[FilesystemPermission] | None = None,
    backend: BackendProtocol | None = None,
    interrupt_on: dict[str, bool | InterruptOnConfig] | None = None,
    response_format: ResponseFormat[ResponseT] | type[ResponseT] | dict[str, Any] | None = None,
    state_schema: type[DeepAgentState] | None = None,
    context_schema: type[ContextT] | None = None,
    checkpointer: Checkpointer | None = None,
    store: BaseStore | None = None,
    debug: bool = False,
    name: str | None = None,
    cache: BaseCache | None = None,
) -> CompiledStateGraph[AgentState[ResponseT], ContextT, InputAgentState, OutputAgentState[ResponseT]]
```

关键语义（源码 docstring 逐条核实）：
- `model=None`（默认 `claude-sonnet-4-6`）**已弃用**，0.5.3 起告警，**1.0.0 将移除**；参数类型将从 `... | None` 变为 `...`。
- `tools=` 是**纯增量**，永不删除内置工具；想下线内置工具需用 `HarnessProfile.excluded_tools` 或自传 `FilesystemMiddleware(tools=[...])`。
- `system_prompt` 拼装顺序固定为 `USER → BASE → SUFFIX`（BASE/SUFFIX 来自 harness profile）。
- `permissions` 有三种 `mode`：`allow` / `deny` / `interrupt`；存在 `interrupt` 规则时**自动装** `HumanInTheLoopMiddleware`，并与 `interrupt_on=` 合并（用户传入的 per-tool 优先）。
- `backend` 默认 `StateBackend()`。
- `state_schema` 必须是 `DeepAgentState` 的 TypedDict 子类；会透传给 declarative subagent。
- `subagents` 三种形态：`SubAgent`（声明式字典）、`CompiledSubAgent`（预编译 Runnable）、`AsyncSubAgent`（远程/后台）。
- `skills` / `memory` 是**路径列表**（POSIX 风格，相对 backend root）。
- `checkpointer` / `store` / `cache` / `debug` / `name` / `context_schema` / `response_format` 全部**透传给 LangChain 的 `create_agent()`**，Deep Agents 自己不实现。

证据：[graph.py#L296-L320](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/graph.py#L296)、[customization.md 全签名折叠块](https://docs.langchain.com/oss/python/deepagents/customization)

### A4. 测试规模

- `libs/deepagents/tests/` 下 **90 个测试文件、约 2.86 MB** 测试代码，分布在 `unit_tests/`、`integration_tests/`、`benchmarks/`、`smoke_tests/`。
- 最大几支：`test_end_to_end.py` (246KB)、`test_middleware.py` (187KB)、`test_subagents.py` (161KB)、`test_graph.py` (157KB)、`test_async_subagents.py` (117KB)、`test_skills_middleware.py` (87KB)、`test_rubric_middleware.py` (86KB)、`test_summarization_middleware.py` (149KB)。
- 有 **snapshot 测试**（`smoke_tests/snapshots/*.json`）锁定 system prompt 与 tool schema 快照。
- 有 **benchmark 测试**（`tests/benchmarks/test_benchmark_create_deep_agent.py`、`test_benchmark_summarization_middleware.py`）。
- ⚠️ **未找到覆盖率配置**：`libs/deepagents/pyproject.toml` 里没有 coverage 门槛，仓库根有 `.github/workflows/_test.yml` 但未见覆盖率 gate。**结论：无法给出覆盖率数字，官方未公布。**

证据：[tests 目录](https://github.com/langchain-ai/deepagents/tree/main/libs/deepagents/tests)、[pyproject.toml](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/pyproject.toml)

---

## B. Middleware 体系（重点）

### B5. Deep Agents 自带的 middleware 全清单

**Deep Agents 包内自有（`deepagents/middleware/`）：**

| Middleware | 作用 | 关键源码位置 |
|---|---|---|
| `FilesystemMiddleware` | 虚拟文件系统工具（`ls`/`read_file`/`write_file`/`edit_file`/`delete`/`glob`/`grep`/`execute`）、权限执行、tool 输出 eviction/offload | `middleware/filesystem.py`（3,900+ 行） |
| `SubAgentMiddleware` | 生成 `task` 工具，委派同步 subagent | `middleware/subagents.py` |
| `AsyncSubAgentMiddleware` | 后台/远程 subagent 生命周期（start/check/update/cancel/list） | `middleware/async_subagents.py` |
| `SummarizationMiddleware`（实现类是私有的 `_DeepAgentsSummarizationMiddleware`，对外别名 `SummarizationMiddleware`） | 上下文摘要压缩 + 历史 offload 到 backend + `compact_conversation` 工具 | `middleware/summarization.py` |
| `SkillsMiddleware` | 技能渐进披露（metadata → 全文 → 资源文件），skill 工具披露 | `middleware/skills.py` |
| `MemoryMiddleware` | 启动时读 `AGENTS.md` 注入 system prompt | `middleware/memory.py` |
| `RubricMiddleware` | **评分器子 agent**，按 rubric 驱动自评迭代（`before_agent`/`after_agent`） | `middleware/rubric.py` |
| `PatchToolCallsMiddleware` | 修复中断恢复后的悬空 tool call / 畸形参数 | `middleware/patch_tool_calls.py` |
| `UnsupportedContentMiddleware` | 把模型不支持的多模态内容改写为文本占位 | `middleware/unsupported_content.py` |
| `_ToolExclusionMiddleware` | 按 profile 的 `excluded_tools` 过滤工具 | `middleware/_tool_exclusion.py` |
| `_LazyAnthropicPromptCachingMiddleware` | 懒加载 `langchain_anthropic` 的 prompt caching（非 Anthropic 模型 no-op） | `middleware/_prompt_caching.py` |
| `permissions.py` | **只是 `FilesystemPermission` 的向后兼容 re-export**，不是独立 middleware | `middleware/permissions.py`（仅 5 行） |

**从 LangChain 1.x 借用的（不是 Deep Agents 自研）：**
`HumanInTheLoopMiddleware`、`ModelRefusalMiddleware`（LangChain）、`BedrockPromptCachingMiddleware`、`FireworksPromptCachingMiddleware`、`TodoListMiddleware`。

> ⚠️ **重要更正**：`todo`/planning **不是** Deep Agents 自带 middleware。`TodoListMiddleware`（提供 `write_todos` 工具）来自 `langchain.agents.middleware.todo`，Deep Agents 只在 **OpenAI Codex harness profile** 里挂载它（`profiles/harness/_openai_codex.py:77`）。默认 `create_deep_agent()` **不含** todo 工具。README 里「The agent can plan」指的是 subagent 规划能力，不是 todo 工具。

证据：[middleware/__init__.py](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/middleware/__init__.py)、[_openai_codex.py#L72-L77](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/profiles/harness/_openai_codex.py#L72)

### B6. 组合 / 优先级机制（这是最有工程价值的设计）

**组装顺序（`create_deep_agent` 硬编码，"full stack"）：**

```
1  FilesystemMiddleware
2  SubAgentMiddleware              (仅有同步 subagent 时)
3  SummarizationMiddleware
4  PatchToolCallsMiddleware
5  AsyncSubAgentMiddleware         (仅有 async subagent 时)
   ──────── 用户 middleware= 插入点 ────────
6  <你的 middleware>
7  Harness profile extra_middleware
8  SkillsMiddleware                (传 skills 时)
9  Prompt caching (Anthropic / Bedrock / Fireworks)
10 MemoryMiddleware                (传 memory 时)
11 HumanInTheLoopMiddleware        (传 interrupt_on 时)
12 UnsupportedContentMiddleware
13 ModelRefusalMiddleware
14 _ToolExclusionMiddleware        (profile 有 excluded_tools 时)
```

**核心机制：按 `.name` 匹配「就地替换」，而非追加。**
- 传入的 middleware 实例若 `.name` 与栈内某条目匹配 → **原地替换该实例**（不是合并、不是追加）。
- 不匹配的 → 落到 `PatchToolCallsMiddleware` 之后、profile/prompt-caching/memory 之前。
- 替换是**全量替换**：`override` 不继承默认值。⚠️ 源码明确警告：若覆盖 `FilesystemMiddleware`，必须自己传 `backend` 和 `permissions`，否则不会继承 `create_deep_agent()` 的这两个参数。
- `subagents=` 里的 declarative subagent **不继承**主 agent 的 middleware 定制，需在 subagent 自己的 `middleware` 字段里单独传；general-purpose subagent 则继承主 agent 的 default middleware 覆盖。

**before/after model hooks：有，而且是 LangChain 1.x 的标准 8 钩子。**
Deep Agents 的 middleware **就是** `langchain.agents.middleware.AgentMiddleware` 的子类（`class AgentMiddleware(Generic[StateT, ContextT, ResponseT])`），钩子集完全一致：
`before_agent` / `abefore_agent` / `before_model` / `abefore_model` / `after_model` / `aafter_model` / `wrap_model_call` / `awrap_model_call` / `after_agent` / `aafter_agent` / `wrap_tool_call` / `awrap_tool_call`。

**结论：是的，同一套机制。** Deep Agents 没有自造 middleware 体系，它 100% 复用 LangChain 1.x 的 agent middleware。

**「extend, override, or replace any piece without forking」的实现载体 = 三层：**
1. `middleware=` 参数（按 name 覆盖）
2. `HarnessProfile`（`extra_middleware` / `excluded_middleware` / `excluded_tools` / `tool_description_overrides` / `base_system_prompt` / `system_prompt_suffix`）
3. `BackendProtocol`（换执行环境不改 agent 代码）

⚠️ **不可变性护栏**：`_excluded_middleware.py` 定义了「required scaffolding」集合 —— 试图移除 `FilesystemMiddleware` / `SubAgentMiddleware` 会**直接抛 `ValueError`**；排除项匹配不到任何条目也抛 `ValueError`。这是 harness 自我保护，不是租户策略。

**Tracing 策略**：内置 Deep Agents middleware 全部设 `trace_policy = TracePolicy(process_inputs=omit_payload)` —— LangSmith 里 lifecycle hook span 的 **input 记为空**，避免把完整 agent state 写进 trace。

证据：[customization.md#full-stack](https://docs.langchain.com/oss/python/deepagents/customization#full-stack)、[langchain middleware types.py](https://github.com/langchain-ai/langchain/blob/main/libs/langchain/langchain/agents/middleware/types.py)、[_excluded_middleware.py](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/_excluded_middleware.py)、[middleware/__init__.py 文档串](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/middleware/__init__.py)

### B7. 上下文管理（Context Management）

**是 middleware 机制**，三层叠加：

**① Offload（工具输出落盘）— `FilesystemMiddleware` + `_blob_offload.py` + `_message_eviction.py`**
- 阈值：**20,000 token**（工具调用入参或结果超出即触发）。
- 入参超限 → 完整文件内容 offload 到 backend，tool call 里只留截断版。
- 结果超限 → 结果写入 backend，对话里替换为**文件路径引用 + 前 10 行预览**，agent 后续用 `read_file`/`grep` 回来取。
- 大二进制走 blob store（按 digest 命名），历史消息里存占位引用，需要时 hydrate。
- `_message_eviction.py` 做内容预览裁剪（head 5 行 + tail 5 行）。

**② Summarization（历史压缩）— `SummarizationMiddleware`**
- 触发：**模型 profile 的 `max_input_tokens` 的 85%**（`("fraction", 0.85)` 语义）；profile 缺失时回退到 **170,000 token 触发 / 保留 6 条消息**。
- `keep` 默认保留 **10% token** 的近期上下文（另有一说默认保留最近 20 条消息 —— `_DEFAULT_MESSAGES_TO_KEEP`，取决于触发类型）。
- `trim_tokens_to_summarize` 默认 **4000** token —— 超出部分不送模型摘要，直接丢弃。
- 摘要模型可用 `summarizer=` 换成更便宜的模型或自定义 callable（`deepagents>=0.7.26`）。
- 摘要 prompt：`DEEPAGENTS_DEFAULT_SUMMARY_PROMPT`（在 LangChain `DEFAULT_SUMMARY_PROMPT` 基础上追加 offload 语境说明）。
- 还提供 `compact_conversation` 工具，让 agent 主动在任务间隙压缩（`create_summarization_tool_middleware`，需 `deepagents>=0.7.26`）。

**③ Prompt caching**
- Anthropic / Bedrock / Fireworks 三家 caching middleware **无条件注册**，非对应模型自动 no-op。位置刻意排在用户 middleware 之后、MemoryMiddleware 之前，以最大化缓存前缀命中。

**④ 工具选择面收敛 — `_tool_disclosure.py` / `_tool_exclusion.py`**
- 未使用的内置工具 schema 仍会每轮发送；用 `excluded_tools` 从源头砍掉，能显著降低基线 prompt 体积。

证据：[context-engineering.md#context-compression](https://docs.langchain.com/oss/python/deepagents/context-engineering#context-compression)、[summarization.py#L645-L700](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/middleware/summarization.py#L645)、[_blob_offload.py](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/middleware/_blob_offload.py)

---

## C. Backend 体系

### C8. Backend 清单与接口抽象

**核心协议（`backends/protocol.py`，37KB）：**

```python
class BackendProtocol(abc.ABC):
    def ls(path) -> LsResult
    def read(path, offset=, limit=, ...) -> ReadResult
    def grep(pattern, path=, ..., max_count=) -> GrepResult
    def glob(pattern, path=) -> GlobResult
    def write(path, content) -> WriteResult
    def edit(path, old, new, replace_all=) -> EditResult
    def delete(file_path) -> DeleteResult
    def upload_files(files: list[tuple[str, bytes]]) -> list[FileUploadResponse]
    def download_files(paths: list[str]) -> list[FileDownloadResponse]
    # + async 双胞胎 (als/a ls/agrep/...)

class SandboxBackendProtocol(BackendProtocol):     # 扩展：加 shell
    @property
    def id(self) -> str
    def execute(command, *, timeout=None) -> ExecuteResponse
    async def aexecute(command, *, timeout=None) -> ExecuteResponse

class BackendConsumer(Protocol):                   # 中间件可反向拿 backend
    def bind_backend(self, backend: BackendProtocol) -> None
```

> 设计要点：`grep`/`glob`/`ls` 放在**基础协议**而非沙箱协议上 —— StateBackend/StoreBackend 没有 shell，用纯 Python 实现字面量（非正则）匹配并返回结构化 `GrepResult`/`GlobResult`，支持 `max_count` 截断。官方明确说明：这些工具**不是** `execute` + shell `grep` 的糖衣，也不应假设 shell 一定存在。
> 沙箱后端由框架**自动检测**（`isinstance`/`SandboxBackendProtocol`），检测到就给 agent 加 `execute` 工具。

**内置后端：**

| Backend | 存储位置 | 是否支持 `execute` | 特点 |
|---|---|---|---|
| `StateBackend` | LangGraph agent state（默认） | ❌ | 线程级；跨轮靠 checkpointer，跨线程不共享 |
| `FilesystemBackend` | 本地磁盘 `root_dir` | ❌ | `virtual_mode=True` 可做路径沙箱（拦 `..`/`~`/越界绝对路径）；⚠️ **默认 `virtual_mode=None`→False 不做任何路径限制**（已弃用，计划 0.5.0 翻转） |
| `StoreBackend` | LangGraph Store（`BaseStore`） | ❌ | 跨线程持久；`namespace` 是 callable，可按 `rt.server_info.user.identity` 之类**动态分租户** |
| `CompositeBackend` | 按路径前缀路由到多个 backend | 取决于 default | **最长前缀优先**匹配；支持 `artifacts_root` 隔离中间件 offload 产物；grep 结果跨路由合并并回填前缀 |
| `LocalShellBackend` | 本地磁盘 + 本机 shell | ✅ | `subprocess.run(shell=True)`，**零隔离**，继承 `inherit_env=True` 时把全部环境变量（含 API key）暴露给命令 |
| `LangSmithSandbox` | LangSmith 托管沙箱 | ✅ | 实现 `BaseSandbox`；默认 timeout 30 分钟；开启 `enable_capture_offload`（在沙箱内截断大输出，避免回传） |
| `ContextHubBackend` | LangSmith Hub agent repo（`owner/name`） | ❌ | Git 仓库语义持久化，后台线程增量提交 |

**外部沙箱适配（`libs/partners/`，独立 pip 包，非 deepagents 依赖）：**
`langchain-daytona`、`langchain-modal`、`langchain-runloop`、`langchain-vercel-sandbox`、`langchain-e2b`（Deno 在 TS 侧：`@langchain/deepagents` 的 `libs/providers/deno`）。
⚠️ **Deno 只在 TypeScript 侧**；Python 侧无 Deno provider。

证据：[protocol.py#L404-L960](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/backends/protocol.py)、[backends/__init__.py](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/backends/__init__.py)、[backends.md](https://docs.langchain.com/oss/python/deepagents/backends)

### C9. 沙箱执行怎么做的

**Python SDK 本身不提供 Docker 隔离。** 隔离边界由**后端供应商**提供：

- `BaseSandbox`（`backends/sandbox.py`，95KB）是抽象基类：`execute()` 是唯一抽象原语，**所有**文件操作都通过 shell 命令派生（ls/grep/glob 用 shell，read 用服务端 Python 脚本，write 走 `upload_files`，edit 用服务端脚本或临时文件替换）。
- 官方注释直白承认：`BaseSandbox` **不缩小也不分割 `execute()` 的信任边界**。
- 供应链安全：路径参数用 **base64 编码**后嵌进 shell 模板，避免 shell 元字符注入（威胁模型 D3 已验证 dismiss）。
- `LocalShellBackend` 是**唯一默认存在的本地 shell**，且**默认不是默认后端** —— 必须用户显式指定。`FilesystemBackend` 不实现 `SandboxBackendProtocol`，所以 `execute` 工具会被 `FilesystemMiddleware` 自动过滤掉。
- **Docker 沙箱不在 Python SDK 里**，在 `libs/code`（Deep Agents Code CLI）的 `sandbox_factory.py`（62KB）里 —— CLI 支持 `SANDBOX_TYPE=docker`。对应 open issue #5428「Add `SANDBOX_TYPE=docker` for local containerized development/testing」。
- 官方文档明确警告 `LocalShellBackend`：**不适用于 Web 服务 / HTTP API**，无隔离，只能在受控开发环境用。

**判定**：Deep Agents 提供的是**执行器抽象（protocol）**，不是**隔离实现**。真正生产级隔离需要你买 LangSmith Sandbox / Daytona / Modal / E2B / Vercel Sandbox 之一，或自己实现 `BaseSandbox` 子类接 Docker/容器。

证据：[sandbox.py BaseSandbox](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/backends/sandbox.py)、[local_shell.py 文件头](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/backends/local_shell.py)、[sandboxes.md](https://docs.langchain.com/oss/python/deepagents/sandboxes)、[issue #5428](https://github.com/langchain-ai/deepagents/issues/5428)

### C10. 切换 backend 要不要改 agent 代码？

**不用。** `backend=` 是 `create_deep_agent()` 的一个参数，`BackendProtocol` 就是完整的抽象边界。agent 代码、system prompt、middleware 栈都不动。

两个前提条件：
1. **文件系统工具面会变**：`execute` / `delete` 在后端不支持时**自动从模型可见工具列表中隐藏**（`FilesystemMiddleware` 在 `wrap_model_call` 里动态过滤）。
2. **权限只在 tool 层生效，不在 backend 层**：`permissions` 由 `FilesystemMiddleware` 执行；**直接调 backend API 完全绕过权限**。⚠️ 源码 docstring 原文："Direct backend usage does not currently incorporate `permissions`."

证据：[graph.py#backend](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/graph.py)、[customization.md#permissions](https://docs.langchain.com/oss/python/deepagents/customization)

---

## D. Sub-agents 与 Skills

### D11. Subagent 机制

**委派方式**：`SubAgentMiddleware` 生成一个名为 **`task`** 的工具（`StructuredTool.from_function(name="task", ...)`，schema = `TaskToolSchema`，字段 `description` + `subagent_type`，`infer_schema=False`，未知 key 直接 reject）。

**上下文隔离**（两种模式，`mode` 字段）：
- **`mode="isolated"`（默认）**：subagent **只看到 task description**，不继承父对话历史、不继承父 system_prompt、不继承父的 skills/middleware。父 agent 只拿回**最终结果**，中间的几十次 tool call 不回灌父上下文（这是 subagent 的核心价值：解 context bloat）。
- **`mode="fork"`（实验性）**：继承父对话历史 + system_prompt，task description 作为 HumanMessage 追加在继承对话之后；**禁止定义 `skills`**；不继承父的 `response_format`。目的：保住 prompt cache 前缀。

**嵌套**：
- ⚠️ **子图内不含 `SubAgentMiddleware`** —— 「只有父 agent 暴露 `task` 工具」。**同步 subagent 不能嵌套 subagent**。
- `mode="fork"` 有 `_FORK_RECURSION_REFUSAL` 保护，防止 fork 递归。
- 异步 subagent 可以（因为它们跑在远端 Agent Server 上）。

**并发**：
- 同步 subagent：**并行但阻塞**（父 agent 一轮内可发多个 `task` call 并行执行，但父要等它们全完成）。
- 异步 subagent（`AsyncSubAgent`，需 `graph_id` + 可选 `url`/`headers`）：**并行且不阻塞**。工具集：`start_async_task` / `check_async_task` / `update_async_task` / `cancel_async_task` / `list_async_tasks`。任务状态机：`pending → running → success|error|timeout|cancelled|interrupted|waiting`。可 `update_strategy="enqueue"` 排队更新。
- 异步 subagent 跑在**实现了 Agent Protocol 的服务器**上（LangSmith Agent Server 或自建）。**依赖 Agent Server 才能收到完成通知/webhook**。
- ⚠️ **并发上限由 worker pool 决定，不是框架管**：`langgraph dev` 下 supervisor + N 个并发 subagent 需要 N+1 个 worker slot，配不足就排队。

**状态回传**：subagent 可通过 `Command` 回写父 state（`_return_command_with_state_update`）；父 state 的 `todos` / `structured_response` 等 key 被 `_EXCLUDED_STATE_KEYS` 过滤掉，不回灌。若多个并行 `task` 改同一自定义字段，**必须给该字段配 reducer**，否则 `InvalidUpdateError`。

**LangSmith 追踪**：每个 subagent 的 run 会带 `lc_agent_name` = subagent 名；`ls_agent_type` = `"subagent"`；`lc_subagent_tool_call_id` 关联父的 tool call。可在 LangSmith UI 按 subagent 过滤。

**Skills 状态完全隔离**：subagent 的已加载 skill 对父不可见，反之亦然。

证据：[subagents.py#L938-L1035](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/middleware/subagents.py#L938)、[subagents.md#forked-subagents](https://docs.langchain.com/oss/python/deepagents/subagents#forked-subagents)、[async-subagents.md](https://docs.langchain.com/oss/python/deepagents/async-subagents)

### D12. Skills 机制

**格式**：**是的，就是 `SKILL.md`** —— 一个目录里放 `SKILL.md`：YAML frontmatter（必需 `name` + `description`）+ markdown 指令正文。可选 `scripts/`、`references/`、`assets/` 三个子目录。遵循 **Agent Skills 规范**（`agentskills.io/specification`），官方推荐用 `skills-ref` 校验工具。

**存在哪**：**不在固定位置**。`skills=["/skills/user/", "/skills/project/"]` 指定**源目录**（POSIX 风格，相对 backend root），由 `SkillsMiddleware` 在运行时从 backend 读取：
- `StateBackend`（默认）→ 通过 `invoke(files={...})` 灌进 state
- `FilesystemBackend` → 从 `root_dir` 下相对路径读磁盘
- 多个源可路由到不同 backend（用 `CompositeBackend`）

**按需加载（渐进披露，3 层）：**
| 层 | 加载什么 | 何时 |
|---|---|---|
| 1 Metadata | frontmatter 的 `name` + `description` | **启动时全部注入 system prompt** |
| 2 Instructions | `SKILL.md` 正文 | agent 判断相关后用 `read_file` 读 |
| 3 Resources | `scripts/`、`references/`、`assets/` | 指令要求时才读 |

**机制细节：**
- Skills 加载后缓存在 state 里，**每线程只加载一次**。要感知新增/修改/删除，需把 `skills_metadata` 设为 `None`（`agent.invoke(..., {"skills_metadata": None})` 或 `agent.update_state`）。⚠️ **对应未修的 issue #5416**（SkillsMiddleware 在 checkpointed thread 上不再 re-scan）。
- **`pinned_skills`**：强制把指定 skill 的 `SKILL.md` 作为独立 `HumanMessage` 追加进对话（`additional_kwargs["lc_source"] == "pinned_skill"`），保证模型一定看到，不依赖它自己判断要不要读。
- **Skill 可声明工具**：`SKILL.md` frontmatter 的 `metadata.include_tools`（空格分隔）声明该 skill 用到的工具，`_skill_tools.py` + `SkillToolResolver` 负责**按 skill 动态暴露/隐藏工具**（可解 MCP 工具的懒加载，issue #616）。
- **Skill 权限**：读/写/审批三档控制。读只读 skill → 用 `permissions` 规则把 skill 路径的 `write` 设为 `deny`；需要审批 → `mode="interrupt"` 或 `interrupt_on`。
- 硬限制：`MAX_SKILL_FILE_SIZE` = **10MB**，超限的 SKILL.md 直接跳过（不报错）。
- ⚠️ **`AGENTS.md`（memory）没有大小上限** —— 威胁模型明确标注了这个不对称。

证据：[skills.md#how-skills-work](https://docs.langchain.com/oss/python/deepagents/skills#how-skills-work)、[skills.py](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/deepagents/middleware/skills.py)、[THREAT_MODEL.md T5](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/THREAT_MODEL.md)

---

## E. 治理与可观测 —— **逐条判定**

### E13. 治理能力清单

| 能力 | 判定 | 实现位置 / 说明 |
|---|---|---|
| **多租户隔离** | **部分（且不在 SDK 内）** | SDK 侧只有「机制」没有「产品」：① `StoreBackend(namespace=lambda rt: (rt.server_info.user.identity,))` —— namespace 可按 `server_info` 动态派生，这是唯一的多租户原语；② `CompositeBackend` 按路径前缀路由；③ `StateBackend` 天然线程级。**真正的多租户（auth handler / 资源归属标记 / 过滤 / 403）属于 LangSmith Agent Server**，SDK 库本身不跑服务器（威胁模型 Out-of-Scope 明确写：「Deployment infrastructure — user/deployer-controlled」） |
| **策略/授权不可变** | **无** | 权限规则是**声明式 but 可变**：`FilesystemPermission` 列表由调用方传入，首匹配胜出，**运行时不可被模型改**但**可被应用代码随时改**。`HarnessProfile` 的 `excluded_middleware` 有一层「required scaffolding」护栏（移除 `FilesystemMiddleware`/`SubAgentMiddleware` 抛 `ValueError`），但这是**防 harness 自残**，不是策略不可变性。没有策略对象、没有策略版本、没有策略签名/证明 |
| **审计事件账本 / event sourcing** | **无** | 全仓 grep `audit|event_sourc|ledger|event_log` 只命中代码注释和 `_excluded_middleware.py` 的 "audit exclusions"（指「审计排除项」不是「审计账本」）。`RubricMiddleware` 有一句 "decomposition a run was graded against is auditable"，但那是 rubric 分解可复核，不是事件账本。**没有 append-only 事件流、没有不可变日志、没有重放语义** |
| **确定性规则路由** | **无（SDK 内）** | `task` 工具是 **LLM 自主选择** `subagent_type`（有白名单校验，但选哪个由模型决定）。官方文档把「确定性路由」明确划归 LangGraph 层：「classifying input before routing to one of several agents... **stitching agent calls together with deterministic steps**」→ 用 `StateGraph` + `add_conditional_edges` 自己搭。LangChain 侧有 `ModelRouterMiddleware` 可选，但 Deep Agents **不默认装配**，且它仍是模型驱动 |
| **审批门禁 (human gate)** | **✅ 有（成熟）** | 三条路径：① `interrupt_on={tool: bool\|InterruptOnConfig}` → 自动装 `HumanInTheLoopMiddleware`（LangChain 提供）。决策类型：**approve / edit / reject / respond**（可按工具裁剪）；支持条件中断（`when` predicate）、多个 tool call、拒绝消息、工具参数编辑、subagent 内部中断。② `FilesystemPermission(mode="interrupt")` → `_fs_interrupt.py` 把权限规则编译成 `interrupt_on` 映射，`_build_interrupt_on_from_permissions` 用 `when` 谓词判定每次调用路径是否命中 interrupt 规则。③ 异步 subagent 可停在 `waiting` 状态请求输入（`deepagents>=0.7.26`，beta）。**前提：必须配 checkpointer**（否则无法恢复） |
| **灰度 / observe 模式（shadow / dry-run）** | **无** | 未找到 shadow mode、dry-run、traffic splitting、feature flag for agent routing、canary 相关的任何实现或文档。`HarnessProfile` 可按模型注册不同 profile（近似「按模型分流」），但这是配置分发不是运行时灰度 |
| **成本记账** | **无（SDK 内）** | SDK 侧只有 token **计数**（`count_tokens_approximately`，用于摘要触发判断）。**没有成本计算、没有预算上限、没有 spend cap、没有 usage 归集**。⚠️ 注意：**CLI 产品 `deepagents-code` 有**（`libs/code/deepagents_code/_js_cost.py`、`bundled_prices.json`、`/cost` 命令，费率来自 `genai-prices`）—— 但 `libs/code/PRICING.md` 明说「Estimates are display-only. **Nothing in dcode caps spend or gates execution on them**」。且 `libs/code` 属于 CLI，不属于 harness SDK |
| **速率限制 / 重试 / 降级** | **部分（靠 LangChain 预置）** | 不在 Deep Agents 包内，需用户从 LangChain 预置里显式传入：`ModelRetryMiddleware`、`ToolRetryMiddleware`、`ModelFallbackMiddleware`、`ModelCallLimitMiddleware`、`ToolCallLimitMiddleware`、`ModelRouterMiddleware`、`PIIMiddleware`（redact/mask/hash/block 四策略）、`ToolErrorMiddleware`。官方文档给了 PII 的完整示例。⚠️ **默认栈里一个都没有** |
| **输入净化 / prompt injection 防御** | **弱** | 威胁模型自陈 T1（High, Verified）：memory/skill 内容**零净化**注入 system prompt，用 `str.format()` 直接插值。T2：subagent `description` 不净化。T8：远程 async subagent 输出**原样**注入主上下文。官方 README 明确写：「Deep Agents follows a **"trust the LLM"** model. The agent can do anything its tools allow. Enforce boundaries at the tool/sandbox level, not by expecting the model to self-police.」 |
| **租户级隔离的执行器** | **部分** | `CompositeBackend` + `StoreBackend(namespace=...)` 可做路径级/namespace 级隔离。⚠️ 但 **`execute` 工具不受 `permissions` 约束**（官方明确：permissions 对 sandbox backend 不适用，因为沙箱支持任意命令执行） |

### E14. 可观测性

| 项 | 判定 |
|---|---|
| **LangSmith 集成深度** | **深**。`langsmith>=0.16.2` 是硬依赖。① 全部 middleware 走 LangChain/LangGraph tracing，middleware hook span 显式设 `TracePolicy(process_inputs=omit_payload)`（避免 state 泄漏进 trace）；② subagent run 带 `lc_agent_name` / `ls_agent_type="subagent"` / `lc_subagent_tool_call_id` metadata，可按 subagent 过滤；③ 异步 subagent 跨进程传播 trace header（`langsmith-trace` + `baggage` 含 `langsmith-metadata` + `langsmith-project`，`_NEST_UNDER_PARENT` 嵌套标记），保证远程 run 挂在父 trace 下；④ `AsyncSubAgent`（LangGraph Deployment）默认继承父 trace header |
| **独立的 tracing 存储** | **❌ 无**。没有自带 trace 持久化层/trace DB/审计存储。所有可观测性数据落在 LangSmith（商业 SaaS）或 LangGraph 自托管 data-plane。**SDK 不产出任何可导出的结构化审计流** |
| **Eval / 打分** | **有，但不在 SDK 内**。`RubricMiddleware` 是 SDK 内的 grader 子 agent（`before_agent`/`after_agent` 驱动自评迭代，`GRADER_SYSTEM_PROMPT`，可配 `max_iterations`、grader tools、grader middleware）。**官方 scorecard 在 `libs/evals/`**（独立包，非 `deepagents` 依赖） |
| **自建 observability hook** | **✅ 可行**。middleware 的 8 个钩子（`before_model`/`wrap_model_call`/`wrap_tool_call`/`after_model`…）+ `AgentMiddleware` 自定义，是插入审计/成本/策略检查点的标准位置 |

### E15. Checkpointing / 持久化 / HITL 中断恢复

- **checkpointing**：**完全委托 LangGraph**。`checkpointer` / `store` 是 `create_deep_agent()` 的透传参数，直接交给 LangChain 的 `create_agent()`。Deep Agents 不实现持久化。
- **中断恢复**：LangGraph `interrupt()` 机制。SDK 层只做三件事：① `interrupt_on` → 自动装 `HumanInTheLoopMiddleware`；② `PatchToolCallsMiddleware` **修复中断恢复后残留的悬空 tool call**（run 在 interrupt 期间被取消、或 tool call 参数畸形时）；③ `_fs_interrupt.py` 把权限规则编译成带 `when` 谓词的 `InterruptOnConfig`。
- **恢复前提**：`checkpointer` **必需**（官方文档每个 HITL 示例都标 `# Checkpointer is REQUIRED`）。**恢复必须用同一个 `thread_id`**。
- **时间旅行 / rewind**：LangGraph 提供（每个 checkpoint 都是快照，可回退重放），但官方在 Deep Agents 侧标注为 **LangGraph 功能**，不是 Deep Agents 能力。⚠️ issue #1359「Fork session / rewind command」仍未实现（那是 CLI 层）。
- **断点续跑保障**：`AsyncSubAgentMiddleware` 的中断恢复**不精确** —— issue #3008「precise resume support for interrupted tasks」仍未关闭。

### E16. 官方威胁模型（重要参考物）

`libs/deepagents/THREAT_MODEL.md`（39KB，自动生成，2026-03-28，commit `e859077f`）—— **对德勤架构选型极有价值**，明确列出 9 条威胁（T1–T9）及 7 条数据分类（DC1–DC7）、12+ 信任边界。

| ID | 威胁 | 严重度 | 状态 |
|---|---|---|---|
| T1 | memory/skill 文件内容注入 system prompt，**零净化** | **High** | Verified |
| T2 | subagent `description` 传播 prompt injection | Medium | Likely |
| T3 | `LocalShellBackend` 任意命令执行（`shell=True`，无过滤） | **High** | Verified |
| T5 | 超大 skill 文件 DoS（10MB 上限，**memory 无上限**） | Low | Verified |
| T6 | `virtual_mode=True` 被 shell 绕过路径限制 | Medium | Verified |
| T7 | OpenAI Responses API 默认保留对话数据 | Medium | Verified |
| T8 | 远程 async subagent 输出原样注入主上下文 | Medium | Likely |
| T9 | `FilesystemBackend` 默认不限制路径 | Info | Verified |

**Out-of-Scope 明确列出（= 官方承认「不归我管」）：** 部署安全（HTTPS/auth/网络 ACL）、用户工具的 prompt injection 危害、模型自身行为、checkpointer/store 后端安全、供应链攻击、AGENTS.md 里的凭据泄漏、远程 LangGraph server 被攻破。

证据：[THREAT_MODEL.md](https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/THREAT_MODEL.md)、[going-to-production.md](https://docs.langchain.com/oss/python/deepagents/going-to-production)、[human-in-the-loop.md](https://docs.langchain.com/oss/python/deepagents/human-in-the-loop)

---

## F. 定位与对比

### F16. 官方对自身定位的说明

**三层栈（官方 FAQ + README 原文）：**
> "LangGraph is the graph runtime. LangChain's `create_agent` is a minimal agent harness on top of it. **Deep Agents is a more opinionated harness on top of `create_agent`** — same building blocks, but with filesystem, sub-agents, context management, and skills bundled in."

| 层 | 职责 | 何时用 |
|---|---|---|
| **LangGraph** | 图运行时（durable execution / streaming / checkpoint / HITL） | agent loop 形状不对、需要自定义图时 |
| **LangChain `create_agent`** | 极简 harness（工具循环 + middleware） | 要轻量、不要捆绑能力时 |
| **Deep Agents** | 强观点 harness（+ filesystem / subagents / context mgmt / skills） | 想要「开箱即用的长时程多步 agent」时 |

**层可组合**：任何 LangGraph `CompiledStateGraph` 都能作为 subagent 塞进 Deep Agent —— 自定义编排与 harness 默认值共存。

**与 Claude Agent SDK 的对比（官方 `comparison.md`，2026-04-16 起草）：**

| | **Deep Agents** | **Claude Agent SDK** |
|---|---|---|
| 执行位置 | 沙箱内，或沙箱外远程执行 | 仅沙箱内 |
| 执行后端 | **可插拔**：本地 / 虚拟 FS / 远程沙箱 / 自定义 | 仅沙箱本地 FS |
| 模型供应商 | **任意**（Anthropic/OpenAI/Google + 100+） | 仅 Claude 系 |
| 按模型调优 | Harness Profiles（声明式 bundle，beta） | 每次调用点手写配置 |
| 部署 | Managed Deep Agents 或自托管 `langgraph build` | 全自建 |
| **多租户** | **「Built-in」：scoped threads、per-user sandbox、RBAC** | **「Build it yourself」** |
| License | MIT | MIT（Claude Code 本体闭源） |

> ⚠️ **关键 caveat**：comparison.md 里那句「Multi-tenancy: Built-in」指的是 **Managed Deep Agents / LangSmith Agent Server**，**不是 OSS SDK**。SDK 侧的 `going-to-production.md` 写的是「Authentication and authorization comes from your **auth layer**」——即用户自己在 Agent Server 里写 auth handler。

**关于 Manus / OpenAI Deep Research：**
- ⚠️ **未找到** Deep Agents 官方文档中把自身与 **OpenAI Deep Research** 或 **Manus** 做对比的页面。`comparison.md` 只对比 Claude Agent SDK。
- 官方只在 README 承认：「this project was **primarily inspired by Claude Code**」；并注明 Deep Agents 已用于生产：[OpenSWE](https://github.com/langchain-ai/open-swe) 和 **LangSmith Fleet**。
- LangSmith Fleet 被定位为「no-code managed agent platform that works across any model provider」，与 Manus 类产品直接竞争。
- 另提 [OpenWiki](https://docs.langchain.com/oss/openwiki/overview) 作为配套（把 repo 变成 agent 可读的持久 wiki）。

### F17. 官方 benchmark / 量化论证

**有，但结构特殊**：不是「Deep Agents vs 竞品」的对比 benchmark，而是**模型 × harness 配置的记分卡**（`libs/evals/UNIFIED_SCORECARD.md`，由 `.github/workflows/unified_evals.yml` 自动产出）。

**评测体系**（`libs/evals/`，343 文件）：
| 类别 | 数据集 | 任务数 |
|---|---|---|
| autonomous | `harbor-index` | 82 |
| conversation | `tau3-subset` | 30 |
| context | `context-retrieval` | 30 |
| **lite 冻结子集** | 同上 | 15 / 11 / 10 |

**Lite 档按 micro avg@k 排序（3 rollouts/task，二元 reward）：**
```
GPT-5.6 sol 0.528 > Claude Opus 4.8 0.407 > GPT-5.6 terra 0.398
  > GPT-5.6 luna 0.370 > Claude Sonnet 5 0.278 > GLM-5.2 0.241
```

**Full 档示例（GPT-5.6 terra）：** macro pass@k 0.567 / avg@k 0.461；micro 0.458 / 0.359。配置：`agent_impl=bare`、`profile=full`、`rollouts=3`、`sandbox=docker`、`judge=gpt-5.6-luna`、wall ~4h。

**⚠️ 判读要点（对德勤选型很重要）：**
1. 这些数字衡量的是**「模型在 Deep Agents harness 上的表现」**，**不是「Deep Agents 比别家好」**。没有 baseline 对照（无「同等 harness 换成 X」的消融）。
2. **自主类任务 pass@k 只有 0.268（terra）** —— 长程自主完成率不足 30%，这是选型时必须知道的基线。
3. 评分是**二元 reward**（0/1），粒度粗。
4. 有 14/246 trial 因 agent/verifier 超时 + 1 次 OOM 被算作失败。
5. **无 Claude Code / Manus / OpenAI Deep Research 的同口径对比**。

证据：[UNIFIED_SCORECARD.md](https://github.com/langchain-ai/deepagents/blob/main/libs/evals/UNIFIED_SCORECARD.md)、[libs/evals/](https://github.com/langchain-ai/deepagents/tree/main/libs/evals)

### F18. 已知限制 / 关键未决 issue

**官方自陈的限制：**
- `model=None` 默认模型已弃用，1.0.0 移除。
- `FilesystemBackend` 的 `virtual_mode` 默认 False（不设防），计划 0.5.0 翻转为 True。
- `mode="fork"` subagent 标注**实验性**。
- `HarnessProfile` / `GeneralPurposeSubagentProfile` 标注 **beta**。
- 异步 subagent 的 `waiting` 状态标注 **beta**。
- `summarizer=` 参数需 `deepagents>=0.7.26`。
- `delete` 工具需 `deepagents>=0.7`。
- `FilesystemMiddleware(tools=...)` allowlist 需 `deepagents>=0.7`。
- **agent 源码 `create_deep_agent` 带 `# noqa: C901, PLR0912, PLR0915`（复杂度豁免）** —— 官方自己承认组装逻辑复杂。

**关键 open issues（按 reactions 排序，179 条 open）：**

| # | 标题 | 反应 | 备注 |
|---|---|---|---|
| **2882** | **Native local sandbox backend (Linux, 无云依赖)** | 12 | ⚠️ **说明 SDK 没有本地沙箱** |
| 2630 | Provider-native file uploads（`FilesystemMiddleware`/`read_file`） | 8 | |
| 5428 | `SANDBOX_TYPE=docker` 本地容器化开发 | 5 | Docker 支持在 CLI 侧 |
| 3796 | Landlock-confined shell backend | 2 | 沙箱加固方向 |
| 6398 | 把 Auto mode approval middleware 抽出来给 dcode 之外用 | 2 | ⚠️ 审批逻辑在 CLI 内，非 SDK |
| 616 | 基于 Skill 懒加载 MCP 工具 | 1 | |
| **5416** | **`SkillsMiddleware` 在 checkpointed thread 上永不 re-scan skill 源** | 1 | ⚠️ **生产 bug**：新增 skill 不可见 |
| 5469 | `LocalShellBackend(virtual_mode=True)` 的 `execute` 返回 host 路径被错误嵌套 | 1 | |
| 5532 | A2A client / 远程 subagent 委派 | 1 | |
| 5781 | `PatchToolCallsMiddleware` 漏掉孤立的 Responses `function_call` block | 0 | |
| **6120** | **`StoreBackend` 在 async store 上挂死**（缺 async ls/glob/grep/download） | 0 | ⚠️ 异步场景风险 |
| 6503 | `compact_conversation` 跳过 `_offload_inline_media`，内联图片丢失 | 0 | |
| 4408 | sandbox `read()` 的 OOM 漏洞，绕过 `MAX_BINARY_BYTES` | 0 | ⚠️ 安全 |
| 6329 | 虚拟路径解析错误逃出 filesystem tool 边界，无用户可见反馈 | 0 | |
| 3008 | `AsyncSubAgentMiddleware` 中断任务精确恢复 | 0 | |
| 5448 | `HumanInTheLoopMiddleware` 加 LLM 安全分类器（Auto Tool Execution） | 0 | ⚠️ 官方认可当前 HITL 缺智能审核 |
| 5448 关联 | **Auto mode approval middleware 只在 dcode CLI 内** | | ⚠️ 见 #6398 |

证据：[open issues](https://github.com/langchain-ai/deepagents/issues)、[search API](https://api.github.com/search/issues?q=repo:langchain-ai/deepagents+is:issue+is:open)

---

# 🎯 对德勤架构的可用性判断

## ✅ 可直接借鉴

| 能力 | 借鉴点 | 具体落点 |
|---|---|---|
| **Middleware 组装与覆盖协议** | 「按 `.name` 就地替换、否则追加」的模型极简且可预测，值得直接抄进我们的调度内核 | `graph.py` full stack + `_excluded_middleware.py` |
| **Backend protocol 抽象** | `BackendProtocol`（8 个文件操作）+ `SandboxBackendProtocol`（加 `execute`）的**两级协议分层**设计干净，是「厂商中立执行器抽象」的现成参考 | `backends/protocol.py` |
| **Composite 路由** | 最长前缀优先 + `artifacts_root` 把「中间件产物」与「业务文件」分离 —— 这个细节很多平台会漏 | `backends/composite.py` |
| **Tool surface 动态收敛** | 后端不支持 `execute`/`delete` 时自动从模型可见工具里摘除；`excluded_tools` 砍基线 prompt | `FilesystemMiddleware.wrap_model_call` |
| **上下文分层策略** | offload(20k token) → summarize(85% of max_input_tokens, keep 10%) → prompt cache 的三级漏斗，阈值与降级路径清晰 | `summarization.py` + `_blob_offload.py` |
| **Skills 渐进披露** | 三层（metadata → 全文 → 资源）+ `pinned_skills` 强制注入 + skill 声明式工具暴露，是「领域知识按需加载」的成熟范式 | `skills.py` |
| **Subagent 上下文隔离** | isolated/fork 双模 + 父只收回最终结果 —— 解 context bloat 的标准解 | `subagents.py` |
| **权限规则模型** | 首匹配胜出 + `allow/deny/interrupt` 三态 + 按操作(读/写)区分，简单够用 | `FilesystemPermission` |
| **Harness Profile 机制** | 按模型/厂商声明式打补丁（system prompt / 工具集 / middleware / 排除项），支持第三方插件（entry point）—— 比 if-else 分支干净得多 | `profiles/` |
| **Rubric 自评 middleware** | grader 子 agent + 可配迭代上限，作为「输出质量门」的轻量实现 | `rubric.py` |
| **Trace 脱敏默认策略** | lifecycle hook span 的 input 默认记空，从源头避免完整 state 落进 tracing | `TracePolicy(process_inputs=omit_payload)` |

## ⚠️ 需改造后借鉴

| 能力 | 为什么不能直接用 | 改造方向 |
|---|---|---|
| **HITL 审批** | 决策语义够用（approve/edit/reject/respond）+ 条件中断 + 权限规则转 interrupt，但：① 强依赖 checkpointer；② 无「审批策略按租户/角色差异化」；③ 官方自己开 issue #5448 要补 LLM 安全分类器；④ Auto-mode 审批逻辑在 CLI 内未抽离（#6398） | 保留 LangGraph interrupt 机制，**审批策略、角色矩阵、审批人路由全部由我们自己的治理层注入**，不要用 SDK 的 `interrupt_on` 作为唯一门禁 |
| **Sandbox 后端体系** | `BaseSandbox` 抽象可用，但**隔离实现全靠外部供应商**（LangSmith/Daytona/Modal/E2B/Vercel），Python SDK 无本地 Docker（#5428）。`LocalShellBackend` 明确「无隔离」。#2882（本地沙箱，12 reactions）说明这是社区最大痛点 | 抄 `SandboxBackendProtocol` 接口，**自己实现 Docker/K8s/VM 后端**；把 `LocalShellBackend` 视为「仅开发环境」 |
| **Subagent 并发控制** | 并行但阻塞 + worker pool 靠 Agent Server 配额；异步 subagent 依赖 Agent Protocol 服务器；中断恢复不精确（#3008）；**同步 subagent 不能嵌套** | 调度内核自己做并发配额、优先级、取消、超时；subagent 只当「上下文隔离的执行单元」用，**不把它当编排引擎** |
| **Skills 动态重载** | #5416：checkpointed thread 上不 re-scan，新增 skill 不可见 | 我们自己管 skill 版本与热更新，SkillsMiddleware 只当读取器 |
| **StoreBackend 异步** | #6120：async store 上挂死（缺 async ls/glob/grep/download） | 异步路径必须自己包一层，或只用 sync store |
| **Prompt injection 防御** | T1（High, Verified）memory/skill 零净化；T2 subagent description 不净化；T8 远程输出原样注入 | 接受其「trust the LLM」哲学，但**在治理层前置做内容净化、来源标记、输出隔离**，不能依赖 SDK |
| **Context Hub / LangSmith 依赖** | `ContextHubBackend`、`LangSmithSandbox`、tracing 全绑 LangSmith（商业） | 如果德勤要求私有化部署，只能留 `StateBackend`/`FilesystemBackend`/`StoreBackend`，tracing 需自建或走 LangGraph 自托管 data-plane |
| **Rubric 自评** | grader 也是一个 LLM 子 agent，成本与稳定性都是问题 | 只作为「可选质量门」，不作为放行依据 |

## ❌ 它没有、需要我们自己建

| 需要的能力 | Deep Agents 的状态 | 我们必须建什么 |
|---|---|---|
| **多租户隔离（产品级）** | 只有原语：`StoreBackend(namespace=...)` + `CompositeBackend` 路径路由 + `StateBackend` 线程级。**真正的租户模型（租户 → 用户 → 资源归属 → 授权决策）完全在 LangSmith Agent Server，我们用的是 OSS SDK，没有** | 租户模型 + 命名空间映射 + 资源归属标签 + 每租户 backend 生命周期 + 跨租户泄漏防护 |
| **策略/授权不可变** | 无策略对象。权限规则是调用方传入的可变列表；`required scaffolding` 护栏只是防 harness 自残 | 策略对象（版本化、签名、可下发）、策略与 agent 的绑定校验、运行时策略求值器、策略变更审计 |
| **审计事件账本 / event sourcing** | **完全没有**。无 append-only 事件流、无不可变日志、无重放。`RubricMiddleware` 的 "auditable" 是 rubric 分解可复核，不是账本 | append-only 审计账本（谁、何时、对哪个租户、调用了哪个工具、参数摘要、审批人、决策、成本），支持重放与合规导出 |
| **确定性规则路由** | `task` 工具由 LLM 自主选 subagent（只有白名单校验）。官方把确定性路由明确划归 LangGraph 层 | 意图分类 + 规则路由层（正则/分类模型/显式策略表）+ 与 LLM 自主委派的仲裁 |
| **灰度 / observe 模式** | **无**。无 shadow mode、无 dry-run、无流量切分、无 canary | 影子执行（同一输入双跑，只记录不生效）、按租户/比例灰度、版本对比与自动回滚 |
| **成本记账与预算门禁** | SDK **完全没有**成本计算/预算/上限。CLI 有 `/cost` 估算，但官方明说「**nothing in dcode caps spend or gates execution on them**」 | 统一 token/成本归集（按租户/用户/agent/run/工具）、预算上限与熔断、per-tool 成本、Anthropic prompt cache 命中成本拆分 |
| **多模型/多供应商成本与配额治理** | 只做「模型可插拔」，不管预算与配额 | 按租户的模型白名单、配额、限流、故障转移策略 |
| **厂商中立的执行器抽象（生产级）** | `BackendProtocol` 抽象层有了，但**实现全是外部厂商**（LangSmith/Daytona/Modal/E2B/Vercel）+ 无隔离的本地 shell | 自建容器/VM 执行后端（含镜像治理、网络策略、资源限额、生命周期、凭据注入），实现 `SandboxBackendProtocol` 即可插拔 |
| **合规与数据驻留** | OpenAI Responses API 默认保留对话（T7，Verified）；无数据驻留/区域路由/脱敏策略（PIIMiddleware 需用户自己装） | 数据驻留路由、强制脱敏管线、模型供应商策略矩阵、密钥分级与沙箱内不落明文 |
| **SLA / 可靠性运维** | LangGraph 提供 durable execution，但无配额、重试预算、熔断、依赖降级矩阵（LangChain 的 retry/fallback middleware 均需用户显式传入，**默认栈里一个都没有**） | 重试/降级/熔断策略层、幂等与去重、失败补偿、长任务编排（LangGraph 做执行，不做业务编排） |
| **安全基线管理** | 有 THREAT_MODEL.md（加分项），但**无基线检查器**、无镜像扫描、无 prompt 注入扫描 | 把 T1/T2/T3/T6/T8 转成可执行的门禁（路径归一化、命令 allowlist、内容净化、输出隔离） |

### 一句话结论

**Deep Agents 是一个优秀的「agent harness 参考实现」，但它不是「agent 平台」。**
它的价值集中在 **middleware 组合协议 / backend 分层协议 / 上下文三级漏斗 / 渐进式知识加载 / subagent 上下文隔离** 这五处设计模式上，可以直接抄。

而德勤要的**调度内核（并发配额、优先级、取消、幂等）、治理层（租户、不可变策略、审计账本、审批矩阵、灰度、成本门禁）、厂商中立执行器（自建容器沙箱）**这三块，Deep Agents **恰好一个都没有**——它把这些统统推给了 LangSmith 商业版（Managed Deep Agents / Agent Server / Sandboxes）。

**因此建议：把 Deep Agents 当作「agent 内核层（agent kernel）」的技术选型之一，与 LangGraph 原生 `create_agent` 并列评估；治理层与调度层完全自建，不要试图通过深度依赖 Deep Agents 来获得 —— 那等于把德勤的平台架构绑死在 LangSmith 商业版上。**

> ⚠️ 另有一条路径值得评估：**`deepagents-code`（CLI，MIT）里有 SDK 没有的东西** —— `/cost` 成本估算（genai-prices 费率表）、Auto-mode approval middleware、sandbox factory（Docker）、session stats。开源协议同为 MIT，可以借鉴其成本与审批实现思路，但**不要依赖 CLI 包**（它是一个终端产品，不是平台组件）。

---

**核验说明**：本报告所有 Python 侧结论均来自 2026-12-01 实际下载的 `deepagents-0.7.43-py3-none-any.whl` 解包源码（59 个 .py，约 32,215 行）；仓库结构、issue、release、scorecard 来自 GitHub API 实时查询；文档结论来自 `docs.langchain.com/oss/python/deepagents/*` 的 `.md` 原文。未找到的项已在正文明确标注（覆盖率数字、OpenAI Deep Research / Manus 对比、SDK 内成本记账、灰度模式、独立 tracing 存储）。
