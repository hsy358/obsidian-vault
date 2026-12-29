---
title: 德勤 Agent 平台借鉴清单 v1（Autoloop × Super-agent × DSH）
date: 2026-11-05
type: deliverable-note
project: 德勤 / AI-Native
status: v1 · 待评审
owner: 何大人
tags: [德勤项目, Agent平台, 借鉴清单, 架构基线, 交付治理]
related_notes:
  - 2026-11-05 - Agent Autoloop - GitHub 仓库分析.md
  - 2026-11-05 - Agent Autoloop × DeepSeek Super-agent - 异同对比.md
  - 2026-11-03 - DeepSeek Super-agent - 设计分析与德勤借鉴点.md
  - 2026-10-28 - DeepSeek Harness + DS Bot - 架构分析与德勤项目借鉴点.md
  - 2026-11-05 - Agent Autoloop 本机实跑验证记录.md
---

# 德勤 Agent 平台借鉴清单 v1

> **前提（2026-06-29 决策，不变）**：**Hermes Agent v0.14 是德勤项目 Agent 框架的唯一选择**。
> 本文所有开源项目只作**技术借鉴**，不做产品二选一。
> 目标形态一句话：**小内核 + 厚治理**。

---

## 0. 本清单的三条来源

| 来源 | 贡献什么 | 本机验证状态 |
|---|---|---|
| Agent Autoloop（KKKKhazix） | 内核纪律：确定性派活、零出站网络、厂商中立、事件溯源、跳数熔断、注入防护、工程测试法 | ✅ **已本机实跑跑通全闭环**（2026-11-05，见实跑记录） |
| DeepSeek Super-agent（dsh-superagent-prototype） | 治理层：Policy/Mandate/Ticket 领域模型、注意力经济学、observe 灰度、Router/Worker 分层 | 📄 读码分析（研究原型，未实跑） |
| DeepSeek Harness / Cordis（DSH） | 可插拔执行器：Capability Seam 三角色、Profile/Bundle 配置行打包 | 📄 读码分析 |

---

## 1. 目标架构（建议落点）

```
┌───────────────────────────────────────────────────────────┐
│ 治理层（借鉴 Super-agent）                                  │
│  Policy 版本化 · Mandate 不可变 · Ticket/Assignment · observe 灰度 │
├───────────────────────────────────────────────────────────┤
│ 内核层（借鉴 Autoloop · 小、确定性、零出站）                  │
│  收事件 → 按规则分活 → 派给 Agent → 记每一步                  │
│  事件溯源日志 · 唯一写入点+单事务 · 跳数熔断 · 指令数据分离      │
├───────────────────────────────────────────────────────────┤
│ 执行层（已定）                                             │
│  Hermes Agent v0.14 + 执行器抽象层（每种 harness 可插拔）        │
├───────────────────────────────────────────────────────────┤
│ 适配层（可插拔）                                            │
│  事件源 · Agent 适配器 · 通知通道 · CI/CD 交付                 │
└───────────────────────────────────────────────────────────┘
```

---

## 2. 内核下限清单（**这 8 条不可砍**，砍了安全评审就过不了）

| # | 基线 | 来源 | 验收方式 |
|---|---|---|---|
| 1 | **唯一写入点 + 单事务 + Outbox** | Super-agent | 所有状态变更走一个事务；外部副作用提交后才执行 |
| 2 | **授权不可变 + 规则版本化** | Super-agent | 任一轮可回答"谁在什么规则版本下批准了什么范围" |
| 3 | **指令数据分离 + 事件字段白名单** | Autoloop | 外部文本只落文件不进提示词；事件带 `cwd`/`agent`/`access` 直接拒收 |
| 4 | **跳数熔断（TTL）** | Autoloop | 层数 > 8 自动停派 + 告警；人工介入与定时复查不清零 |
| 5 | **事件溯源日志 + 一条命令查清来龙去脉** | Autoloop | `why <轮次>` 类命令输出完整链路（实测可用） |
| 6 | **核心零出站网络** | Autoloop | 内核只依赖 `node:crypto` + `node:sqlite`，零 http client |
| 7 | **厂商中立接口** | Autoloop / DSH | 内核只认 `{name, use, access, command?}`，不认 Claude/Codex/Hermes |
| 8 | **首投 observe 灰度** | Super-agent | AI 生成的规则/策略首次上线只记录不执行，人核对后放开 |

> 这 8 条是**验收基线**，不是愿望清单。每条都对应可演示的证据。

---

## 3. P0 —— 直接进 MVP（成本低、收益高）

| # | 借鉴点 | 落点 | 来源 | 备注 |
|---|---|---|---|---|
| P0-1 | **Router/Worker 分层，Router 无执行权** | 执行器抽象层之上加轻量 Dispatcher，**只认路由不认工具** | Super-agent | 结构上做不到，比 prompt 叮嘱可靠；消除"活太小不委派"的长尾 |
| P0-2 | **事件先代码过滤、后模型判断** | 事件入口做信噪比过滤（告警/工单/CI） | Super-agent | Router 决策成本实测 6.4s → 1.6s，缓存 token 省 23% |
| P0-3 | **注意力经济学作为设计原则** | 每条消息/面板元素都要能自证价值 > 它消耗的注意力；聊天回复 ≤100 字；面板只留"需要人处理" | Super-agent | 可直接写进**交付验收标准**与 UI/IM 交付规范 |
| P0-4 | **按影响停手，不按努力停手** | 做到"可评审"为止；需业务决策就停，一次只问一个结构化问题 | Super-agent | 金融/政务里"该问"比"做完"更重要 |
| P0-5 | **指令数据分离 + 字段白名单** | 内核提示词只含校验过的类型/编号/链接 | Autoloop | 客户安全评审的硬要求 |
| P0-6 | **跳数熔断** | 编排层默认参数：层数 > 8 停派并告警 | Autoloop | 防止 Agent 互相唤醒烧额度 |
| P0-7 | **配置手册写成"给 AI 读的"** | 交付物配套 SKILL.md 形态的配置指南，让实施期由 Agent 帮客户生成规则 | Autoloop | **显著降低实施成本** |
| P0-8 | **observe 首投灰度** | 客户环境上线前先只记录不执行 | Super-agent | 直接写进交付方案 |
| P0-9 | **事件合并（复用同一轮 + lane 分线）** | 同一交付物上的连续事件合并成一轮，避免多 Agent 同时改同物 | Autoloop | 实测其源码 `enqueue()` 确实复用同 rule+lane 的排队 run |
| P0-10 | **零出站网络的内核** | 核心不出网，联网能力全在适配层 | Autoloop | 便于金融/政务网络分区审查 |

---

## 4. P1 —— 改造后抄

| # | 借鉴点 | 落点 | 来源 |
|---|---|---|---|
| P1-1 | **Policy 版本化 + Mandate 不可变** | 授权底座（**已升为 P0 级要求**，见 §2-2） | Super-agent |
| P1-2 | **Ticket / Assignment 领域模型** | Ticket 自己定状态不跟随执行器；Assignment 生命周期内可多个 → 天然支持换执行器/重试 | Super-agent |
| P1-3 | **授权极简**：拒绝 Principal/Membership 实体，跨源身份映射是 prompt 文本 | 授权模型省掉一整个权限子系统 | Super-agent |
| P1-4 | **Watchdog 独立 session** | 长周期交付的停滞检测 + 自然语言诊断 | Super-agent |
| P1-5 | **工程测试方法论** | 交付验收测试方案：随机化仿真（20 万步）、强杀 1000 次、种子可复现、benchmark 达标线 | Autoloop |
| P1-6 | **Plugin/Bundle = 打包配置行而非代码** | "每个组件独立可部署 + 模块化打包"的落地形态 | DSH |
| P1-7 | **Capability Seam 三角色** | 执行器抽象层的接口定义：Service Definition / Provider / Consumer | DSH |

---

## 5. P2 —— 抄思想不抄实现

- 「**不为主体**」：主体是事件元数据，跨源身份映射是 prompt 文本
- **文档渐进式编号**（000→008，每篇只建立在前面的概念上）→ 德勤交付文档/技术方案模板
- 「**不要用它来制造产量**」→ 交付方对客户的责任话术
- 「**事件 → 派活 → 执行 → 交付 → 批奏折**」→ 对客户讲"人在环"的叙事框架
- 「**一次只问一个具体问题**」→ 交互规范

---

## 6. 明确不抄

| 不抄 | 原因 |
|---|---|
| Autoloop 的「rules.json 即全部授权」 | 无版本、无审计、无准入分级 → 金融/政务过不了安全评审 |
| Autoloop 依赖「本机已登录的 CLI Agent」 | 客户服务器上不成立，须切 API Key 模式 |
| Autoloop 的事件轮询/Webhook 具体实现 | 用我们自己的 Source 抽象 |
| Super-agent 的飞书/GitHub 双通道实现 | 客户渠道不同，**Source 抽象该抄** |
| Super-agent 的 TypeScript + DSH Bundle 技术栈 | 德勤在 Hermes v0.14 之上 |
| Super-agent 的 Router session 规模上限问题 | DeepSeek 自己也没解，等社区方案 |
| 两个项目的具体代码 | 只借鉴机制与范式 |

---

## 7. 已验证的实测数据（可用作汇报佐证）

| 数据 | 值 | 出处 |
|---|---|---|
| Autoloop 内核规模 | 1772 行 / 0 运行时依赖 / 启动 88ms / 60MB RSS | 本机 wc + `npm run benchmark` 口径 |
| Autoloop 测试:产品代码比 | **1.66 : 1**（10919 / 6587） | 本机 wc |
| Super-agent 核心:Autoloop 内核 | **7.0×**（12390 / 1772） | 本机 wc |
| Autoloop 派活延迟 p99 | 1.82 ms | 作者 benchmark |
| Super-agent Router 决策 | 1.6–6.4 s/次 | DeepSeek 消融实验 |
| Super-agent p50/p95 完成时间 | 12.4 / 15.7 分钟（单 session+subagent 为 29.5 分钟 p95） | DeepSeek 消融实验 |
| 本机实跑 | 事件→派活→ask 卡片→回答→**同会话续跑**→完成，全程审计链可查 | 2026-11-05 实跑记录 |

---

## 8. 建议的下一批动作

| 优先级 | 动作 | 产出 |
|---|---|---|
| 1 | 把 §2 的 8 条内核下限清单写进德勤 MVP 的**技术验收标准** | 验收条目表 |
| 2 | 用 Hermes v0.14 写一个 **Autoloop 风格的内核原型**（先只做"收事件→按规则分活→派活→记账"四件事，零出站） | 可运行内核 + 验收用例 |
| 3 | 补 **Policy/Mandate 治理层**最小实现（版本化 + 不可变 + observe 开关） | 治理层骨架 |
| 4 | 写交付物形态的 **SKILL.md 配置指南** | 客户实施手册 |
| 5 | 把 Autoloop 的**测试方法论**搬成交付验收测试 | 仿真/强杀/benchmark 脚本 |

---

*编制：2026-11-05。依据：Autoloop 源码实测 + Super-agent 设计文档 + DSH 文档 + 本机实跑验证。*

---

## 附：进展更新（2026-11-05 晚）

| 序号 | 动作 | 状态 |
|---|---|---|
| 1 | 8 条内核下限写进技术验收标准 | 🟡 用例已就绪（24/24 通过），**验收条目表待整理成文档** |
| 2 | Hermes 之上的内核原型 | ✅ **已完成 v0.1**（Python 3.12，零第三方依赖，约 1000 行 + 24 用例）→ 见《德勤 Agent 调度内核原型 v0.1 - 实现与验收》 |
| 3 | Policy/Mandate 治理层最小实现 | ⬜ 未开始（v0.2） |
| 4 | 交付物形态 SKILL.md 配置指南 | ⬜ 未开始 |
| 5 | Autoloop 测试方法论搬成交付验收测试 | 🟡 已落地随机仿真（500 事件 / 3.9s），**强杀测试与 benchmark 未搬** |

**内核原型开发中发现并修复的两个真实缺陷**（已回写本清单第 4 条的实现细则）：

1. **熔断必须是链级状态，不能是轮次级** —— 轮次级熔断会因 parent 链断裂而被绕过，Agent 可无限自我唤醒。
2. **合并维度（lane）与链标识（chain_key）必须正交** —— 混用会导致跳数永远停在 1，熔断形同虚设。

---

## 附二：对标更新（2026-12-04）—— T3 Code × Orca 跨 Harness 编排器

> 依据：公众号「架构师（JiaGouX）」2026-12-03《拆开 T3 Code 和 Orca：跨 Harness 多 Agent 编排器怎么设计？》，
> 已把 T3 Code commit `7eba80e43120` 与 Orca `main` 的相关源码/文档**逐行核验**，主张全部成立。
> 详见 → 《2026-12-04 - 跨 Harness 编排器设计对标（T3 Code × Orca）- 德勤内核 v0.1 缺口清单.md》

**对本清单的三处升级**（不新增条目，是把已有条目补到可实现级）：

| 本清单原条目 | 升级为 |
|---|---|
| 基线 1「唯一写入点 + 单事务 + Outbox」 | ＋「**事务管不到进程启动**」：进程启动非原子；重试需稳定执行编号；无法确认时留「待核对」而非判「没启动」 |
| 基线 7「厂商中立接口」 | ＋「**能力声明**」：可选成员 + 布尔声明（可恢复会话／运行中追加输入／回滚对话各自有条件），同名方法 ≠ 同等能力 |
| P1-4「Watchdog 独立 session」 | 从「停滞检测」升级为「**进程存活三态（alive/exited/unverifiable）+ 回收**」——「无法确认」必须是一等状态 |

**内核 v0.1 的 7 处缺口**（已定位到文件行号，P0 四项）：
写回无 attempt 级 fencing（`dispatch.py:290`）／`running` 态永不回收会楔死组限（`dispatch.py:241` + `store.py:179`）／
审批等待无独立状态／无命令级幂等／适配器无能力声明／验收未绑定具体提交／限流缺背压与可观测。

**一句话口径**：
> 2026-11-05 修掉了**熔断计数错位**（链级熔断）；本次对标确认还需修掉**执行权归属错位**（attempt 级 fencing）。
> 同一原则两面：**状态必须记住「谁还有资格更新我」，而不只是「我现在是什么」。**

---

## 附三：对标更新（2026-12-04 晚）—— CAD AI 生态与「门」式凭据隔离

> 依据：公众号「壳子AI日记」《吃透这 10 个 CAD AI skill》(2026-12-03) + `github.com/earthtojake/text-to-cad`（★28,110 / MIT）实测核验。
> 详见 → 《1-Projects/德勤/物理AI实验室/研究笔记/2026-12-04 - 10 个 CAD AI Skill 清单 + text-to-cad 多宿主中立路线与「门」式凭据隔离 - 德勤落点.md》

**新增 P0-11：「门」式凭据隔离 —— 关掉 Super-agent 遗留四问之一**

| 要素 | text-to-cad 的做法（SECURITY.md 原文实测） |
|---|---|
| 通道 | 常驻 daemon + **命名管道**（Windows 回环端口+文件 token），**只有该用户能打开** |
| 位置 | `CAD_ENGINE_DIR` → `$XDG_RUNTIME_DIR` → 用户专属临时目录 → `/tmp/cad-<uid>`；**拒绝他人拥有/可写的目录** |
| 沙箱边界 | **有意文档化**：「the boundary is your user account, not the sandbox」 |
| 凭据 | 三形态同源一 token：① token 落只你可读文件，**URL 永不携带** ② 签名链接（带过期+签名） ③ Bearer 头（经门读取） |
| 轮换 | `cad server --rotate-token` → **一次终止全部链接与会话** |
| 监听 | viewer / MCP 端点**只听 `127.0.0.1:3245`** |

> **德勤落点**：**执行器 = 一扇带身份的门；原始凭据永不进内核、永不进模型上下文。**
> 一举解决三件事：① Super-agent 遗留四问之一 ② 客户安全评审「凭证怎么管」③ 基线 6「核心零出站」的落地形态。
> ⚠️ **必须学它把沙箱边界写进文档**，否则安全评审会当漏洞看。

**新增 P0-12：执行器能力一致性测评套件**
用 `springcraft-ai/brep-conformance` 的契约（详见附二链接）：每个执行器一个 **pass-through adapter**，
**内核没有的能力一律列为 unsupported**；**adapter 自身必须有独立测试**；**套件维护者审过的 commit 才算有效**。
→ 让「厂商中立」从**接口形状中立**升级为**可测量的一致性**。

**中立路线取舍（写进方案）**：A=统一接口+能力声明（德勤现状，安全评审友好）／B=多宿主适配目录（text-to-cad 的 8 个 `.xxx-plugin/`，覆盖快但被生态牵着走）
→ **A 为主、B 为辅，并用 P0-12 的套件保证适配一致性。**

**可直接进提案的一句话**：
> **「CAD 的 AI 能力在云，交付的确定性必须在本地。」**
> ——存量工业软件的 AI（AutoCAD Smart Blocks / Markup Assist / Macro Advisor / Assistant）大量走厂商云，
> 金融/政务客户的内网部署诉求，正是本地确定性内核（如 Rust/Apache-2.0 的 solidcore）的主战场。

---

### 附三·补：CAD Agent 项目 CadAgent（2026-12-04 晚追加）

> 依据：`github.com/SSSSSia/CadAgent`（MIT / Python / ★10，2026-05-21 建仓）+ 公众号《AI Agent 开始画机械零件》(2026-09-26)，已逐文件核验。
> 详见 → 《1-Projects/德勤/物理AI实验室/研究笔记/2026-12-04 - CadAgent（FreeCAD 插件）分析 - ReAct 循环 × 快照回滚 × 分级质量门禁与德勤内核的同构与分歧.md》

**P0-11 补强（attempt 级 fencing 有了第二个独立证据）**
CadAgent 的 ReAct 循环 = 同一任务的第 1/2/N 次尝试 → **不做 attempt 级 fencing，第 1 轮迟到的修正结果会覆盖第 2 轮进展，模型收到矛盾反馈 → 循环发散**。
这不是我们想象的复杂度，是这类系统的共性。→ 缺口 A 从「理论该有」升级为「真实项目必备」。

**P0-13：回滚做成执行器契约，不是内核异常处理**
CadAgent 把撤销做成 Agent 可调用的工具 `undo_last`（描述原文：「Undo the last execute_code operation by **restoring the document snapshot**. Use when code produces incorrect geometry or causes errors.」）。
→ `AgentCapabilities` 加 `supports_rollback`；能声明支持快照回滚的执行器，才可被编排器安排「生成→校验→回滚→重试」工作流。

**P1-13：分级确定性校验器（补缺口 F）**
`core/quality.py` 结构实测：
- `QualityIssue{ code(NO_SOLID/MULTI_SOLID…), severity(fail|warn), message, suggestion }`
- `QualityReport{ passed, severity(ok|warn|fail), issues[], summary }`
- **两层设计**：纯分析层（吃 `ShapeInfo`）+ 宿主集成层（吃 FreeCAD Document，委托纯分析）→ **纯层不需要宿主即可单测**
→ 德勤 `artifacts` 表加 `severity` + `issues[]`；**warn → 记事实不动手，fail → 拒收要求人工**（分级要能驱动调度，不只是展示）。

**P1-14：交付物带 ADR（架构决策记录）**
CadAgent `adr/0001-stdlib-loop-and-translations.md` 原文标题即结论：「标准库、循环与界面文案是分开的」，并写明**「这个决定约束了下面三件事」**。
→ 德勤交付物加 `adr/000N-*.md`：**一个决定 → 约束了哪几件事**。这是「文档渐进式编号 000→008」的更严格版本。
⚠️ CadAgent 只有 1 篇，**抄形式不抄数量**。

**⚠️ 必须写进方案的路线分歧**
CadAgent 用 `capture_view`（截图 + 视觉模型判断几何对不对）；AgentSCAD 明确「**由确定性代码校验，而不是问模型看起来对不对**」。
→ **德勤立场**：内核**不做任何模型判断**，模型只能提供输入、不能出具结论；
确定性校验器分级（ok/warn/fail）出具。客户会问「凭什么 AI 说通过就算通过」，方案必须能正面回答。

**与德勤内核 v0.1 的同构（可直接引用）**
CadAgent ADR 0001「跑在 FreeCAD 自带 Python → HTTP 用 urllib 不假设能装 requests；**AgentLoop 不碰界面 → 没有 Qt 也能跑 pytest**」
≈ 德勤「Python 3.12 仅标准库零第三方依赖 + 内核不感知具体执行器 + 24 用例可无 GUI 跑完」。

---

### 附四：Forma（Rust 无头 3D 引擎）补强（2026-12-06 追加）

> 依据：`github.com/wrong-nebula/forma`（**GPL-3.0-or-later** / Rust / ★9,936 / 2026-12-02 建仓）+ 公众号《仅仅 1.7 MB，狂揽 8.2K Star》(2026-12-05)，已逐文件核验（README / LICENSE / Cargo.toml / architecture.md / why-forma.md / goal-planner README）。
> 详见 → 《1-Projects/德勤/物理AI实验室/研究笔记/2026-12-06 - Forma - Rust 无头 3D 引擎（1.7MB）与德勤执行器契约 能力声明 产物 receipt 的落点.md》

**P0-15：attempt fencing 的服务端侧三件套（补缺口 A + D）**
Forma 的 goal planner 给出比我们自己设计的更完整的一组：
1. **服务端 revision 比对拒绝陈旧写回**（客户端须带 `revision`，不一致就拒）→ 缺口 A 的服务端等价物（比 attempt id 更轻）
2. **失败原子丢弃**（staged outputs / definitions / cache updates 全部回退）→ 失败不留半成品
3. **产物 SHA-256 receipt**（`ran` + 绝对路径 + 摘要）→ 缺口 F `artifacts` 表字段来源

> ⚠️ **三者必须一起上**：单独 CAS 不够（仍留半成品）；单独回滚不够（仍会被陈旧写回覆盖）。

**P0-16：能力声明从「布尔堆」升级为「类型化产物契约」（补缺口 E）**
Forma 的 `kind` / `requires`：producer 声明 `kind: "cad"`，consumer 声明 `requires: {"source":"cad"}` → 编排器自动匹配。
→ 德勤 `AgentCapabilities` 改为：`produces: [...]` + `consumes: [...]` + `rollback: <粒度/边界>`。
→ 布尔只能答「能不能」，类型化能答「能不能接上我的产物」；布尔也表达不了「能回滚但只能回滚到上一次快照」。

**P1-15：执行器必须提供语义寻址（通用原则，对所有执行器成立）**
Forma 用 `vertical` / `top_rim` / `outer_rim` 取代整数顶点索引。
> **凡是让模型「按编号/按顺序/按路径」操作的东西，迟早会因上游变化而指向错误对象。**
> 执行器契约必须提供 by-role / by-relation / by-predicate 寻址。对 Excel 单元格、CAD 面、流程节点、代码符号一律适用。

**P1-16：校验器「通过时 0 token」（成本硬规则）**
Forma 的 `lint` / `--critique` / `inspect({lint:true})` 是**零 ML 权重**的确定性工艺检查（装配体接触图 INTERSECTING/CONTACT/NEAR_GAP/DISJOINT），**干净构建额外发 0 个 token**。
→ 接上 CadAgent 的 `QualityIssue{severity}` 形态：成功路径不吐详情，失败路径给结构化 issue。**99% 的调用是通过，通过路径不该烧上下文。**

**P1-17：回滚做成执行器契约的第二个证据（且更优）**
CadAgent = 文档级快照 + 模型主动调 `undo_last`；Forma = **O(1) Arc 指针快照 + 失败自动回滚**（部件级，不需要模型记得调）。
→ 口径升级：回滚成本要 O(1)、粒度要部件级、失败要自动触发。
⚠️ 但要记下取舍：**Forma 回滚的是几何，不是已花的 token** → 德勤若要管成本，回滚契约要再叠一层成本账。

**P1-18：权限档由宿主在启动时固定（升为硬约束）**
Cua（`standard`/`bounded`/`unrestricted`）+ Forma（CLI `allow_fs_import=true` / `max_statements=4096` vs `forma-server` `false` / `1024` / 16 MiB / 15s 超时 / `catch_unwind`）——**两个独立项目连续出现同一模式**。
→ 德勤：执行器内核不自带安全策略，**安全档由宿主在启动时钉死**，且档位差异是显式契约，不是隐含默认值。

**P1-19：任何有副作用的编排动作必须支持 `plan_only` 预演**
Forma 的 `plan_only: true`：不碰状态、不改 revision，只回答「这个目标能否满足、要跑哪几个生产者」。

**⭐ 第三次印证「内核不做模型判断」**
Forma 全程零模型判断（几何不变量 + 零 ML lint + 确定性 features 抽取）→ 与 AgentSCAD、CadAgent 分歧线同一阵营。
→ 德勤立场：**内核不做任何模型判断，模型只能提供输入、不能出具结论**。已有 3 个独立项目佐证，可正面回答客户「凭什么 AI 说通过就算通过」。

**⚠️ 许可红线（新增）**
Forma 主仓 = **GPL-3.0-or-later**（copyleft）→ 🟡 黄灯：**只作独立进程调用**，不链接进闭源内核、不改造后闭源分发。同门 `hullyeah`/`caulker`（MIT-or-Apache 双许可）、`jolteon`/`bonedry`（MIT）为绿灯。
→ **选型纪律新增一条：同一作者/同一技术栈的多个仓库，许可可以完全不同 → 必须逐仓库查，不能按作者打包判断。**
（已同步进《6-System/standards/2026-12-04 - 开源许可红线查表》）

**⚠️ 汇报口径（不能说的话）**
不能说「Forma 是 solidcore 的替代」——Forma 是**多面体网格**内核，`.step` 是 faceted 平面面实体，**明确无解析圆柱/NURBS**，精度上限低于 B-rep。
要说：「Forma 用网格精度换来了对 Agent 的确定性；我们在 B-rep 路线上**独立实现同样的一组契约能力**（语义选择器 / 事务快照 / 严格不变量 / 小表面预算 / 独立进程部署），而不是换几何内核。」

---

### 附五：Pascal Editor —— 「让软件对 AI 友好」的可执行规范（2026-12-06 追加）

> 依据：`github.com/pascalorg/editor`（**MIT** / TypeScript / ★26,016 / 建仓 2025-10-16）+ 小红书《2.6 万 Star！AI 原生建筑设计软件来了》(2026-12-06, NOTE YANG)，已逐文件核验（README / DECISIONS.md / skills/*/SKILL.md / VALIDATION.md / packages/mcp 源码 / npm registry）。
> 详见 → 《1-Projects/德勤/物理AI实验室/研究笔记/2026-12-06 - Pascal Editor - AI 原生建筑设计软件与德勤执行器契约落点.md》

**P0-20：能力声明从「布尔堆」升级为「逐操作三元注解 + 书面理由」（补缺口 E，第三例且最完整）**
Pascal 对 **106 个 MCP 工具逐个标注** `readOnlyHint` / `destructiveHint` / `openWorldHint`，且**每条注解都要写非空理由**（`plugin-evals/tool-annotation-justifications.json`，61 KB，有 live `tools/list` 回归测试守住）。
实测分布：破坏性写 41 / 增量写 31 / 只读 27 / 破坏性+触达外部 3 / 只读+触达外部 2 / 写+触达外部 2。
→ **德勤 `AgentCapabilities` 改为逐操作的三元注解 + 理由字段**；⚠️ **用 MCP 标准字段名**（否则接 MCP 生态要翻译）。
→ 关键内核硬约束（原文）：「the host still decides what it offers, but **never lets a key exceed its classes**」→ **凭据能力 ⊆ 操作类别要求**。
→ 这比 Cua/Forma 的**进程级**档位精确一个数量级：一个执行器可同时暴露「只读 + 一个 write + 一个 act」，宿主只放行前两类。

**P0-21：架构不变量写成四段式，且 `Enforced` 必须填真实检查入口**
Pascal `DECISIONS.md` 30 条，格式固定：**决定 · Why · Enforced（真实 lint 规则 / 测试文件 / CI 脚本） · Revisit（何时可重开）**。
→ **德勤内核 v0.1 交付物应新增一份同款 `DECISIONS.md`**。
→ **德勤最缺的是 `Enforced`**：我们「24 用例无 GUI 可跑」「仅标准库」等约束目前只在文档里，没有机器强制。
→ 纪律：**填不出 Enforced 的条目，要么补强制，要么降级为「约定」而不是「不变量」**。
→ Pascal 自己敢写 `Revisit: never`（E-001 依赖箭头 / E-003 旧场景永远能加载）→ 德勤的结论也该分层：哪些永不重开、哪些允许重开。

**P0-22：验收链加两条硬规则（补缺口 F，第三例）**
1. **成功判定必须由独立校验器出具**，不能由写操作自己的返回码出具（原文：「An HTTP success, a tool response with `isError: false`, or a non-empty scene ID **does not by itself prove the requested result**」）。→ 德勤 `artifacts.verified_by` **必须 ≠ 产出者**。
2. **不支持的能力必须返回结构化 `not_implemented`**，不许静默降级、不许声称产物存在（原文点名 `export_glb` 在开源 headless MCP server 里就是 `not_implemented`）→ 德勤能力声明加 `implemented` / `status`。
3. **未解决的问题要么修掉，要么明说**（"state them plainly"）→ `unconfirmed` 清单升为**必填字段**。
4. 附带一条：**渲染图只是给人看的，尺寸和数量必须从确定性工具取**（原文：「`view_scene` returns **a picture, not measures**」）→ 同一族问题的另一个方向：防 Agent 拿截图当数据。

**P1-20：CLI 优先 / MCP 分层（不默认所有 Agent 都走 MCP）**
原文 E-028：**仓库里的编码 Agent → CLI + 随包文档 + 类型化调用**（它已有 shell 和文件，工具 schema 成本为 0）；**受治理的 Agent → MCP + scoped key + 无状态 + 句柄**；**冷门操作 → tool search**；两种表面的结果复用同一份 JSON，**一份 skill 服务两个表面**。
→ 与 solidworks（66 工具 → 只露 3 个检索入口）、Forma（4 工具 723 token）同族解法，但 **Pascal 是唯一把「CLI 优先」说清并统一两种表面的**。
→ 附带 E-029：**一个操作定义 → TS 调用 / CLI / MCP / HTTP+OpenAPI / 文档页 五表面自动生成**，杜绝漂移。

**P1-21：副本上算 + 记录与运行时分层（补德勤 Physical AI）**
- **E-018**：Agent 操作可在**脱离编辑器的场景副本**上计算，结果一致；`effectIds` 让**重算产生同样的 id**；`queryNodes` 精确记录依赖；补丁**只经 `applyPatchWithDependencies` 检查后**才进 live scene。
  → **attempt fencing 的第四种实现**（不是比 attempt_id，而是「先隔离算 → 过依赖检查 → 才落 live」）；→ 确定性重放（缺口 F 的 receipt 多了绑定对象）。
- **E-020（提案，未批准）**：**文档是权威记录，运行时世界是编译后即弃的派生物**；仿真中机器人发现门太窄 → **只回写陈述（statement），不改门**；**机器人位姿/遥测永不进场景 JSON**。
  → ⭐ **这条直接解决德勤 Physical AI 的老争议**：「仿真跑出来的中间态要不要进项目档案」→ **不进，只回写可举证陈述**。与 HALO「训练数据不进交付物」、DSH context steward 同族。

**P1-22：交付物报告加「这不能证明什么」段（⭐ 最易学、马上能用）**
Pascal `skills/VALIDATION.md` 每个 bundle 一节，固定写法：① 候选/已发布/未做三种状态用不同动词 ② 实际跑了哪些检查（命令 + 断言数）③ **每条结论后跟一句「这不能证明什么」**（"…do not establish submission, review, approval, or listing…; external installation; a new native task cohort; adoption; or retention."）④ 发布物带精确 commit sha + 文件 SHA-256 ⑤ **「包安装 / 任务完成 / 上架是三件不同的事」**。
→ 德勤交付说明现在容易滑向「做了 X，效果是 Y」；**主动划定边界比被追问才划界更可信**，客户安全评审尤其如此。
→ 附带：skill metadata 加 `source-reviewed`（来源审查日期）+ `native-host-validation`（本机验证程度，如 `package-checks-only`）两字段，**每份 skill 自己声明验证到哪一步**。

**P1-23：插件自带 Agent 工具，契约与授权分离（补缺口 E）**
原文 E-016：插件的工具契约（zod only、**随插件版本**）与纯操作分开导出，**一个契约服务两个表面**；**「Contract annotations are hints: the host decides which tools are offered, to whom, and with what authority」**。
→ **能力声明 ≠ 授权**，两者分离——正好治我们「布尔能力堆 vs 权限档」混在一起的病。
→ 附「契约层不许依赖实现」（`contracts-purity.test.ts` 强制）→ 德勤执行器接口定义照此。

**⭐ 第四次印证「内核不做模型判断」**
`verify_scene`（schema 有效性 + 场景实际问题）由确定性代码出具；渲染图明确「不是测量值」；`view_scene` 只给图、尺寸数量必须走工具。→ 与 AgentSCAD / CadAgent 分歧线 / Forma / Pascal 同阵营。

**⚠️ 许可（已进红线表）**
`pascalorg/editor` = **MIT ✅**；`kruschdev/pascal-plugin-furnishings` = **MIT ✅**（但作者 ≠ 主仓作者，是两个主体，依赖前分开评估）；`kruschdev/pascal-mep-kernel` = MIT ✅。
⚠️ **新增红线口径：「仓库许可 ≠ 发布渠道条款」**——主仓是 MIT，但它的 skills 发到 ClawHub 要接受 **MIT-0** 发布条款（README 原文：「Not published; waiting on an authorized publisher accepting the MIT-0 terms」）→ **MIT ≠ MIT-0**，用 ClawHub / OpenClaw / npm 分发时条款要单独看。

**⚠️ 汇报口径（不能说的话）**
- 不能说「Pascal 的 E-019~E-027 是已有能力」——原文明确标 **"awaiting owner approval" / "proposed default"**，是提案。
- 不能说「已装上 OpenClaw skill」——**skills 尚未在 ClawHub / OpenClaw 发布**（等授权发布者接受 MIT-0 条款），本机 `openclaw skills install @pascalorg/pascal-3d` 目前装不了。
- 帖子数字纠正：Furnishings 最新是 **v0.3.0**（帖子写 v0.2.0）；「86 个模型」README 是 86 但**仓库 description 写 83**（官方自己不一致，用 README 口径并注明）。
