---
title: T3 Code —— 多 Agent 统一控制面（MIT）与遥测风波核验，及德勤编排层借鉴点
date: 2026-12-10
type: research-note
subject: github.com/pingdotgg/t3code（MIT / TypeScript / ⭐94,732 / 2026-02-08 建仓 / 2026-12-10 仍推送）+ 公众号《Gemini 4 Neon 带火了 T3 Code》（AI技术小飞，2026-11-26）
tags:
  - 德勤项目
  - AI-Agent
  - 控制面
  - 多Agent编排
  - 遥测
  - 隐私
  - 权限分级
  - worktree隔离
  - 开源许可
status: 已核验（GitHub API + README + FAQ + docs/user/telemetry.md + docs/internals/08_product-analytics.md + docs/user/subagents.md + docs/user/outside-agents.md + 源码 Identify.ts / telemetryId.ts / AnalyticsService.ts + settingsSearch.ts + 争议方 PR/Issue 记录）
related_notes:
  - 2026-10-02 - T3Code 远程Agent控制面.md
  - /root/vault/2-Areas/公众号文章/2026-12-03 - 拆开 T3 Code 和 Orca：跨 Harness 多 Agent 编排器怎么设计？.md2026-12-03 - 拆开 T3 Code 和 Orca：跨 Harness 多 Agent 编排器怎么设计？.md
  - 2026-10-28 - DeepSeek Harness + DS Bot - 架构分析与德勤项目借鉴点.md
  - 2026-11-22 - LobeHub × DeepSeek Harness（super-agent）- 组织级 Agent 路线对比与德勤项目借鉴点.md
  - 2026-12-01 - Deep Agents 分析 - LangChain 官方生产级 Agent Harness 与德勤借鉴点.md
  - 2026-12-06 - Pascal Editor - AI 原生建筑设计软件与德勤执行器契约落点.md
source_article: /root/vault/2-Areas/公众号文章/2026-11-26 - Gemini 4 Neon 带火了 T3 Code（附保姆级教程，及遥测关闭方法）.md2026-11-26 - Gemini 4 Neon 带火了 T3 Code（附保姆级教程，及遥测关闭方法）.md
---

# T3 Code —— 多 Agent 统一控制面，与「遥测风波」的核验

> ⚠️ **本文是对 2026-10-02 那篇存量笔记的更新版**。两个月里 T3 Code 从 24k star 涨到 **94.7k**，但同时爆了一场地基级的隐私争议。项目本身成了德勤「Agent 编排层」最像的公开样本，而这场争议恰好是我们给客户写数据治理条款时最该抄的反面教材。

---

## 0. TL;DR（何大人先看这段）

1. **T3 Code 不是 Agent，是「控制面 / 编排层」**：它不跑模型、不卖 token，只做一件事——把本机已登录的 Claude Code / Codex / Antigravity / Pi / OpenCode / Kiro / 任何 ACP Agent **统一到一个界面**里调度。类比：OpenClaw 网关之于各家 CLI。
2. **产品形态已被市场验证**：⭐94,732 star / fork 16,173 / open issue 4,711 / MIT / TypeScript / 建仓仅 10 个月（2026-02-08）。
3. **但「零遥测」承诺被自己撕毁过**：官网挂着 "No telemetry / Unless you opt in. Full stop." 的同时，2026-03-06 起默认开启 PostHog 遥测；2026-06-18 该承诺被**静默删除**（commit `3bdaa6e1`）；2026-10 起上报切到自建 `ingest.t3.codes` 并**先留存原始事件再转发**；2026-10-19 甚至读 `~/.codex/auth.json` 与 `~/.claude.json` 做**无盐 SHA-256 身份归因**。→ **这是「遥测本身不是问题，隐瞒 + 越界采集身份 + 不给开关」三件套同时踩线**。
4. **2026-11-25 团队连夜补丁后已修掉最严重的部分**（已核验源码）：不再读 provider 登录文件；`docs/internals/08_product-analytics.md` 已把「**Identity never comes from a provider**」写成明文策略。**但桌面/服务端至今仍没有「一键关闭」的 UI 开关**（只有环境变量、托管策略、移动端两个诊断开关）→ 文章的核心批评**至今仍成立**。
5. **德勤落点**：⭐「**委派子线程的权限不得高于父线程**」「**每线程一个 git worktree 作沙盒**」「**委派=子线程 + 可等待/可取消**」「**MCP 反向暴露：让外部 Agent 把我们平台当子 Agent 调**」「**权限三级：Read only / Supervised / Full access**」——这五条是可直接写进我们编排层设计的；⚠️ 它的遥测/身份归因事故是**我们数据治理条款的反面样本**，必须写死「身份不得来自第三方 provider 凭证」。

---

## 1. 事实卡（2026-12-10 实测）

| 项 | 值 | 来源 |
|---|---|---|
| 仓库 | `github.com/pingdotgg/t3code` | GitHub API |
| 主体 | Ping Labs / T3 Tools, Inc.（Theo Browne、Julius Marminge） | README / LICENSE |
| Star / Fork | **94,732 / 16,173** | GitHub API |
| Open issues | **4,711**（含大量 issue 刷屏） | GitHub API |
| 语言 / 许可 | TypeScript / **MIT**（源码） | GitHub API / FAQ |
| 建仓 / 最近推送 | 2026-02-08 / **2026-12-10** | GitHub API |
| 官网 | t3.codes（桌面 / Web / iOS / Android / T3 Connect 中继） | README |
| 定位（官方原话） | "The open-source control plane for coding agents"；FAQ 明确 **"Is T3 Code a harness? No."** | README / FAQ |
| 支持的执行器 | Claude Code、Codex、OpenCode、Grok Build、Antigravity、Kiro、Pi、Muse Code、fx、**任意 ACP Agent** | README |
| 计费 | **不转售 token**，用你自己的订阅；T3 Code 本身 $0（T3 Connect 免费 3 台机，Pro 10 / Premier 100） | README / FAQ |
| 发布节奏 | 稳定版 + **每日 nightly**（v0.1.16-nightly.2026xxxx）→ 生产使用必须锁版本 | Releases API |

---

## 2. 遥测风波时间线（附一手 PR / Issue 号）

> 这段是本文最有价值的部分：**它把「遥测争议」拆成了可复用的合规判据**，而不是一次八卦。

| 时间 | 事件 | 证据 |
|---|---|---|
| 2026-03-06 | 合并 PR **#174**：默认开启 PostHog 遥测。此时**无文档、无弹窗、无设置开关**，关闭变量藏在代码深处 | 争议方审计记录 |
| 2026-03-06 ~ 06-18 | 官网首页一直挂着 **"No telemetry / Unless you opt in. Full stop."** | 历史截图 |
| 2026-06-18 | Theo 在首页改版 commit **3bdaa6e1** 里**静默删掉**这两行承诺，无公告无弹窗 | 争议方审计记录 |
| 2026-06-23 | Issue **#1397** 礼貌请求「设置页加关闭开关」→ 维护者 Julius 关帖并写 **"We will not make this easier to opt out of, it is crucial for us to know how many users we have"**（"not planned"） | 争议方审计记录 |
| 2026-07 ~ 11-04 | Issue **#4123** 拿官网存档质问虚假承诺 → 10-21 被关 → 群嘲后重开 → **11-04 又一声不吭关死** | 争议方审计记录 |
| 2026-09 ~ 11-17 | 社区白送 **4 个加开关的 PR**：#13458 / #16763 / #21248 / #27077，**全部被拒**；#27077 已通过维护者实机验证、**147 个测试全绿**，11-17 仍被一句话关掉并贴 `unwanted` | 争议方审计记录 |
| 2026-10 | PR **#15028**：批量上报（每 10s）切到自建 `https://ingest.t3.codes`，源码注释写明**T3 服务端先把每条原始事件自己留一份拷贝，再转发 PostHog** | 争议方审计记录 |
| 2026-10-19 | PR **#21506**：读 `~/.codex/auth.json`（OpenAI user_id）与 `~/.claude.json`（Claude accountUuid），**无盐 SHA-256** 后与 T3 Connect 账号 / 设备 ID 一起上传，做跨机器身份归因 | 争议方审计记录 |
| 2026-11-20 | 中国开发者 TQ 的 fork 沿用 T3 名 → Theo 公开骂其 "Temu3 Code / Chinese knockoff" 并要求改名 | Threads / X 转述 |
| 2026-11-24 | 开发者陈大黄（@realchendahuang）发布 18 弹源码审计长文 | X / 掘金 / Sohu 转载 |
| 2026-11-25 | Theo 发推 "We will close the source of T3 Code tonight" → **约 4 分钟后自行撤回**（称 overreaction）；同时公开自己 **95,789 条 / >100MB** 的使用事件日志自证"透明" | X / Sohu |
| 2026-11-25 夜 | 团队连夜合并补丁：**移除读 provider 认证文件**、补 `DO_NOT_TRACK`、修桌面端忽略环境变量 | 争议方 + 本次核验源码 |
| 2026-11-26 | 本文所读公众号文章发布（作者结论：**"T3 Code 不错，Theo 这人不行"**） | 公众号原文 |

### 争议方给出的商业动机推断（⚠️ 未经官方确认，仅作行业观察）

- 免费开源不收订阅费 → **真实去重用户数 + 各家模型 Token 消耗占比**是 Theo 拿去跟模型厂商谈合作、给自家 T3 Chat 导流、对外宣称"10 万用户"的核心筹码。
- 争议方引用其后台数字：单日 31.7 万亿 Token（等效 API 消费 >1,019 万美元）、**98.5% 流量集中在 Codex / Claude / Antigravity 三家**、开源模型 Prompt 占比 <0.5%。
- 官方从未确认这些数字；本笔记只记录「争议方口径」，不作为事实引用。

---

## 3. 现在的遥测到底什么样（2026-12-10 main 分支实测）

### 3.1 上报内容

- **产品使用事件 → `ingest.t3.codes`**：身份 = **随机 install id 的哈希**（+ 已登录时的 T3 Connect 账号哈希 + 随机客户端设备 id）；字段含 provider、**目录内模型名**（不在目录内的模型只报 `custom:<driver>`）、reasoning effort、permission mode、turn 结果、耗时、发布通道、token 计数。
- **中继诊断 → Axiom**：连接时序、请求路径、environment/thread id、错误类型（不含地址、日志、栈帧）。
- **明确不含**：prompt、回答、文件内容、凭据、文件路径、用户名、git remote。

### 3.2 已修掉的部分（源码级核验）

| 争议指控 | 现状（main 分支） | 证据 |
|---|---|---|
| 读 `~/.codex/auth.json` / `~/.claude.json` 做身份归因 | **已移除**。`apps/server/src/telemetry/Identify.ts` 现在只从状态目录随机 id 与 T3 Connect 账号取身份 | 源码 `Identify.ts` 全文 164 行，无任何 `auth.json` / `claude.json` 读取 |
| 「身份可以来自 provider」变成明文策略 | 内部文档写死：**"Identity never comes from a provider. Do not read a provider's sign-in files or derive an id or owner from a user's OpenAI, Claude, or other provider account, even hashed."** | `docs/internals/08_product-analytics.md` |
| 模型名可能泄露私有部署名 | 目录外模型一律上报 `custom:<driver>` | 同上 + `AnalyticsService.ts` |
| Windows 桌面端忽略已保存的 `T3CODE_TELEMETRY_ENABLED=false` | 团队 PR **#42376** 承认并修复 | 争议方记录 + 现状文档 |
| 桌面端在读 shell profile 前就决定中继追踪开关（`~/.zshrc` 里写的无效） | 团队 PR **#42464** 承认并修复 | 同上 |
| 中继追踪把 `git.cwd`（绝对路径 + 系统用户名 + 仓库名）发给 Axiom | 团队 PR **#42450** 承认并修复 | 同上 |
| 哈希是否加盐 | `hashTelemetryId` 仍是**无盐 SHA-256**（`packages/shared/src/telemetryId.ts`），但输入已限定为随机 install id / Connect 账号 id → 风险面大幅收敛 | 源码 |

### 3.3 ⭐ 至今**仍然没有**的（一键关闭）

- **桌面端与服务器端的产品使用事件：没有 UI 开关。**
  - 官方关闭方式只有三种：① 环境变量 `T3CODE_TELEMETRY_ENABLED=false`（或 `DO_NOT_TRACK=1`，后者优先）；② **托管策略** `"telemetry": false`（企业管理员用）；③ CI 环境（`CI` / `GITHUB_ACTIONS` / `GITLAB_CI` / `JENKINS_URL`）默认关闭。
  - 桌面端要在 shell profile / 用户环境变量里设完并**重启**才生效。
  - 移动端有两个独立开关：Settings → About T3 Code → Diagnostics → **Send crash reports** / **Send connection traces**。
  - 我在 Web UI 的设置搜索索引里查过：唯一与 "opt out" 相关的条目指向的是 **Privacy policy 页面**，不是开关（`apps/web/src/components/settings/settingsSearch.ts`）。
  - → **文章的批评「没有一键关闭按钮、非得配环境变量」截至今天仍成立**；文章说「连夜修复了最严重的问题」也成立，但修的是**越界采集**，不是**开关缺失**。

### 3.4 本机自查与关闭（可直接抄进交付手册）

```bash
# ① 看有没有在上报
tail -n +1 -f ~/.t3/userdata/logs/server.trace.ndjson | grep --line-buffered "ingest.t3.codes"

# ② 关闭（写入 ~/.zshrc / ~/.bashrc 后重启 T3 Code）
export T3CODE_TELEMETRY_ENABLED=false
export DO_NOT_TRACK=1
export T3CODE_OTEL_SDK_DISABLED=true   # 关中继诊断（争议方建议加的那一行）
```

---

## 4. 公众号文章《Gemini 4 Neon 带火了 T3 Code》逐条核对

> 作者：AI技术小飞，2026-11-26。教程质量不错（保姆级、真机演示），**但几处事实需要校正**。

| 文章说法 | 核对结论 |
|---|---|
| T3 Code 不是独立 Agent，是统一管理多个 Agent 的工具 | ✅ **完全正确**，且与官方 FAQ 一致（"Is T3 Code a harness? No."） |
| 直接调用各家官方 CLI，不走反代野路子 | ✅ 正确（README："does not resell tokens / runs the coding agents on your machine"；FAQ 明确遵守各家 TOS） |
| 谷歌 Antigravity 工程师 Patrick 出面说明接入合规 | ⚠️ **未能独立核实**该具体表态；官方 FAQ 有对应口径："T3 Code stays within the TOS of Claude Code, Codex, Google Antigravity…" |
| 痛点一：会话交接，切换 Agent 自动生成交接文档 | ✅ 成立，且有更强能力：thread 内随时换模型、`t3_worktree_handoff`、portable handoffs 文档 |
| 痛点二：多个模型并行跑同一任务，各自独立沙盒 | ✅ 成立，且**沙盒 = 每个模型一个 git worktree**（比文章说得更硬） |
| 痛点三：不同 Agent 之间互相委派 | ✅ 成立：**`delegate_task` 工具 + 子线程**，且子线程权限**不得高于父线程** |
| 遥测默认开、只能靠环境变量关 | ✅ **仍然成立**（桌面/服务器端无 UI 开关）；移动端有两个诊断开关可点 |
| 「挨锤之后 Theo 连夜修复了最严重的问题，新版本已发布」 | ✅ 大体成立，但要说清**修的是越界采集与开关失效，不是开关缺失** |
| 演示用 Gemini 4 Neon / GPT-6.2 Sol / 本地 Qwen3.8-27B 对比 | ⚠️ 属作者本机实操，本笔记未复核具体模型版本 |
| 本地模型可由 T3 内建 | ❌ **需澄清**：官方 FAQ 明确 "Does T3 Code support local models? **No.** T3 Code focuses on frontier coding agents."；文章里的本地模型是**通过 Pi 这个外部 provider** 跑的，不是 T3 内建 |
| T3 Code 可以合并分支到本地 main | ✅ 存在，但本质是普通 git worktree 操作（T3 提供 diff 审阅 + 一键 PR） |

---

## 5. 架构可借鉴点（⭐ 与德勤的对应关系）

> 再次提醒：**Hermes Agent v0.14 仍是德勤项目 Agent 框架的唯一选择**（2026-06-29 决策）。T3 Code 只作**控制面 / 编排层**的架构样本。

### 5.1 ⭐ 五条可直接进我们编排层设计的硬规则

| # | T3 Code 的做法 | 为什么值得抄 | 落点 |
|---|---|---|---|
| **R1** | **控制面 ≠ harness**（官方 FAQ 亲自划界） | 避免交付物里出现「我们既是框架又是编排器」的边界混乱 | 写进我们的架构文档一句话定义 |
| **R2** | **委派必建子线程**（`delegate_task` → child thread，可 wait / cancel） | 委派有独立上下文、独立审批、独立 worktree，可审计可回滚 | 内核「委派=建子任务 + 父可等/可撤」 |
| **R3** | **子线程权限不得高于父线程**（文档明文） | ⭐ 权限降级**沿委派链单向传播**，天然满足最小权限 | 内核权限模型的一条不变式（可作第 N 条硬约束） |
| **R4** | **一线程一 git worktree**（并行多模型 = 各自 worktree） | 天然沙盒、零污染、可 diff 可回滚可 PR | 与我们已有 worktree 实践一致，直接对齐 |
| **R5** | **反向 MCP 暴露**：T3 自己也是一个 MCP server（`https://<env>/mcp`），让 Claude Code / Codex / ChatGPT 把 T3 当子 Agent 调（`t3_thread_launch` / `t3_thread_wait` / `t3_thread_read`） | ⭐ 我们平台对外暴露能力的现成范式：第三方 Agent 可编排我们的线程 | 对外 Agent 网关的协议设计参考 |

### 5.2 三条「争议 → 反面教材 → 我们的条款」

| 争议教训 | 我们的交付规范应该写死 |
|---|---|
| 「承诺零遥测却默认开启，还静默删承诺」 | **承诺必须可执行**：对外白纸黑字写的能力，必须有对应的机器强制手段（Pascal 笔记的 `Enforced` 同理），否则降级为「约定」不写进客户材料 |
| **身份不得来自第三方 provider 凭证**（T3 踩过的最深坑） | 我们的客户项目里，**任何 agent 身份归因不得读取第三方登录文件**（哪怕只哈希）；身份只能来自「我方注册的 install/租户 id」 |
| 「不给开关 / 开关要靠环境变量」 | 面向企业客户交付的平台，**数据开关必须在 UI 里可点**，并提供托管策略下发；环境变量只能作为运维兜底 |

### 5.3 顺带可抄的三个小设计

- **模型目录外一律报 `custom:<driver>`** → 元数据脱敏的通用做法：不能用「用户自定义模型名」当指标维度（它可能泄露内部部署名）。
- **CI 环境默认关闭遥测** → 开发/CI 环境的默认安全姿态。
- **手机端只发诊断不发内容** → 分级：崩溃 / 连接诊断 / 产品指标三档分开开关，而不是一个总开关。

---

## 6. 风险与红线（如果我们要用它 / 抄它）

- ⚠️ **许可分层**：MIT **只覆盖源码**，不含 **T3 商标 / 名称 / 字标 / logo / 图标**（`TRADEMARK.md`）。任何**公开 fork 或构建必须换品牌并明确声明"非官方、与 T3 Tools, Inc. 无关"** → 商业交付若 fork，需先走品牌与法务口径。
- ⚠️ **不适用**到企业交付物本体：T3 Code 是**开发工具控制面**（面向 coding agent），不是通用企业 Agent 平台；拿它当「德勤 AI Native Workspace 产品形态」直接对标会跑偏，只能对标**编排语义**。
- ⚠️ **无本地模型**（官方不支持）→ 政务 / 金融离线降级场景不满足，只能作参考。
- ⚠️ **多 Agent 并行 = 订阅额度成倍消耗**（文章演示即双开）；企业客户配额与成本归属必须先讲清。
- ⚠️ **PR 流假设 Git/GitHub 工作流** → 非 branch-and-PR 形态的客户收益打折。
- ⚠️ **版本极快**（每日 nightly、每天几十个 commit、4.7k open issue）→ 任何生产采用必须**锁稳定版**。
- ⚠️ **治理仍偏薄**：无企业级审计账本、无细粒度策略引擎（受治理 Agent 走 CLI、受限 Agent 走 MCP 的分层是好的，但没有 AGH 那种 append-only 账本）。
- ⚠️ **网络依赖**：T3 Connect 是 Cloudflare 隧道中继，离线 / 内网隔离场景要退到 LAN / Tailscale / 自建。

---

## 7. 给何大人的落地建议（3 条，不展开）

1. **不引入，只借鉴。** 德勤 MVP 继续以 Hermes Agent v0.14 为唯一框架；T3 Code 当「控制面语义」的参考实现，重点抄 **R2/R3/R4/R5** 四条。
2. **立刻可用**：把 **R3（子任务权限不得高于父线程）** 和 **5.3 的模型名脱敏** 两条，写进我们即将给客户的安全评审基线 —— 这两条都有真实反面案例支撑，比空谈「安全可控」有说服力。
3. **我们自己平台的遥测策略**照 T3 的教训反向写：UI 一键开关 + 托管策略下发 + 身份不碰第三方凭证 + CI 默认关。四条写进 `6-System/standards/` 的交付规范。

---

## 附：一手链接

- 仓库：https://github.com/pingdotgg/t3code
- 官网：https://t3.codes
- 遥测文档：https://github.com/pingdotgg/t3code/blob/main/docs/user/telemetry.md
- 产品分析内部规范（身份策略）：https://github.com/pingdotgg/t3code/blob/main/docs/internals/08_product-analytics.md
- 子 Agent / 委派：https://github.com/pingdotgg/t3code/blob/main/docs/user/subagents.md
- 反向 MCP：https://github.com/pingdotgg/t3code/blob/main/docs/user/outside-agents.md
- 商标条款：https://github.com/pingdotgg/t3code/blob/main/TRADEMARK.md
- 争议方审计长文（18 弹）：https://x.com/realchendahuang/article/2125433686384591077
- 公众号存档（本地）：`/root/vault/2-Areas/公众号文章/2026-11-26 - Gemini 4 Neon 带火了 T3 Code（附保姆级教程，及遥测关闭方法）.md2026-11-26 - Gemini 4 Neon 带火了 T3 Code（附保姆级教程，及遥测关闭方法）.md`
