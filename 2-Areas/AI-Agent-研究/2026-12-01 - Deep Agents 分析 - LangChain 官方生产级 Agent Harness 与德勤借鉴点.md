---
title: Deep Agents 分析 —— LangChain 官方「生产级 Agent Harness」与 Yuxi / AGH / DSH Super-agent 的区分
date: 2026-12-01
type: research-note
subject: github.com/langchain-ai/deepagents（MIT / Python + TypeScript / ⭐31,700 / 2025-07-27 建仓 / 2026-12-01 仍推送）+ PyPI deepagents 0.7.43
tags: [Agent-Harness, Deep-Agents, LangGraph, LangChain, Yuxi, Agnes-Harness, DSH-Super-agent, 德勤项目, 执行器抽象层, Middleware, Backend, 许可-MIT]
related_notes:
  - 2026-07-09 - Yuxi - Deep Research.md（← Deep Agents 的直接下游使用者）
  - 2026-11-30 - Agnes Harness (AGH) 分析 - 账本权威内核 + 双系统 + 受治理 RSI 与德勤调度内核对照.md
  - 2026-11-03 - DeepSeek Super-agent - 设计分析与德勤借鉴点.md
  - 2026-10-28 - DeepSeek Harness + DS Bot - 架构分析与德勤项目借鉴点.md
  - 2026-06-15 - Agent Harness 解析：智能体架构深度拆解.md（公众号存档）
  - 2026-06-16 - Agent Harness 全景解析 模型不是产品，基础设施才是.md（公众号存档）
  - ../../1-Projects/德勤/AI-Native/executor/abstract-interface.md
  - ../../1-Projects/德勤/AI-Native/executor/langgraph-adapter.py
  - ../../1-Projects/德勤/AI-Native/langgraph/langgraph_minimal_demo.py
  - ../../1-Projects/德勤/AI-Native/2026-11-05 - 德勤 Agent 平台借鉴清单 v1（Autoloop×Super-agent×DSH）.md
---

# Deep Agents 分析（2026-12-01）

> **一句话**：Deep Agents 是 **LangChain 官方出品的「开箱即用 Agent Harness」**，跑在 LangGraph 之上，
> 把 Claude Code / Manus / OpenAI Deep Research 那类长程 Agent 的必备件（规划、文件系统、子智能体、
> 上下文管理、技能、人工审批）做成**可插拔的 middleware + backend**。
> 它是**执行器层**的东西 —— **没有**调度内核、**没有**治理层、**没有**多租户/审计/授权模型。
> **它最值得注意的一点是：我们的 vault 里早就存了它的下游 —— Yuxi（语析）2026-07-09 那份笔记，
> 它的 Agent 引擎就是 Deep Agents。当时我们记的是 Yuxi，Deep Agents 藏在依赖里没被单独拆出来。**

---

## 0. 事实核实

| 维度 | 核实结果 | 证据 |
|---|---|---|
| 仓库 | `github.com/langchain-ai/deepagents` | GitHub API |
| 自我定位 | README 首屏标语：**"The batteries-included agent harness."** | README.md |
| 副标题 | "Deep Agents is an open source agent harness — an opinionated agent that runs out of the box. Extend, override, or replace any piece." | README.md |
| 许可 | **MIT** ✅ 可商用 | GitHub API `license: MIT` |
| 规模 | ⭐ **31,700** / fork 4,486 | GitHub API |
| 建仓 / 最近推送 | 2025-07-27 建仓 / **2026-12-01 01:44 仍有推送**（活跃） | GitHub API |
| PyPI | `deepagents` **0.7.43**（2026-11-28 发布），`requires_python >=3.11,<4.0` | PyPI JSON API |
| TS 版 | `deepagentsjs` **1.17.1**（2026-11-24，npm，独立仓，⭐1,657）—— **与 Python 版本号不对齐** | npm registry |
| 成熟度 | `Development Status :: 4 - Beta`；npm dist-tags 同时有 beta/rc/alpha 三套，**标签较乱** | wheel METADATA |
| 官方威胁模型 | `libs/deepagents/THREAT_MODEL.md`（39KB，自动生成）—— **9 条威胁 + 7 条数据分类 + 12+ 信任边界** | GitHub |
| 硬依赖 | `langchain >=1.5.2,<2` · `langchain-core >=1.8.5,<2` · `langgraph >=1.2.24,<2` · `langsmith >=0.16.2` · `wcmatch >=11.0` | PyPI `requires_dist` |
| 语言 | Python 主体 + **TypeScript 版 `deepagents.js`**（仓库 topics 含 typescript） | README + topics |
| TS 版 | `github.com/langchain-ai/deepagentsjs` | README 链接 |
| 终端编码 Agent | **Deep Agents Code**（`curl -LsSf https://langch.in/dcode \| bash`），官方明确定位 "similar to Claude Code or Cursor" | README |

> ✅ **许可分档**：MIT —— 这是我们目前看的开源 harness 里**最干净的一档**。
> 对比：Apple `ml-halo` 专有协议（不可 fork）、Datawhale 教程 CC BY-NC-SA（非商业）、
> AGH 主仓 Apache-2.0 但**两个技术报告仓无 LICENSE**。Deep Agents 主仓 + 文档，**可商用、可拷贝进交付物**。

---

## 1. ⭐ 它和 vault 里"已经保存的那个"是什么关系

### 1.1 直接答案：Yuxi（语析）

`/root/vault/2-Areas/AI-Agent-研究/2026-07-09 - Yuxi - Deep Research.md2026-07-09 - Yuxi - Deep Research.md`

那篇笔记（2026-07-09）的技术栈表里白纸黑字：

| 层 | Yuxi 的选型 |
|---|---|
| 后端 | FastAPI + **LangGraph v1** + ARQ（异步 worker） |
| **Agent 框架** | **直接引入 DeepAgents（langchain-ai）** ← 就是它 |
| 存储 | PostgreSQL + Redis + MinIO + Milvus + Neo4j |
| 部署 | Docker Compose（含 sandbox-provisioner 沙盒服务） |
| 致谢列表 | LightRAG / **DeepAgents** / DeerFlow / RAGflow / LangGraph / QwenPaw |

> ⚠️ **注意关系方向：不是"类似"，是"包含"** ——
> **Yuxi 是 Deep Agents 的一个多租户生产级落地样本**（⭐7,761 / MIT / 2026-11-30 仍在推）。
> 2026-07-09 那次我们从"Agent Harness 模板"的视角记了 Yuxi，**Deep Agents 本身没被单独拆出来**。
> 这次补上。

### 1.2 为什么 Yuxi 的架构语言和 Deep Agents 一模一样

Yuxi 的 `ARCHITECTURE.md` 第 4 条不变式原文：

> **Agent 能力 = Context + Middleware + Toolkits + Backends 组合**

而 Deep Agents 的核心设计语言正是 **middleware（可插拔能力）+ backend（可插拔执行/存储后端）**。
Yuxi 的代码目录结构也是照着这个骨架长的：

```
package/yuxi/agents/
├── BaseAgent
├── buildin/      ← 内置智能体
├── middlewares/  ← 把知识库/Skills/MCP/附件挂到运行时
├── toolkits/     ← 工具注册 + 内置工具
└── backends/     ← 沙盒 / Skills 外部执行后端
```

> 🎯 **这条才是本次调研最大的收获**：我们 7 月记 Yuxi 时，把它的 `Context + Middleware + Toolkits + Backends`
> 当成"Yuxi 的设计"记了下来。**现在知道那是 Deep Agents 的设计语言** ——
> 意味着 **Yuxi 笔记里的"借鉴点 1（可插拔 Agent Harness 思路）"实际上已经是 Deep Agents 的借鉴点**，
> 只是当时我们没认出它的出处。

---

## 2. 四者区分：Deep Agents / Yuxi / AGH / DSH Super-agent

这四个经常被混为一谈，但**分属四个不同的层**。

### 2.1 分层对照

| | **Deep Agents** | **Yuxi** | **Agnes Harness (AGH)** | **DSH Super-agent** |
|---|---|---|---|---|
| **是什么** | LangChain 官方 harness 库（Python/TS 包） | 一个用 Deep Agents 搭的多租户 Agent 平台 | 企业级 Agent Harness（运行时 + 插件生态） | 常驻自治 Agent 系统原型（研究性质） |
| **一句话** | 开箱即用的 Agent 内核零件盒 | Deep Agents 的落地样本 | 账本权威的企业运行时 | 组织级派活调度系统 |
| **形态** | 库 / SDK | 完整 Web 应用 | 框架 + 插件市场 | 单一 GitHub 仓库的主动式编码 Agent |
| **许可** | **MIT** ✅ | MIT ✅ | Apache-2.0（报告仓无 LICENSE） | MIT（原型） |
| **规模** | ⭐31.7k | ⭐7.8k | ⭐3.5k | ⭐24.9k（dsh-superagent-prototype） |
| **状态** | 活跃（2026-12-01 推送） | 活跃（2026-11-30 推送） | developer preview，**README 明说"还不能上生产"** | "Research prototype for reference only" |
| **核心抽象** | middleware / backend / subagent / skills | 多租户 + 知识库 + 图谱 + 工作台 | **账本（hash chain）+ 决策模型/大模型双系统 + 九接缝** | Source / Trigger / Thread / Eval / **Mandate** / Ticket / Assignment / Subscription |
| **谁在调度** | 无（谁调它谁驱动） | 平台侧调度 | 内核（Engine 是唯一写入者） | **Router 层**（只对人说话、派活） |
| **治理强度** | ⚠️ 几乎为零 | ⚠️ 几乎为零 | ✅ 强（账本 + fail-closed + 发布闸门） | ✅ 强（Policy 版本化 + Mandate 不可变） |
| **多租户** | ❌ 无 | ✅ 原生（Postgres/Redis/Milvus/Neo4q 隔离） | ⚠️ 部分 | ⚠️ 按 Source 配置 |
| **我们 vault 里的笔记** | ⬅ 本篇 | 2026-07-09 | 2026-11-30 | 2026-11-03 |

### 2.2 用一句话区分它们

- **Deep Agents** = **一个 Agent 内部的零件盒**（它管"这一个 agent 怎么干活"：怎么规划、怎么读写文件、怎么叫子 agent、怎么省上下文）
- **Yuxi** = **一个平台**（它管"很多用户、很多租户、很多知识库怎么共用这套零件"）
- **AGH** = **一个受治理的企业运行时**（它管"执行事实怎么被记账、授权怎么不可变、能力缺失怎么拒开"）
- **DSH Super-agent** = **一个组织**（它管"需求从哪来、谁接、授权范围多大、怎么回话"）

> ⚠️ **最容易混的是 Deep Agents 和 DSH Super-agent**：
> 两者都有"子 agent"概念，但
> **Deep Agents 的 subagent = 一个 agent 内部调另一个 agent（同步委派，上下文隔离）**；
> **Super-agent 的 Worker = 顶层常驻 session，按事件订阅 Thread（异步、跨会话、绕过 Router）**。
> 前者是**函数调用**，后者是**组织结构**。

### 2.3 我们德勤三层架构里的位置

按 2026-06-29 决策（**Hermes Agent v0.14 是唯一框架**，开源只作技术借鉴）：

```
┌─ 治理层（Policy 版本化 / Mandate 不可变 / Ticket 领域模型 / observe 首投灰度）
│   →  AGH ✅ / DSH Super-agent ✅      ❌ Deep Agents 无、Yuxi 无
├─ 调度内核（收事件 → 规则分活 → 派活 → 记每一步；零出站；厂商中立）
│   →  AGH ✅ / Autoloop ✅ / DSH Super-agent ✅   ❌ Deep Agents 无
└─ 执行器（Agent 实际干活的运行时）
   →  Hermes Agent v0.14 ✅（唯一选择）
      Deep Agents ← 平级替代品，**借鉴它的 middleware/backend 分层**
      Yuxi ← 平台形态参考
```

> 📌 **结论口径**：Deep Agents **不触碰**「Hermes 唯一框架」这条决策（它是执行器层的平级物，
> 且我们不需要用它替 Hermes）；它能补的是**执行器抽象层的内部结构设计**。

---

## 3. Deep Agents 的能力面（README 官方口径）

| 能力 | 官方描述 | 对德勤的意义 |
|---|---|---|
| **Sub-agents** | "delegate tasks to agents with isolated context windows" | 长任务上下文隔离 |
| **Filesystem** | "read, write, edit, or search over pluggable local, sandboxed, or remote backends" | ⭐ **backend 可插拔 = 我们执行器抽象层的现成范式** |
| **Context management** | "summarize long threads and offload tool outputs to disk" | ⭐ 与 DS Bot 的 context steward 同一问题域 |
| **Shell access** | "run commands in your sandbox of choice" | 沙箱执行 |
| **Persistent memory** | "pluggable state and store backends for cross-session recall" | 跨会话记忆 |
| **Human-in-the-loop** | "approve, edit, or reject tool calls before they run" | ⭐ **正好补我们内核缺的 approval 接缝** |
| **Skills** | "reusable behaviors the agent can load on demand" | ⭐ 与我们 skills 体系同构 |
| **Tools** | "bring your own functions or any MCP server" | MCP 接入 |

**四条设计原则**（README 原文）：
1. **Opinionated** — 默认值针对长程、多步工作调优
2. **Extensible** — 可覆盖/替换任意一件而**不必 fork**
3. **Model-agnostic** — 任何支持 tool calling 的模型（前沿 / 开源 / 本地）
4. **Production-ready** — 基于 LangGraph（streaming / persistence / checkpointing）+ LangSmith 一等公民的 tracing / evaluation / deployment

> 🎯 **第 2 条是我们最想要的**：「extend, override, or replace any piece without forking」
> —— 这正是**厂商中立执行器抽象层**最需要的能力，而且是被大厂官方背书的做法。

---

## 4. Deep Agents 的"治理真空"（我们最关心的：它**缺**什么）

按我们 2026-11-05 的 **8 条内核下限**逐条核：

| # | 我们的内核下限 | Deep Agents | 判定 |
|---|---|---|---|
| 1 | 唯一写入点 + 单事务 | 无事件账本，状态在 LangGraph checkpoint / Store | ❌ |
| 2 | 授权不可变 + 规则版本化 | 无（模型自己判断 HITL） | ❌ |
| 3 | 指令数据分离 + 字段白名单 | 无内建约束，靠 prompt / tool schema | ❌ |
| 4 | 跳数熔断（链级） | ❌ 无（子 agent 委派深度无熔断） | ❌ |
| 5 | 事件溯源 + `why` 命令 | ⚠️ 有 LangSmith trace（可观测但非权威账本） | ⚠️ 部分 |
| 6 | 核心零出站网络 | ❌ 本身就是模型驱动运行时 | ❌ |
| 7 | 厂商中立接口 | ✅ **middleware + backend 双层可插拔，比我们做得更系统** | ✅ |
| 8 | 首投 observe 灰度 | ❌ 无（LangSmith 有 eval，但非"首投灰度闸门"） | ❌ |
| 补 | **多租户隔离** | ⚠️ 仅有原语（`StoreBackend(namespace=callable)` + `CompositeBackend` 路径路由 + `StateBackend` 线程级）；**真正的租户模型在 LangSmith Agent Server，不在 OSS SDK** | ❌ |
| 补 | **审计事件账本** | ❌ 无（**AGH 补了这一层**） | ❌ |
| 补 | **事件驱动调度** | ❌ 无（**Super-agent 补这一层**） | ❌ |
| 补 | **审批门禁（HITL）** | ✅ **有且成熟**：approve / edit / reject / respond + 条件中断 + 参数编辑（依赖 checkpointer） | ✅ |
| 补 | **成本记账 / 预算门禁** | ❌ SDK 无（只有 token 计数）；CLI 的 `/cost` 官方明说"display-only，不 cap spend" | ❌ |
| 补 | **灰度 / observe / 影子执行** | ❌ 无（未找到 shadow / dry-run / traffic splitting / canary 任何实现） | ❌ |
| 补 | **确定性规则路由** | ❌ 无（`task` 由 LLM 自主选 subagent；官方把确定性路由划归 LangGraph 层） | ❌ |
| 补 | **本地沙箱隔离** | ❌ **Python SDK 不提供 Docker 隔离**；`LocalShellBackend` 零隔离；真隔离要买 LangSmith/Daytona/Modal/E2B/Vercel 或自建 | ❌ |

> 📌 **这张表就是本次调研的核心结论**：
> **Deep Agents 把"执行器"这一层做得很完整，但治理层、内核层、多租户层全是空的。**
> 而这三层恰好是 **AGH / DSH Super-agent / Yuxi** 各自占的位置。
> → **四个项目不是竞品，是互补的四层拼图。** 这也解释了为什么 AGH 会把 Super-agent 移植成自己的插件。

---

## 5. Deep Agents 内部机制（源码级，2026-12-01 实测）

> 证据来源：当日实际下载 `deepagents-0.7.43-py3-none-any.whl` 解包源码（**59 个 .py，约 32,215 行**）
> + GitHub API 实时查询（tree / issues / scorecard）+ 官方文档 `.md` 原文。
> 未找到的项一律标注"未找到"，不编。

### 5.1 版本与依赖（关键约束）

| 项 | Python (`deepagents`) | TypeScript (`deepagents`) |
|---|---|---|
| 最新版 | **0.7.43**（2026-11-28） | **1.17.1**（2026-11-24） |
| 仓库 | `langchain-ai/deepagents`（monorepo，MIT） | `langchain-ai/deepagentsjs`（独立仓，MIT） |
| ⭐ / fork | 31,700 / 4,186 | 1,657 / 317 |
| Python 要求 | `>=3.11,<4.0`（classifier 到 3.14） | Node ESM |
| 硬依赖 | `langchain>=1.5.2,<2` · `langchain-core>=1.8.5` · `langgraph>=1.2.24,<2` · `langsmith>=0.16.2` | `langchain@^1.6.4` · `@langchain/langgraph@^1.6.1` 等 |
| 成熟度 | `Development Status :: 4 - Beta` | npm dist-tags 有 beta/rc/alpha 三套，**标签较乱** |

> ⚠️ **两条硬事实**：
> ① **必须 LangChain 1.x + LangGraph 1.x**。Deep Agents 本质是 LangChain 1.x `create_agent()` 之上的封装层，**不是独立 runtime**。
> ② **Python 0.x / TS 1.x 版本号不对齐**，两边独立发版节奏 —— 跨语言团队要注意。
> ③ monorepo 里还有 `deepagents-code`（CLI，0.2.16，类似 Claude Code）和 `deepagents-talon`（0.1.2，多渠道机器人）—— **都不是 harness SDK 本体**。

### 5.2 包内模块（wheel 实测行数）

| 模块 | 行数 | 职责 |
|---|---|---|
| `graph.py` | 1,049 | 唯一公开入口 `create_deep_agent()`，组装 middleware 栈 / backend / subagent 图 / prompt |
| `middleware/` | 15,410 | **全部 harness 能力**（见 5.3） |
| `backends/` | 10,274 | 可插拔文件系统 + 沙箱执行后端 |
| `profiles/` | 4,577 | **Harness / Provider Profile**：按模型打 system prompt / 工具集 / middleware 补丁 |
| `_models.py` | — | `resolve_model()` / provider 别名映射 |
| `_excluded_middleware.py` | — | profile 级 middleware 排除校验 + 「required scaffolding」护栏 |

`middleware/` 细分：`filesystem.py`(178KB)、`summarization.py`(104KB)、`async_subagents.py`(79KB)、`rubric.py`(62KB)、`skills.py`(57KB)、`subagents.py`(51KB)，加 `memory.py` / `patch_tool_calls.py` / `unsupported_content.py` 与一批私有模块 `_blob_offload` / `_fs_interrupt` / `_message_eviction` / `_overflow_clip` / `_parent_notifier` / `_prompt_caching` / `_skill_tools` / `_tool_disclosure` / `_tool_exclusion`。

**仓库 monorepo 结构**：`libs/{deepagents, code, talon, acp, partners, evals}` + 根级 `openwiki`。
`libs/partners/` = 第三方沙箱适配（daytona / modal / runloop / vercel / e2b），**独立 pip 包，不是 deepagents 依赖**。

### 5.3 `create_deep_agent()` 签名与关键语义

```python
def create_deep_agent(
    model=None, tools=None, *,
    system_prompt=None,
    middleware=(),                 # 按 .name 就地替换栈内条目
    subagents=None,                # SubAgent | CompiledSubAgent | AsyncSubAgent
    skills=None,                   # 路径列表（相对 backend root）
    memory=None,                   # 路径列表（如 AGENTS.md）
    permissions=None,              # FilesystemPermission[]
    backend=None,                  # BackendProtocol，默认 StateBackend()
    interrupt_on=None,             # {tool: bool | InterruptOnConfig}
    response_format=None, state_schema=None, context_schema=None,
    checkpointer=None, store=None, cache=None,
    debug=False, name=None,
) -> CompiledStateGraph
```

关键语义（源码 docstring 逐条核实）：

- `model=None`（默认 `claude-sonnet-4-6`）**已弃用**，0.5.3 起告警，**1.0.0 将移除**
- `tools=` 是**纯增量**，永不删除内置工具；下线内置工具需 `HarnessProfile.excluded_tools` 或自传 `FilesystemMiddleware(tools=[...])`
- `system_prompt` 拼装顺序固定 `USER → BASE → SUFFIX`
- `permissions` 三种 `mode`：`allow` / `deny` / `interrupt`；**存在 interrupt 规则时自动装 `HumanInTheLoopMiddleware`**，并与 `interrupt_on=` 合并（用户传入的 per-tool 优先）
- `checkpointer` / `store` / `cache` **全部透传给 LangChain 的 `create_agent()`，Deep Agents 自己不实现**
- `state_schema` 必须是 `DeepAgentState` 的 TypedDict 子类

**测试规模**：`libs/deepagents/tests/` 下 **90 个测试文件、约 2.86 MB**，含 snapshot 测试（锁 system prompt 与 tool schema）与 benchmark 测试。
⚠️ **未找到覆盖率配置**（`pyproject.toml` 无 coverage 门槛，CI 无 coverage gate）→ **官方未公布覆盖率数字**。

### 5.4 Middleware 体系（重点）

**Deep Agents 自有 middleware：**

| Middleware | 作用 |
|---|---|
| `FilesystemMiddleware` | 虚拟文件系统工具（`ls`/`read_file`/`write_file`/`edit_file`/`delete`/`glob`/`grep`/`execute`）、权限执行、工具输出 eviction/offload（3,900+ 行） |
| `SubAgentMiddleware` | 生成 `task` 工具，委派同步 subagent |
| `AsyncSubAgentMiddleware` | 后台/远程 subagent 生命周期（start/check/update/cancel/list） |
| `SummarizationMiddleware`（实现类私有 `_DeepAgentsSummarizationMiddleware`） | 上下文摘要压缩 + 历史 offload + `compact_conversation` 工具 |
| `SkillsMiddleware` | 技能渐进披露（metadata → 全文 → 资源），skill 工具披露 |
| `MemoryMiddleware` | 启动时读 `AGENTS.md` 注入 system prompt |
| `RubricMiddleware` | **评分器子 agent**，按 rubric 驱动自评迭代（`before_agent`/`after_agent`） |
| `PatchToolCallsMiddleware` | 修复中断恢复后的悬空 tool call / 畸形参数 |
| `UnsupportedContentMiddleware` | 模型不支持的多模态内容改写为文本占位 |
| `_ToolExclusionMiddleware` | 按 profile 的 `excluded_tools` 过滤工具 |
| `_LazyAnthropicPromptCachingMiddleware` | 懒加载 prompt caching（非 Anthropic 模型 no-op） |

**从 LangChain 1.x 借来的**（非 Deep Agents 自研）：`HumanInTheLoopMiddleware`、`ModelRefusalMiddleware`、`BedrockPromptCachingMiddleware`、`FireworksPromptCachingMiddleware`、`TodoListMiddleware`。

> ⚠️ **重要更正（外部宣传常见错误）**：
> **`todo`/planning 不是 Deep Agents 自带 middleware**。`TodoListMiddleware`（提供 `write_todos`）来自 `langchain.agents.middleware.todo`，
> Deep Agents **只在 OpenAI Codex harness profile 里挂载它**。**默认 `create_deep_agent()` 不含 todo 工具。**
> README 里「The agent can plan」指的是 subagent 规划能力，不是 todo 工具。
> → **我们引用时不能说"Deep Agents 自带 todo/规划工具"。**

**组装顺序（`create_deep_agent` 硬编码 "full stack"）：**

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
- 传入实例若 `.name` 与栈内某条目匹配 → **原地替换该实例**（不合并、不追加）
- 不匹配的 → 落到 `PatchToolCallsMiddleware` 之后、profile/prompt-caching/memory 之前
- 替换是**全量替换**：`override` 不继承默认值 ⚠️ 源码明确警告：覆盖 `FilesystemMiddleware` 必须自己传 `backend` 和 `permissions`
- declarative subagent **不继承**主 agent 的 middleware 定制，需在 subagent 自己的 `middleware` 字段单传

**hooks：是 LangChain 1.x 标准 8 钩子，完全同一套机制。**
`before_agent` / `before_model` / `after_model` / `wrap_model_call` / `after_agent` / `wrap_tool_call`（+ 各自 async 版）。
→ **Deep Agents 没有自造 middleware 体系，它 100% 复用 LangChain 1.x 的 agent middleware。**

**「extend, override, or replace any piece without forking」的三层载体**：
1. `middleware=` 参数（按 name 覆盖）
2. `HarnessProfile`（`extra_middleware` / `excluded_middleware` / `excluded_tools` / `tool_description_overrides` / `base_system_prompt` / `system_prompt_suffix`）
3. `BackendProtocol`（换执行环境不改 agent 代码）

⚠️ **不可变性护栏**：`required scaffolding` 集合 —— 试图移除 `FilesystemMiddleware` / `SubAgentMiddleware` **直接抛 `ValueError`**；
排除项匹配不到任何条目也抛 `ValueError`。**这是 harness 自我保护，不是租户策略。**

**Tracing 策略**：内置 middleware 全部设 `trace_policy = TracePolicy(process_inputs=omit_payload)` → LangSmith 里 lifecycle hook span 的 **input 记为空**，避免完整 state 写进 trace。✅ 这是个好默认，可直接抄。

### 5.5 上下文管理：三级漏斗（阈值可直接抄）

**① Offload（工具输出落盘）** —— `FilesystemMiddleware` + `_blob_offload.py` + `_message_eviction.py`
- 阈值：**20,000 token**（工具调用入参或结果超出即触发）
- 入参超限 → 完整文件内容 offload 到 backend，tool call 里只留截断版
- 结果超限 → 写入 backend，对话里替换为**文件路径引用 + 前 10 行预览**，agent 用 `read_file`/`grep` 回来取
- 大二进制走 blob store（按 digest 命名），历史消息存占位引用，需要时 hydrate
- `_message_eviction.py` 做内容预览裁剪（head 5 行 + tail 5 行）

**② Summarization（历史压缩）** —— `SummarizationMiddleware`
- 触发：**模型 profile `max_input_tokens` 的 85%**；profile 缺失时回退 **170,000 token 触发 / 保留 6 条消息**
- `keep` 默认保留 **10% token** 的近期上下文
- `trim_tokens_to_summarize` 默认 **4000 token** —— 超出部分**不送模型摘要，直接丢弃**
- `summarizer=` 可换成更便宜的模型或自定义 callable（需 `deepagents>=0.7.26`）
- 另有 `compact_conversation` 工具，让 agent 主动在任务间隙压缩（`>=0.7.26`）

**③ Prompt caching**
Anthropic / Bedrock / Fireworks 三家 caching middleware **无条件注册**，非对应模型自动 no-op。
位置刻意排在用户 middleware 之后、MemoryMiddleware 之前，**以最大化缓存前缀命中**。

**④ 工具面收敛** —— `_tool_disclosure.py` / `_tool_exclusion.py`
未使用的内置工具 schema 仍会每轮发送；用 `excluded_tools` 从源头砍掉，**显著降低基线 prompt 体积**。

### 5.6 Backend 体系（两级协议分层 —— 最值得抄的一处）

```python
class BackendProtocol(abc.ABC):
    ls / read / grep / glob / write / edit / delete
    upload_files / download_files
    # + async 双胞胎

class SandboxBackendProtocol(BackendProtocol):   # 扩展：加 shell
    id: str
    execute(command, *, timeout=None) -> ExecuteResponse

class BackendConsumer(Protocol):                   # 中间件可反向拿 backend
    bind_backend(backend) -> None
```

> 🎯 **设计要点**：`grep`/`glob`/`ls` 放在**基础协议**而非沙箱协议上 ——
> StateBackend/StoreBackend 没有 shell，用纯 Python 实现字面量（非正则）匹配并返回结构化结果，支持 `max_count` 截断。
> 官方明确说明：这些工具**不是** `execute` + shell `grep` 的糖衣，也不应假设 shell 一定存在。
> **这个"最小能力集 + 可选能力集"的两级协议，正是"厂商中立执行器抽象层"的现成参考实现。**

| Backend | 存储位置 | `execute` | 特点 |
|---|---|---|---|
| `StateBackend` | LangGraph agent state（默认） | ❌ | 线程级；跨轮靠 checkpointer，跨线程不共享 |
| `FilesystemBackend` | 本地磁盘 `root_dir` | ❌ | `virtual_mode=True` 可做路径沙箱；⚠️ **默认 `virtual_mode=None`→False 不做任何路径限制**（已弃用，计划 0.5.0 翻转） |
| `StoreBackend` | LangGraph Store | ❌ | 跨线程持久；`namespace` 是 callable，可按 `rt.server_info.user.identity` **动态分租户** |
| `CompositeBackend` | 按路径前缀路由 | 取决于 default | **最长前缀优先**；`artifacts_root` 隔离中间件 offload 产物；grep 结果跨路由合并并回填前缀 |
| `LocalShellBackend` | 本地磁盘 + 本机 shell | ✅ | `subprocess.run(shell=True)`，**零隔离**；`inherit_env=True` 会把全部环境变量（含 API key）暴露给命令 |
| `LangSmithSandbox` | LangSmith 托管沙箱 | ✅ | 默认 timeout 30 分钟；`enable_capture_offload` 在沙箱内截断大输出 |
| `ContextHubBackend` | LangSmith Hub agent repo | ❌ | Git 仓库语义持久化 |

**切换 backend 不用改 agent 代码** —— `backend=` 是一个参数，`BackendProtocol` 就是完整抽象边界。
两个前提：
1. **工具面会变**：`execute`/`delete` 在后端不支持时**自动从模型可见工具列表中隐藏**
2. ⚠️ **权限只在 tool 层生效，不在 backend 层** —— 源码 docstring 原文：*"Direct backend usage does not currently incorporate `permissions`."*

### 5.7 沙箱执行：**它给抽象，不给隔离**

> ⚠️ **这是选型级硬约束，德勤私有化部署必须知道。**

- **Python SDK 本身不提供 Docker 隔离。** 隔离边界由**后端供应商**提供。
- `BaseSandbox` 是抽象基类：`execute()` 是唯一抽象原语，**所有**文件操作都通过 shell 命令派生。官方注释直白承认：`BaseSandbox` **不缩小也不分割 `execute()` 的信任边界**。
- 供应链安全：路径参数用 **base64 编码**后嵌进 shell 模板，避免 shell 元字符注入。
- `LocalShellBackend` 是**唯一默认存在的本地 shell**，且**不是默认后端**；官方文档明确警告它**不适用于 Web 服务 / HTTP API**，无隔离，只能在受控开发环境用。
- **Docker 在 CLI 侧**（`libs/code` 的 `sandbox_factory.py`，支持 `SANDBOX_TYPE=docker`），**不在 SDK 里** —— open issue #5428 就是在要这个。
- 官方 issue **#2882「Native local sandbox backend (Linux, 无云依赖)」12 个 reaction** → **社区最大痛点就是没有本地沙箱**。

> 📌 **结论**：**真正生产级隔离需要你买 LangSmith Sandbox / Daytona / Modal / E2B / Vercel Sandbox 之一，或自己实现 `BaseSandbox` 子类接 Docker/容器。**
> 德勤政务/金融客户若要求**私有化 + 本地隔离**，**这条路必须自建**。

### 5.8 Sub-agent 机制

**委派方式**：`SubAgentMiddleware` 生成一个名为 **`task`** 的工具（`TaskToolSchema`，字段 `description` + `subagent_type`，`infer_schema=False`，未知 key 直接 reject）。

**上下文隔离（两种 `mode`）**：
- **`mode="isolated"`（默认）**：subagent **只看到 task description**，不继承父对话历史 / 父 system_prompt / 父 skills / 父 middleware。父 agent 只拿回**最终结果**，中间几十次 tool call 不回灌父上下文 → **这是 subagent 的核心价值：解 context bloat**
- **`mode="fork"`（实验性）**：继承父对话历史 + system_prompt，task description 作为 HumanMessage 追加在继承对话之后；**禁止定义 `skills`**；不继承父 `response_format`。目的：**保住 prompt cache 前缀**

**嵌套**：⚠️ **子图内不含 `SubAgentMiddleware`** —— **同步 subagent 不能嵌套 subagent**。
`mode="fork"` 有 `_FORK_RECURSION_REFUSAL` 保护。异步 subagent 可以（跑在远端 Agent Server）。

**并发**：
- 同步 subagent：**并行但阻塞**（父一轮内可发多个 `task` 并行，但要等全完成）
- 异步 subagent（需 `graph_id` + 可选 `url`/`headers`）：**并行且不阻塞**。工具集 `start_async_task` / `check_async_task` / `update_async_task` / `cancel_async_task` / `list_async_tasks`；状态机 `pending → running → success|error|timeout|cancelled|interrupted|waiting`；可 `update_strategy="enqueue"`
- ⚠️ **并发上限由 worker pool 决定，不是框架管**：`langgraph dev` 下 supervisor + N 个并发 subagent 需要 N+1 个 worker slot

**状态回传**：subagent 可通过 `Command` 回写父 state；父 state 的 `todos` / `structured_response` 等 key 被 `_EXCLUDED_STATE_KEYS` 过滤。
若多个并行 `task` 改同一自定义字段，**必须给该字段配 reducer**，否则 `InvalidUpdateError`。

**Tracing**：subagent run 带 `lc_agent_name` / `ls_agent_type="subagent"` / `lc_subagent_tool_call_id`，可在 LangSmith UI 按 subagent 过滤。

### 5.9 Skills 机制（**就是 SKILL.md**）

- **格式**：一个目录放 `SKILL.md` —— YAML frontmatter（必需 `name` + `description`）+ markdown 指令正文；可选 `scripts/`、`references/`、`assets/`。遵循 **Agent Skills 规范**（`agentskills.io/specification`）
- **存在哪**：**不在固定位置**。`skills=["/skills/user/", "/skills/project/"]` 指定**源目录**（相对 backend root），`SkillsMiddleware` 运行时从 backend 读取（StateBackend 灌进 state / FilesystemBackend 读磁盘 / CompositeBackend 多源路由）

**按需加载（渐进披露三层）：**

| 层 | 加载什么 | 何时 |
|---|---|---|
| 1 Metadata | frontmatter 的 `name` + `description` | **启动时全部注入 system prompt** |
| 2 Instructions | `SKILL.md` 正文 | agent 判断相关后用 `read_file` 读 |
| 3 Resources | `scripts/`、`references/`、`assets/` | 指令要求时才读 |

**机制细节**：
- Skills 加载后缓存在 state，**每线程只加载一次**；要感知新增/修改/删除需把 `skills_metadata` 设为 `None` ⚠️ **对应未修的 issue #5416（checkpointed thread 上永不 re-scan）—— 生产 bug**
- **`pinned_skills`**：强制把指定 skill 的 `SKILL.md` 作为独立 HumanMessage 追加进对话，保证模型一定看到
- **Skill 可声明工具**：frontmatter 的 `metadata.include_tools` → 按 skill **动态暴露/隐藏工具**（可解 MCP 工具懒加载）
- **Skill 权限**：读/写/审批三档（只读 skill → 路径 `write` 设为 `deny`；需审批 → `mode="interrupt"`）
- 硬限制：`MAX_SKILL_FILE_SIZE` = **10MB**，超限直接跳过；⚠️ **`AGENTS.md`（memory）没有大小上限** —— 威胁模型明确标注了这个不对称

### 5.10 治理能力逐条判定（**我们最关心的**）

| 能力 | 判定 | 实现位置 / 说明 |
|---|---|---|
| **多租户隔离** | **部分（且不在 SDK 内）** | SDK 只有原语：`StoreBackend(namespace=lambda rt: (rt.server_info.user.identity,))` + `CompositeBackend` 路径路由 + `StateBackend` 线程级。**真正的多租户（auth handler / 资源归属 / 403）属于 LangSmith Agent Server**，SDK 本身不跑服务器 |
| **策略/授权不可变** | **无** | 权限规则是**声明式但可变**：`FilesystemPermission` 由调用方传入，首匹配胜出，**运行时不可被模型改**但**可被应用代码随时改**。`required scaffolding` 护栏是**防 harness 自残**，不是策略不可变性。**没有策略对象、没有版本、没有签名** |
| **审计事件账本 / event sourcing** | **无** | 全仓 grep `audit|event_sourc|ledger|event_log` 只命中注释。**无 append-only 事件流、无不可变日志、无重放语义** |
| **确定性规则路由** | **无（SDK 内）** | `task` 工具由 **LLM 自主选择** `subagent_type`（有白名单校验，但选哪个由模型决定）。官方把确定性路由明确划归 **LangGraph 层**（`add_conditional_edges` 自己搭） |
| **审批门禁 (human gate)** | **✅ 有（成熟）** | 三条路径：① `interrupt_on=` → 自动装 `HumanInTheLoopMiddleware`；决策类型 **approve / edit / reject / respond**；支持条件中断（`when` predicate）、多个 tool call、拒绝消息、工具参数编辑、subagent 内部中断。② `FilesystemPermission(mode="interrupt")` → `_fs_interrupt.py` 编译成带 `when` 谓词的 `InterruptOnConfig`。③ 异步 subagent 可停在 `waiting` 请求输入（beta）。**前提：必须配 checkpointer** |
| **灰度 / observe 模式** | **无** | 未找到 shadow mode / dry-run / traffic splitting / canary / 路由 feature flag 任何实现。`HarnessProfile` 可按模型分流，但那是配置分发不是运行时灰度 |
| **成本记账** | **无（SDK 内）** | SDK 只有 token **计数**（`count_tokens_approximately`，用于摘要触发判断）。**无成本计算、无预算上限、无 spend cap、无 usage 归集**。⚠️ CLI `deepagents-code` 有 `/cost`（费率来自 `genai-prices`），但官方明说 *"Estimates are display-only. **Nothing in dcode caps spend or gates execution on them**"* |
| **速率限制 / 重试 / 降级** | **部分（靠 LangChain 预置）** | 需用户从 LangChain 预置显式传入：`ModelRetryMiddleware`、`ToolRetryMiddleware`、`ModelFallbackMiddleware`、`ModelCallLimitMiddleware`、`ToolCallLimitMiddleware`、`ModelRouterMiddleware`、`PIIMiddleware`（redact/mask/hash/block）、`ToolErrorMiddleware`。⚠️ **默认栈里一个都没有** |
| **输入净化 / prompt injection 防御** | **弱** | 官方 README 原文：**"Deep Agents follows a 'trust the LLM' model. The agent can do anything its tools allow. Enforce boundaries at the tool/sandbox level, not by expecting the model to self-police."** 威胁模型 T1（High/Verified）：memory/skill 内容**零净化**注入 system prompt |
| **租户级隔离的执行器** | **部分** | `CompositeBackend` + `StoreBackend(namespace=...)` 可做路径/namespace 级隔离；⚠️ **`execute` 工具不受 `permissions` 约束** |

### 5.11 可观测与持久化

| 项 | 判定 |
|---|---|
| **LangSmith 集成** | **深**。`langsmith>=0.16.2` 是硬依赖；middleware hook span 设 `TracePolicy(process_inputs=omit_payload)`；subagent run 带 `lc_agent_name`/`ls_agent_type`/`lc_subagent_tool_call_id`；异步 subagent **跨进程传播 trace header**（`langsmith-trace` + `baggage` 含 metadata/project + `_NEST_UNDER_PARENT`），保证远程 run 挂在父 trace 下 |
| **独立 tracing 存储** | **❌ 无**。没有自带 trace 持久化层 / trace DB / 审计存储。**SDK 不产出任何可导出的结构化审计流** |
| **Eval / 打分** | `RubricMiddleware` 是 SDK 内的 grader 子 agent（`before_agent`/`after_agent` 驱动自评迭代，可配 `max_iterations`、grader tools/middleware）；**官方 scorecard 在 `libs/evals/`（独立包，非依赖）** |
| **自建 observability hook** | **✅ 可行**。8 个 middleware 钩子 + 自定义 `AgentMiddleware` = 插入审计/成本/策略检查点的标准位置 |
| **checkpointing** | **完全委托 LangGraph**。`checkpointer`/`store` 直接透传给 `create_agent()`，**Deep Agents 不实现持久化** |
| **中断恢复** | LangGraph `interrupt()` 机制。SDK 只做三件事：① `interrupt_on` 自动装 HITL；② `PatchToolCallsMiddleware` 修复恢复后残留的悬空 tool call；③ `_fs_interrupt.py` 把权限规则编译成带 `when` 谓词的 interrupt。**恢复必须用同一个 `thread_id`**；⚠️ issue #3008「异步 subagent 精确恢复」未关闭 |

### 5.12 ⚠️ 官方威胁模型（**这是本篇最可立刻用的产物**）

`libs/deepagents/THREAT_MODEL.md`（39KB，2026-03-28 自动生成）—— **9 条威胁（T1–T9）+ 7 条数据分类（DC1–DC7）+ 12+ 信任边界**。

| ID | 威胁 | 严重度 | 状态 |
|---|---|---|---|
| **T1** | memory/skill 文件内容注入 system prompt，**零净化** | **High** | Verified |
| T2 | subagent `description` 传播 prompt injection | Medium | Likely |
| **T3** | `LocalShellBackend` 任意命令执行（`shell=True`，无过滤） | **High** | Verified |
| T5 | 超大 skill 文件 DoS（10MB 上限，**memory 无上限**） | Low | Verified |
| T6 | `virtual_mode=True` 被 shell 绕过路径限制 | Medium | Verified |
| T7 | OpenAI Responses API 默认保留对话数据 | Medium | Verified |
| T8 | 远程 async subagent 输出原样注入主上下文 | Medium | Likely |
| T9 | `FilesystemBackend` 默认不限制路径 | Info | Verified |

**官方明确列为 Out-of-Scope（即"不归我管"）**：部署安全（HTTPS/auth/网络 ACL）、用户工具的 prompt injection 危害、模型自身行为、checkpointer/store 后端安全、供应链攻击、AGENTS.md 里的凭据泄漏、远程 LangGraph server 被攻破。

> 🎯 **德勤用法**：这份威胁模型**可以直接改写成我们客户安全评审的基线清单** —— 政务/金融客户必问的"沙箱隔离""注入防护""路径越界""数据留存"，这里每一条都有对应的缓解方向。

### 5.13 官方 benchmark（**选型基线数字，注意读法**）

`libs/evals/`（343 文件）记分卡，按 `.github/workflows/unified_evals.yml` 自动产出。数据集：`harbor-index`(82, autonomous) / `tau3-subset`(30, conversation) / `context-retrieval`(30, context)，另有 lite 冻结子集。

Lite 档 micro avg@k 排序（3 rollouts/task，二元 reward）：
```
GPT-5.6 sol 0.528 > Claude Opus 4.8 0.407 > GPT-5.6 terra 0.398
  > GPT-5.6 luna 0.370 > Claude Sonnet 5 0.278 > GLM-5.2 0.241
```
Full 档示例（GPT-5.6 terra）：macro pass@k 0.567 / avg@k 0.461；micro 0.458 / 0.359。配置 `agent_impl=bare` / `profile=full` / `sandbox=docker` / `judge=gpt-5.6-luna` / wall ~4h。

⚠️ **判读要点**：
1. 这些数字衡量的是**「模型在 Deep Agents harness 上的表现」**，**不是「Deep Agents 比别家好」**。**无 baseline 对照、无消融**
2. **自主类任务 pass@k 只有 0.268（terra）** → 长程自主完成率不足 30%，这是选型必须知道的基线
3. 评分是**二元 reward（0/1）**，粒度粗
4. 14/246 trial 因 agent/verifier 超时 + 1 次 OOM 被算作失败
5. **无 Claude Code / Manus / OpenAI Deep Research 的同口径对比**

### 5.14 关键 open issues（按 reactions）

| # | 标题 | 反应 | 备注 |
|---|---|---|---|
| **2882** | **Native local sandbox backend (Linux, 无云依赖)** | 12 | ⚠️ **说明 SDK 没有本地沙箱** |
| 2630 | Provider-native file uploads | 8 | |
| 5428 | `SANDBOX_TYPE=docker` 本地容器化开发 | 5 | Docker 支持在 CLI 侧 |
| 3796 | Landlock-confined shell backend | 2 | 沙箱加固方向 |
| **6398** | 把 Auto mode approval middleware 抽出来给 dcode 之外用 | 2 | ⚠️ **审批逻辑在 CLI 内，非 SDK** |
| 616 | 基于 Skill 懒加载 MCP 工具 | 1 | |
| **5416** | **SkillsMiddleware 在 checkpointed thread 上永不 re-scan** | 1 | ⚠️ **生产 bug：新增 skill 不可见** |
| 5469 | `LocalShellBackend(virtual_mode=True)` 的 `execute` 返回 host 路径被错误嵌套 | 1 | |
| 5532 | A2A client / 远程 subagent 委派 | 1 | |
| 5781 | `PatchToolCallsMiddleware` 漏掉孤立的 Responses `function_call` block | 0 | |
| **6120** | **StoreBackend 在 async store 上挂死**（缺 async ls/glob/grep/download） | 0 | ⚠️ 异步场景风险 |
| 6503 | `compact_conversation` 跳过 `_offload_inline_media`，内联图片丢失 | 0 | |
| 4408 | sandbox `read()` 的 OOM 漏洞，绕过 `MAX_BINARY_BYTES` | 0 | ⚠️ 安全 |
| 6329 | 虚拟路径解析错误逃出 filesystem tool 边界 | 0 | |
| 3008 | `AsyncSubAgentMiddleware` 中断任务精确恢复 | 0 | |
| 5448 | `HumanInTheLoopMiddleware` 加 LLM 安全分类器（Auto Tool Execution） | 0 | ⚠️ **官方认可当前 HITL 缺智能审核** |

> ⚠️ **官方自陈的硬约束**：`model=None` 已弃用（1.0.0 移除）；`FilesystemBackend.virtual_mode` 默认 False（计划 0.5.0 翻转）；`mode="fork"` 实验性；`HarnessProfile` beta；异步 `waiting` 状态 beta；
> 且 **`create_deep_agent` 源码带 `# noqa: C901, PLR0912, PLR0915`（复杂度豁免）** —— 官方自己承认组装逻辑复杂。

### 5.15 官方定位（三层栈 + 关键 caveat）

> "LangGraph is the graph runtime. LangChain's `create_agent` is a minimal agent harness on top of it. **Deep Agents is a more opinionated harness on top of `create_agent`** — same building blocks, but with filesystem, sub-agents, context management, and skills bundled in."

| 层 | 何时用 |
|---|---|
| **LangGraph** | 图运行时（durable execution / streaming / checkpoint / HITL）；agent loop 形状不对时 |
| **LangChain `create_agent`** | 极简 harness（工具循环 + middleware）；要轻量时 |
| **Deep Agents** | 强观点 harness（+ filesystem / subagents / context mgmt / skills）；要「开箱即用的长时程多步 agent」时 |

**层可组合**：任何 LangGraph `CompiledStateGraph` 都能作为 subagent 塞进 Deep Agent。

**关于 Manus / OpenAI Deep Research**：⚠️ **未找到**官方把自身与 OpenAI Deep Research 或 Manus 做对比的页面（`comparison.md` 只对比 Claude Agent SDK）。
README 只承认「primarily inspired by **Claude Code**」，并注明 Deep Agents 已用于生产：**OpenSWE** 与 **LangSmith Fleet**。

**关于多租户的官方口径（重要）**：官方 `comparison.md` 里 Claude Agent SDK 一栏写 "Multi-tenancy: **Build it yourself**"，Deep Agents 一栏写 "**Built-in**"。
> ⚠️ **但这句 "Built-in" 指的是 Managed Deep Agents / LangSmith Agent Server，不是 OSS SDK。**
> SDK 侧 `going-to-production.md` 写的是「Authentication and authorization comes from your **auth layer**」—— 即用户自己在 Agent Server 里写 auth handler。
> **对外表述时不能把这条说成"Deep Agents 自带多租户"。**

---

## 6. 对德勤项目的借鉴点

> 前提不变（2026-06-29）：**Hermes Agent v0.14 仍是德勤 Agent 框架唯一选择**；开源只作技术借鉴，不做产品二选一。
> 编号续 AGH 的 **E 系列** → 本篇用 **F 系列**。

| # | 借鉴点 | 落点 | 价值 |
|---|---|---|---|
| **F1** | **middleware 分层 + backend 双层可插拔，且"可替换而不 fork"** | 执行器抽象层（`executor/abstract-interface.md` + `langgraph-adapter.py`） | 我们现在的 `AgentSpec{name,use,access,command}` 是**静态结构**；Deep Agents 证明"能力 = Context + Middleware + Toolkits + Backends 组合"是可行且被大厂验证的写法。**建议执行器抽象层升版为双层** |
| **F2** | **backend 抽象（本地 FS / Store / 沙箱 / composite 目录路由）** | 德勤物理执行器 + 沙盒执行（政务/金融客户要隔离执行环境） | 与 DSH 的 **Capability Seam provider 角色同构**，但官方实现可直接读源码 |
| **F3** | **Context 自动摘要 + 工具输出落盘** | 长周期交付任务（我们的周级/季度级项目） | 与 DS Bot context steward checkpoint 同一问题域，**可以对照两套阈值算法** |
| **F4** | **HIL：approve / edit / reject 工具调用** | 内核下限缺失的 approval 接缝 | AGH 的九接缝里也有 approval；Deep Agents 给了**对话侧**的实现参考 |
| **F5** | **Skills 按需加载** | 我们的 skills 体系（`skills/` 目录） | 机制同构，可直接对比加载策略 |
| **F6** | **模型无关（任何 tool-calling 模型都行）** | 多模型工厂与热切换（我们简历里写的既有能力） | 印证"harness 不绑定模型"的架构正确性 |
| **F7** | **MIT 许可 + 文档可拷贝** | 开源组件清单 | ✅ 可直接进商业客户交付物（比 HALO / Datawhale 干净） |
| **F8** | ⚠️ **反向教训：不要把"能力都在"误当"能上生产"** | 汇报口径 | Deep Agents 治理层全空；AGH README 明说"Not yet"。**汇报时我们必须说清楚"哪层我们自建、哪层用什么"** —— 这正是我们的差异化 |
| **F9** | ⭐ **官方 THREAT_MODEL.md（39KB，9 威胁 + 7 数据分类）** | 客户安全评审基线清单 | **可直接改写成我们给政务/金融客户的安全问卷与门禁项**：T1 注入零净化 / T3 shell 无隔离 / T6 路径沙箱可绕 / T7 数据留存 / T8 远程输出注入 —— 每条都有对应缓解方向。**这是本篇最可立刻用的产物** |
| **F10** | **上下文三级漏斗阈值**（offload 20k token → summarize 85% of `max_input_tokens`，keep 10% → prompt cache） | 长周期交付任务的上下文策略 | 与 DS Bot 的 context steward checkpoint 是**同一问题域**，可做两套阈值对照；`trim_tokens_to_summarize=4000`（超出直接丢弃）这个细节对我们"保结论"原则很关键 |
| **F11** | **Harness Profile 机制**（按模型/厂商声明式打补丁：system prompt / 工具集 / middleware / 排除项） | 我们的多模型工厂 + 提示词版本化 | 比 if-else 分支干净得多；且**支持第三方插件 entry point** → 第三方可扩展但我们仍掌控 base |
| **F12** | **官方「trust the LLM」定位**（README 原文：边界要在 tool/sandbox 层强制，不要指望模型自我约束） | 架构叙事佐证 | **直接印证我们"内核零出站 + 治理外置"的架构正确性** —— 官方承认 harness 不负责边界，那边界就必须在我们这一层 |
| **F13** | **按 `.name` 就地替换的 middleware 覆盖协议** | 调度内核的插件装配 | 极简可预测；配合「required scaffolding 缺 provider 直接拒绝」就是我们"缺必失败"原则的现成范式 |
| **F14** | ⚠️ **审批逻辑的实际边界** | 审批门禁设计 | 官方 issue #5448 承认当前 HITL **缺智能审核**；Auto-mode approval **只在 CLI 内**（#6398）。→ **审批策略、角色矩阵、审批人路由必须由我们治理层自己实现，不能依赖 SDK** |
| **F15** | ⚠️ **不要深度依赖 Deep Agents 的原因** | 架构选型 | 它把租户、审计、路由、灰度、成本、沙箱**统统推给了 LangSmith 商业版**（Managed Deep Agents / Agent Server / Sandboxes）。**深度依赖 = 把德勤平台绑死在 LangSmith 商业版上**。建议**只借设计模式，不做依赖** |

---

## 7. 一句话对外表述建议

> 「Deep Agents 是 **LangChain 官方的开箱即用 Agent Harness**，跑在 LangGraph 之上，
> **MIT 许可可商用**，把规划、文件系统、子智能体、上下文管理、技能、人工审批做成
> **可插拔的 middleware + backend**，**换执行后端不用改 agent 代码**。
> 我们关注它，是因为 **MIT、可商用、模型无关、且已经被国内多租户 Agent 平台（Yuxi）生产采用**。
> 但它 **只解决执行器层** —— **调度内核、不可变策略、审计账本、产品级多租户、灰度、成本门禁、本地沙箱它一个都没有**，
> 官方甚至把这些**统统推给了 LangSmith 商业版**（Managed Deep Agents / Agent Server / Sandboxes）。
> **所以我们的结论是：借它的设计模式（middleware 覆盖协议、backend 两级协议、上下文三级漏斗、渐进式技能加载），不做它的依赖。**
> 那三层正是我们德勤方案自建并做过 24/24 用例验收的部分。」

---

## 8. 参考链接

- 主仓：`https://github.com/langchain-ai/deepagents`
- TS 版：`https://github.com/langchain-ai/deepagentsjs`
- 官方文档：`https://docs.langchain.com/oss/python/deepagents/overview`
- PyPI：`https://pypi.org/project/deepagents/`
- 终端版 Deep Agents Code：`https://docs.langchain.com/deepagents-code`
- 下游样本 Yuxi：`https://github.com/xerrors/Yuxi`（在线文档 `https://xerrors.github.io/Yuxi/`）
- 概念出处（公众号存档）：
  - 《Agent Harness 解析：智能体架构深度拆解》`https://mp.weixin.qq.com/s/6NG-do3sxesuL_FLRM-mDw`
  - 《Agent Harness 全景解析：模型不是产品，基础设施才是》`https://mp.weixin.qq.com/s/hFJ1MKhCQBnpsDKDzjwuqQ`
