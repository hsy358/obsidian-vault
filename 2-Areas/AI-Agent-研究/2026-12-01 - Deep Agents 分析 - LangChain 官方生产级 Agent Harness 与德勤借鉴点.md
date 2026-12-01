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
| PyPI | `deepagents` **0.7.43**，`requires_python >=3.11,<4.0` | PyPI JSON API |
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

`/root/vault/2-Areas/AI-Agent-研究/2026-07-09 - Yuxi - Deep Research.md`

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
| 补 | **多租户隔离** | ❌ 无（**Yuxi 补了这一层**） | ❌ |
| 补 | **审计事件账本** | ❌ 无（**AGH 补了这一层**） | ❌ |
| 补 | **事件驱动调度** | ❌ 无（**Super-agent 补了这一层**） | ❌ |

> 📌 **这张表就是本次调研的核心结论**：
> **Deep Agents 把"执行器"这一层做得很完整，但治理层、内核层、多租户层全是空的。**
> 而这三层恰好是 **AGH / DSH Super-agent / Yuxi** 各自占的位置。
> → **四个项目不是竞品，是互补的四层拼图。** 这也解释了为什么 AGH 会把 Super-agent 移植成自己的插件。

---

## 5. Deep Agents 内部机制（源码级）

> ⏳ 本节待补（子代理深挖中）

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

---

## 7. 一句话对外表述建议

> 「Deep Agents 是 **LangChain 官方的开箱即用 Agent Harness**，跑在 LangGraph 之上，
> **MIT 许可可商用**，把规划、文件系统、子智能体、上下文管理、技能、人工审批做成
> **可插拔的 middleware + backend**，**换执行后端不用改 agent 代码**。
> 我们关注它，是因为 **MIT、可商用、模型无关、且已经被国内多租户 Agent 平台（Yuxi）生产采用**。
> 但它 **只解决执行器层** —— **调度内核、授权不可变、审计账本、多租户隔离它一个都没有**，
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
