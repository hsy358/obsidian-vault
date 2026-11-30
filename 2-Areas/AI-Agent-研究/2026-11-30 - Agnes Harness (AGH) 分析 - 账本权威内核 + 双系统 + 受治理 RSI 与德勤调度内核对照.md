---
title: Agnes Harness (AGH) 分析 —— 账本权威内核 + 双系统 + 受治理 RSI，与德勤调度内核逐条对照
date: 2026-11-30
type: research-note
subject: github.com/AgnesAI-Labs/agnes-harness（Apache-2.0 / TypeScript+Node 24 / 2026-09-22 建仓，⭐3491）+ Agnes-Harness-Technical-Report-Nov-2026
tags: [Agent-Harness, 内核, Ledger, 双系统, DecisionModel, TTT, RSI, 插件化, FDE, 企业交付, 授权不可变, 事件溯源, 厂商中立, Apache-2.0, 德勤项目, 执行器抽象层]
related_notes:
  - 2026-11-05 - 德勤 Agent 平台借鉴清单 v1（Autoloop×Super-agent×DSH）.md
  - 2026-11-05 - JevAgentHarness 分析 - 决策模型与LLM共享控制权.md
  - 2026-11-22 - LobeHub × DeepSeek Harness（super-agent）- 组织级 Agent 路线对比与德勤借鉴点.md
  - 2026-11-30 - Robot Harnesses 29 项盘点 - 具身智能 Harness 格局与德勤执行器抽象层借鉴.md
  - ../../1-Projects/德勤/AI-Native/kernel/README.md
  - ../公众号文章/2026-11-25 - Agnes推出开源Agent神器Agnes Harness：专为FDE工程化交付而生.md
---

# Agnes Harness (AGH) 分析（2026-11-30）

> **一句话**：AGH 是一个 **Apache-2.0** 的企业级 Agent Harness，它的内核形态和我们 2026-11-05 定的
> 「**小内核 + 厚治理**」**几乎逐条同构** —— 单一写入点的 append-only 账本、哈希链、不可变授权、
> 九个 fail-closed 接缝、厂商中立的插件架构。更关键的是：**它的 Superagent 插件就是 DeepSeek
> `dsh-superagent-prototype` 的移植版**（MIT），它的 Jev loop 就是 `parkavenue9639/jevloop` 的移植版
> （Apache-2.0）—— 也就是说，**我们要借鉴的 Super-agent 和 Jev，现在有了一个可商用、可落地的工程化宿主**。
> ⚠️ 但它有三条硬伤：**普通后端插件是"可信进程内代码"（不是沙箱）**、**Windows 无 L1 命令沙箱且网络隔离不可用**、
> **MHS 设备接入仍在"接入中"**。

---

## 0. 事实核实

| 项 | 核实结果 |
|---|---|
| 仓库 | `github.com/AgnesAI-Labs/agnes-harness` ✅（⭐**3491** / fork 359，2026-09-22 建仓，2026-11-30 最后推送） |
| 许可 | **Apache-2.0**（`LICENSE`），第三方例外见 `NOTICE`：Cordis/Cosmokit（MIT）、部分 DeepSeek 代码（MIT）、Nous Computer Use（MIT）、**Superagent ← dsh-superagent-prototype（MIT）**、**loop-jev ← parkavenue9639/jevloop（Apache-2.0）** ✅ **可商用** |
| 状态 | **developer preview (pre-alpha)** —— README 明写「**Not a hosted service**」「**Not finished**」「Can I use AGH in production? **Not yet**」；无公开 npm 包、无安装器、无升级承诺 |
| 技术栈 | TypeScript / Node **24.10+** / pnpm 10.34.5 / mise / Cordis 插件架构（源自 Shigma）；**70 个 workspace 包 / 六层分层 / 46 个边界检查套件 / 2367 个自动化测试文件** |
| 决策模型 | **Agnes Sys1 1.0**（自研，基座 **Qwen3.5-9B**，32 层，hidden 4096，8×(3 Gated DeltaNet + 1 full-attention)）→ 报告口径 **AA Composite Index 71.2**；另可选 **TypeSafe Jev**（`typesafe-systemone` 适配器，非对话模型，payload-only） |
| 技术报告 | `AgnesAI-Labs/Agnes-Harness-Technical-Report-Nov-2026`（21 页 PDF + 图文版 REPORT.md）、`AgnesAI-Labs/Agnes-Sys1-1.0-Technical-Report`（5 页 PDF）—— **两个报告仓都无 LICENSE**（GitHub API `license: null`） |
| 公开榜 | **ALE（Agents' Last Exam）**：AGH + Agnes 2.5 Pro Beta = **21.7% overall pass rate / 42.7 overall score**（31.3% near-term、23.6% full-spectrum、50.2% ALE-CLI pass） |
| 官方定位 | README 首图注：**「LLM is the brain. Agnes Sys1 is the cerebellum. Harness is the memory. MHS is the body.」** |
| 来源 | 公众号「AI寒武纪」2026-11-25 17:00（《Agnes推出开源Agent神器Agnes Harness：专为FDE工程化交付而生》），文末给出两个技术报告链接 |

---

## 1. 核心架构：为什么它是「内核权威」而不是「模型权威」

AGH 技术报告的标题就是定位：**「A Ledger-Authoritative, Dual-System & Self-Improving Runtime for Production Agents」**。

### 1.1 账本权威（Ledger-Authoritative）

| 机制 | 做法 |
|---|---|
| **唯一写入点** | 单写入者 SQLite 事件账本，**RFC 8785 JSON Canonicalization + SHA-256 哈希链**，按 `(session_key, seq)` 定位 |
| **不可重放的一次性许可** | one-shot、**WeakMap 认证**的执行许可，绑定 durable effect 与 intent 序号；**模糊的不可重放副作用结算为 `TOOL_OUTCOME_UNKNOWN`，进入人工对账流程，绝不静默重试** |
| **九个强制接缝** | approval / principals / billing / checkpoint / artifacts / verifier / repair / sandbox / platform —— **缺 provider 直接 `E_SEAM_MISSING` 拒绝启动，不静默跳过** |
| **状态归属三分法** | **Authority**（唯一真相，只由其 owner 端口改）/ **Projection**（可丢弃重建）/ **Cache**（加速用，绝不单独回答安全问题）/ **Observation**（实际在跑的东西，不覆盖期望态）/ **Pin**（会话级固定选择，变更 = 显式迁移） |
| **证据链** | `fact-chain`：读 recorded facts 而非 agent 的自述；**"External completion — Unknown without a real external receipt; a model's claim is insufficient"**；缺失一律显式标为 gap，不编造链接 |

### 1.2 双系统（Dual-System）

```
observe → Jev/Sys1 decide ────→ guard → execute → ledger → repeat
              ├─ needs language → LLM author ────┘
              └─ low confidence → LLM review ─────┘
```
- **快路径**：决策模型只回答"下一步干什么/用哪个工具/填什么参数/是否收尾"；**低置信度、重复动作、错误、超时一律交回 LLM**。
- **两条路都过同一套 kernel 与硬件安全闸门**。
- 报告给的量级（**均为 sealed simulation，不是现场指标**）：决策模型步进延迟 **0.53s vs LLM 7.6s（≈14.3×）**；单次决策成本 **$0.000091 vs $0.00247（≈27.1×）**；在线 LLM prompt-cache 命中率 ≈**83%**；Mars Base 决策序列 **18/18**（给全量工具规格）/ 13–14/18（给简略描述）→ **工具规格声明本身就是变量**。

### 1.3 受治理的 RSI（这是全篇最有价值的一块）

**两层分离**：
- **会话级精炼**：session 内沉淀短经验条目（entries），后续轮次作为 notes 回注。
- **跨任务离线进化**：产出**版本化的 Playbook**。

**关键红线（数据-only）**：Playbook 只改 **prompt / workflow / fact rules / 决策阈值** 这类**策略数据**；
**绝不修改模型权重、可执行代码、硬件安全保护、grader、预算、发布闸门**。

**发布闸门（这一套比 Robot Harnesses 那批自我改进系统严谨得多）**：
```
隔离 twin-world 仿真（Train / Eval / Sealed 三分）
  → 人工签字
  → 200 任务现场 probation（试用观察期）
  → 统计显著后自动回滚策略
```
报告的四个闭环仿真例：行李房 9/9（三次独立复跑）、机械臂单故障 10/10、多故障 10/10、入库收货 9/9（四次准时）；三项有耗时对比的任务**耗时下降 44%–75%**。
⚠️ 报告自己声明：**这些是定向仿真可重复性结果，不主张零样本跨场景泛化，也不主张现场物理环境改善**。

---

## 2. ⭐ 与我们德勤内核原型逐条对照（这是本篇最该抄的部分）

我们 2026-11-05 的内核原型 v0.1 有 **8 条内核下限**（`1-Projects/德勤/AI-Native/kernel/README.md`）。逐条对照 AGH：

| # | 我们的内核下限 | AGH 的对应实现 | 我们的差距 / 可抄之处 |
|---|---|---|---|
| 1 | **唯一写入点 + 单事务** | 单写入者 SQLite 账本 + JCS 规范化 + SHA-256 哈希链；**冷开链断裂即 `E_LEDGER_INTEGRITY` 拒开**，后台全前缀哈希持续校验并"封存"可疑会话 | ⬆️ **我们只是"单事务"，他们做到了"链完整性可验证 + 断链即拒开"** —— 我们该补 `digest chain` 与 integrity 校验 |
| 2 | **授权不可变 + 规则版本化** | 决策绑定到**不可变 subject + decision handle**，记录答案与消费；**人类决策只有一个 durable authority（`decision/state`）**；批准有四级作用域（一次性 / 本会话 / 持久授权 / 拒绝），**过期、断连、并发客户端时以服务端存的决策为准** | ⬆️ 我们的 rules 版本化是"文件 sha256"；他们做到了**"决策不可变 + 一次性消费 + 作用域分级 + 服务端权威"** —— 可作内核下限第 2 条的加固版 |
| 3 | **指令数据分离 + 字段白名单** | 事件规范化 + 白名单；`TOOL_OUTCOME_UNKNOWN` / `TOOL_NOT_STARTED` 等**结算码**由内核产生并对模型命名 | ✅ 方向一致，我们可直接沿用命名风格（结算码 + 对模型可见） |
| 4 | **跳数熔断（MAX_HOPS=8，链级）** | 内核有 budget / approval / stop 闸门；**Core 只允许一次额外 review 轮**（`RepairSeam` 补一轮）；决策模型有独立预算 | ⚠️ 我们踩过"熔断必须链级"的坑；他们用**预算 + 单轮上限**实现同类约束，可作交叉验证 |
| 5 | **事件溯源 + `why` 命令** | `events` 表 = 唯一权威，其余全是投影；`fact-chain` 面板 + `why` 式证据视图；**"模型自述不算证据，缺外部回执就是 Unknown"** | ⬆️ **我们的 `why` 只是查链，他们是"证据可审计 + 缺口显式化"** —— 缺口显式化这条我们没做 |
| 6 | **核心零出站网络** | ❌ **不成立**：AGH 是"模型驱动运行时"，核心当然要调模型；出站隔离只做在**命令沙箱层**（且仅 macOS/Linux 部分路径，**Windows 无 L1 沙箱、网络隔离不可用**） | ⚠️ 这条我们**更严**。但他们给出了**可行的折中**：内核零出站 → 通过 side model 调用 / 审批闸门实现；**对我们的启示是"零出站"应落在内核包，与运行时出站分离"** |
| 7 | **厂商中立接口** | **Cordis 插件架构**：`ctx.providers.register` + `providers.<kind>: { provider }` 绑定；**一个 kind 只能一种供给方式、一种选择方式**；模型适配器、loop、tool、panel、hook 都是插件 | ⬆️ 我们是 `AgentSpec{name,use,access,command}` 静态结构；**他们把"厂商中立"做成了运行时可替换的 provider 注册表**，且**缺 provider 直接拒开**（fail-closed）—— 这是我们的执行器抽象层最值得抄的一处 |
| 8 | **首投 observe 灰度** | 内核默认 `observe` 式只读证据链；**RSI 发布必须人工签字 + 200 任务 probation + 统计自动回滚**；热更新下**在跑会话保留 pin（不换代码），新会话才绑新代码** | ⬆️ 我们的 `rule.mode ∈ {observe,dry,execute}` 是三级开关；**他们做成了"灰度 = 发布闸门 + probation + 自动回滚"的制度**，且"在跑任务不被打断"这一点我们完全没考虑 |
| 补 | — | **会话级 pin（代码固定）+ 独立 live 资源（MCP 定义 / Skills）** —— 升级不打断在途工作 | 🆕 **对我们执行器抽象层是新维度**："换 harness 不等于换在途任务的后端" |
| 补 | — | **插件安装前展示 version / source / integrity digest / capabilities / license**；**普通插件是"可信进程内代码"（不隔离任意 Node 代码）** | 🆕 供应链治理动作可直接抄（digest + capability + license 三件套） |
| 补 | — | **九接缝 fail-closed**（`E_SEAM_MISSING`） | 🆕 我们只有"缺失必失败"的隐含约定，可以照此显式化 |

**结论**：我们的内核原型**方向完全正确、边界定义比 AGH 更严（零出站）**，但 AGH 在**"完整性可验证""决策作用域分级""缺口显式化""热更新不打断""发布闸门制度化"**这五处比我们成熟。我们不需要重写，需要在这五处**对齐或借鉴**。

---

## 3. ⭐⭐ 三个"我们早就在关注的东西"在这里汇合了

### 3.1 Superagent —— **AGH 的 `packages/superagent` 就是 DeepSeek `dsh-superagent-prototype` 的移植版**

`NOTICE` 原文：*"Superagent in packages/superagent: ported from dsh-superagent-prototype
(https://github.com/deepseek-ai/dsh-superagent-prototype, commit 8c32a9dc...)"*，**MIT**。
上游 `deepseek-ai/dsh-superagent-prototype` ⭐**24,856** / fork 3,143。

它的形态：**监听一个 GitHub 仓库（可选飞书群）→ 按策略评估请求 → 把被授权的请求变成工单 → 每个工单交给自己的会话**（会话在工单目录工作、推自己的分支、开 PR；对外说话的是主会话）。
部署安全做得比一般 demo 狠：**专用系统用户**、**只对该仓有写权限的专用 GitHub 账号**、**默认分支开启分支保护（必须 PR + 有人批准、禁 force push）**、**智能体从不自己合并**、**Superagent 专用 AGH home 与日常 home 分离**。

> 🎯 **对德勤的直接意义**：我们 2026-11-05 的借鉴清单 v1 是「Autoloop × Super-agent × DSH」。
> 现在 **Super-agent 已经有一个 MIT、Apache-2.0 宿主、可直接跑**（AGH 官方插件，默认安装启用）。
> 我们的"收事件 → 按规则分活 → 派活 → 记每一步"内核原型，**正好可以以 AGH 的 Superagent 为对照实现做逐条差异分析**。

### 3.2 Jev —— **我们本机已经在用 Jev，AGH 也把它做成了可选 loop**

- 我们：`/root/.openclaw/workspace/skills/jev-filter/`（`jev_filter.py` / `jev_heartbeat.py` / `jev_cron_decide.py` / `jev_auto_route.py` / `jev_model_router.py` / `jev_url_router.py`，走 `typesafe-sdk`，Prompt 过滤 + Cron 优先级 + Heartbeat 智能化 + AgentRouter advisory + M2.7/M3 模型路由）。
- AGH：`packages/loop-jev`（`agnes.jev@0.1.0`，**移植自 `parkavenue9639/jevloop`**，Apache-2.0）—— 每一步问 Jev"下一步干什么/用哪个工具/参数怎么填/是否收尾"，**Jev 自信就直接跑工具，不发对话模型请求**；对话模型只负责**写参数 / 不确定时复核 / 写最终回复**三件事。`compact` / `run_code` 只留给默认 loop，`tool_search` / `tool_describe` 留给对话模型。
- ⚠️ 但 AGH 主仓 README 明确说：**"Jev remains an exploratory structured-decision integration, without an installed Jev adapter."**（架构文档口径）—— 也就是**官方默认路线是 Sys1，Jev 是可选/探索性接入**。

> 🎯 **这条最微妙**：我们 2026-11-05 的《JevAgentHarness 分析》判断是「决策模型 + LLM 共享控制权，阈值需 Wilson 下界拟合」。
> **AGH 用一个可商用的 Apache-2.0 宿主把这条路走通了**（Jev loop / Sys1 双系统 / 决策模型只做结构化判断）。
> **可以拿我们的 jev-filter 本机实测数据，跟 AGH 的 Jev loop 做一次能力/成本对照** —— 这是能立刻做的动作。

### 3.3 FDE —— 这正是我们的交付形态

AGH 全文围绕 **FDE（Frontier Deployed Engineer）** 展开："*把差异放进插件，让 harness 跑和记录，把验证过的能力带到下一次交付*"。
它的四个官方插件正好对应我们关心的四件事：**browser / judgment / jev-loop / superagent**（外加 skill-helper、mcp-helper、document-reader）。

**公众号作者自己跑了一遍真实 FDE 场景**（退款助手），结论很有价值：
- 客户 A：30 笔订单 + 一份规则（7 天窗口、VIP 15 天、定制商品不退、>500 元要审批、重复申请拒绝），每份数据埋 **16 个边界情况**（恰好第 7 天、实付恰好 500、标价 600 实付 450 …），带标准答案、脚本逐单打分。
- 三步法：**① 不做准备直接跑 → ② 让 Agent 把方法沉淀成插件，我审阅后发布 → ③ 用同一个插件跑客户 B**。
- **第 3 步失败**：插件**没有可配置的规则文件或参数**，强行套客户 B 只会错。作者结论：「**经验复用之前要做适配和核验**；一个客户的完整方案不能原样复制给另一个客户」。
- ⚠️ 这条与 AGH 官方口径一致：插件升级前要看 **version / source / integrity digest / capabilities / license**，且 **"Experience must be adapted and verified before reuse"**。

---

## 4. ⚠️ 三条硬伤（写进方案前必须知道）

1. **插件不是沙箱**。README 与 `docs/reference/limitations.md` 双双明写：*"Ordinary backend plugins run as trusted in-process code"*、*"Not a sandbox for arbitrary plugin code"*、*"ordinary plugin JavaScript is not isolated"*。**审批与命令沙箱只作用于受支持的执行路径**。→ 政务/金融客户若要求"插件不可信"，AGH 原样交付不满足。
2. **Windows 无 L1 命令沙箱、网络隔离不可用**；文件写入只受"受限 token + 低完整性 + NTFS ACL"的**部分**限制，**读与网络不受限**。macOS/Linux 有维护中的门禁，但**没有 pixel gate（截图只算证据）**。→ **我们的部署叙事必须锚定 Linux**。
3. **MHS 设备接入"正在进行中"**。AGH 的 MHS 是**它自己的开放设备协议**（设备连 AgnesHub，登记状态/工具/数据源，再接受调用），配 **MOS（Model Observation Standard）**推送观测。**它明确说"不是认证过的设备驱动"，且设备控制器保留实时控制与物理安全责任**。
   ⚠️ **注意别和 Anthropic 的 Model Hardware Standard 混淆** —— 同名不同物：Anthropic 那个是 **Anthropic 控制、未开源**的官方标准；AGH 这个是 **自己另起炉灶的开放协议**（README 明写 "MHS is AGH's own device protocol, independent of MCP"）。

---

## 5. 对德勤的借鉴点

> 前提不变（2026-06-29 决策）：**Hermes Agent v0.14 是德勤 Agent 框架唯一选择**；开源项目只作技术借鉴，不做产品二选一。
> 编号续 Robot Harnesses（D 系列）→ 本篇用 **E 系列**。

| # | 借鉴点 | 落点 | 价值 |
|---|---|---|---|
| **E1** | **账本权威内核 + 哈希链 + 断链拒开** | 我们内核下限第 1、5 条的加固 | 我们目前是"唯一写入点 + 单事务"，他们做到了**链可验证 + 完整性断裂即 fail-closed**。这是"审计链"从"能查"到"可信"的差别 |
| **E2** | **决策作用域分级 + 一次性消费 + 服务端权威** | 内核下限第 2 条（授权不可变） | 我们的 rules 版本化偏"静态"；他们做到"**人类决策只有一个 durable authority，作用域分四级，消费即记账**"。政务/金融审计必问 |
| **E3** | **九接缝 fail-closed（`E_SEAM_MISSING`）** | 执行器抽象层的"缺能力即拒绝" | 与我们"零出站""缺必失败"原则同源；可作**内核下限第 7 条**的实现范式 |
| **E4** | **缺口显式化（Unknown ≠ 失败 ≠ 成功）** | 我们的 `why` 与交付验收报告 | `TOOL_OUTCOME_UNKNOWN` / `TOOL_NOT_STARTED` / "外部无回执就是 Unknown" —— 与 Robot Harnesses 的 **RoboARCade 谎报成功 24–39%** 同一问题。**我们评估章节可直接引用这条做"为什么要外部验证器"的论据** |
| **E5** | **热更新不打断在途任务（代码 pin + live 资源分离）** | 我们的执行器抽象层升级语义 | 我们没想过这个维度：客户现场升级 harness，正在跑的机器人/工单不能换后端。**这是 FDE 交付的现实约束** |
| **E6** | **RSI 发布闸门制度（twin-world 三分 → 人工签字 → 200 任务 probation → 统计自动回滚；数据-only）** | 我们"自我改进"叙事的可信度模板 | Robot Harnesses 那批 RHO/ASPIRE/GaP/RAX 的自我改进**都没有发布闸门**；AGH 有。**我们要讲"受治理的自我改进"，这是唯一有制度设计的现成范式** |
| **E7** | **Superagent = DeepSeek super-agent 的 MIT 移植版** | 我们的"收事件→分活→派活→记每步"内核对照实现 | **可直接拿它做逐条差异分析**，且它是 Apache-2.0 宿主，可商用 |
| **E8** | **Jev loop / Sys1 双系统（Apache-2.0）** | 与我们本机 `jev-filter` 的对照实验；也回应 11-05《JevAgentHarness》的"阈值拟合"问题 | AGH 把决策模型做成**可插拔 loop**，且给了"决策模型自信则不发对话请求"的明确分界 —— 我们 11-05 那条"无拟合阈值直接委托掉 19 个点"的教训，**有了更安全的落地形态** |
| **E9** | **FDE 复用范式：差异进插件 + 经验复用前必须适配核验** | 客户交付方法论章节 | 公众号作者的退款助手实测（**第 3 步插件直接套客户 B 失败**）是极好的**反面案例**，比我们编的"复用"故事可信 |
| **E10** | **插件供应链三件套（digest + capability + license）+ 显式风险声明** | 我们的开源组件清单与合规流程 | 每次装插件先看 **内容哈希 + 能力声明 + 许可**；且必须**如实告知客户"插件是进程内可信代码，不是沙箱"** |
| **E11** | ⚠️ **许可分档（本次最重要的一条）** | 组件清单 | ✅ **AGH 主仓 Apache-2.0 + 全部第三方例外为 MIT/Apache-2.0 → 可直接进商业客户交付物**（对比：Apple `ml-amp` 专有、Anthropic MHS 未开源、Datawhale 教程 CC BY-NC-SA）。⚠️ **两个技术报告仓无 LICENSE** → 报告内容可读可引，**不可拷贝进交付物** |

---

## 6. 与已有笔记的关系

| 笔记 | 覆盖 | 本篇补什么 |
|---|---|---|
| **德勤 Agent 平台借鉴清单 v1**（2026-11-05）+ **内核原型 v0.1** | Autoloop × Super-agent × DSH 的架构借鉴 + 8 条内核下限（24/24 用例通过） | **一个真实存在、Apache-2.0、生产级的同类实现**：逐条对照表指出我们缺的五处（完整性可验证 / 决策作用域分级 / 缺口显式化 / 热更新不打断 / 发布闸门制度化） |
| **JevAgentHarness 分析**（2026-11-05） | 决策模型 + LLM 共享控制权、Wilson 下界拟合 | **可商用的落地宿主 + 本机可实测的对照**（我们已有 jev-filter，AGH 有 Jev loop 与 Sys1） |
| **LobeHub × DSH**（2026-11-22） | 组织级 Agent 两条路线、Acceptance 验收范式 | **第三条路：AGH = 账本权威内核 + 双系统 + 受治理 RSI**，且 Apache-2.0 可商用 —— 补上"许可可用"的选项 |
| **Robot Harnesses 29 项盘点**（2026-11-30） | 具身智能 Harness 格局、Harness 决定上限 31pp | 物理侧 H×FDE 侧的"同构现象"：**"Harness 决定上限"在企业交付侧同样成立**（AGH 与 Codex 同模型，AppWorld 并列，aider-python Codex 反而更高 91.67 vs 83.33） |

---

## 7. 口径与引用备忘（含 3 处需修正）

### 7.1 链接
- 主仓：`https://github.com/AgnesAI-Labs/agnes-harness`（Apache-2.0，⭐3491）
- 技术报告仓：`https://github.com/AgnesAI-Labs/Agnes-Harness-Technical-Report-Nov-2026`（21 页 PDF + REPORT.md 图文版，**无 LICENSE**）
- Sys1 报告仓：`https://github.com/AgnesAI-Labs/Agnes-Sys1-1.0-Technical-Report`（5 页 PDF，**无 LICENSE**）
- 上游：Superagent ← `deepseek-ai/dsh-superagent-prototype`（MIT，⭐24,856）；Jev loop ← `parkavenue9639/jevloop`（Apache-2.0，⭐10）
- 插件市场索引：`github.com/AgnesAI-Labs/agh-plugin-market`；插件可发到 GitHub topic `agh-plugin`
- ALE 榜：`agents-last-exam.org/leaderboard`
- 公众号：`https://mp.weixin.qq.com/s/aPdk7uifWnz3e0o18RMzkQ`（「AI寒武纪」，2026-11-25 17:00）

### 7.2 三处口径需修正（我核实后）
1. **公众号说"MHS-Benchmark 取得对照组最高成绩"，但报告自己写明：MHS-Benchmark 的 40 项 desktop-GUI 任务上 AGH 是 9/40，落后两个对照配置**，官方称之为"grounding frontier"。→ 引用 MHS-Benchmark 必须**同时给出 22.5% desktop GUI / 53.3% physical-site 的拆分**，不能只报 41/100。
2. **公众号漏了 `aider-python`：AGH 83.33% < Codex 91.67%**（报告原文："Codex pairing is reported higher at 91.67%"）；`TraceTrial-Bench` AGH 71.8 为**并列第二**。→ "六项取得对照组最高"的准确说法是 **九项里六项最高/并列最高，两项落后或并列**。
3. **公众号"机器狗仿真耗时缩短 32.9%"这一数字在官方技术报告里查不到**；报告给的是 **home-leak 仿真步进延迟 0.53s vs 7.6s（≈14.3×）** 与 **决策成本 27.1× 差**。→ 该 32.9% **暂标注"来源不明"**，汇报前需向 Agnes 侧确认口径。
4. 补充：报告反复强调 **"这些是端到端系统分，不能单独隔离 harness 与模型的贡献"**（*end-to-end system scores; they do not by themselves isolate the effect of the harness from the model*）—— 这句话本身就是对我们"harness 决定上限"叙事的**边界提醒**，汇报时必须带上。

### 7.3 一句话对外表述建议
> 「AGH 是一个 **Apache-2.0** 的企业级 Agent Harness，形态是 **账本权威内核 + 决策模型/大模型双系统 + 受治理的 RSI**：所有执行事实进一条 append-only 哈希链账本，缺能力直接拒开，外部无回执就报 Unknown 而不是假装成功，自我改进只改数据不改代码、且必须过 twin-world 仿真 + 人工签字 + 200 任务试用 + 统计自动回滚。它的 Superagent 就是 DeepSeek super-agent 的 MIT 移植。**可商用，是我们目前最值得逐条对照的同类实现**；但要如实告知客户：**插件是进程内可信代码、不是沙箱，Windows 无命令沙箱，物理设备接入仍在进行中。**」
