---
title: Pi Roam（Earendil）—— 开源 Coding Agent 变成「多人 Agent 操作系统」（Chord 能力刻度 × Durable 持久执行 × 插件热重载）与德勤落点
date: 2026-12-23
type: research-note
subject: earendil-works/pi（MIT / TypeScript / ⭐128,598 fork 16,718 issue 340 / 2025-08-09 建仓）/ Earendil Inc.（Public Benefit Corporation, 2025）/ Pi Roam 公开 Alpha（2026-12-21）/ 种子轮 $25M（USV + Accel + Balderton 领投）/ 核心包 @earendil-works/{chord,pi-durable,pi-coding-agent} 三包锁步 1.11.0（2026-12-21 发布，全部 MIT）
tags:
  - 德勤项目
  - AI-Agent
  - Agent-Workspace
  - 多人协作
  - 权限模型
  - 插件热重载
  - 持久执行
  - 任务图
  - 拒绝语义
  - 私有部署
status: 已核验（earendil.com 官方公告 + pi.dev/roam + GitHub API 仓库/目录树 + packages/{chord,durable}/README.md + apps/roam/README.md 与 docs/ + npm registry 三包版本与许可 + 公众号原图逐张转录）
related_notes:
  - 2026-12-12 - Mira (原 Mirasim) - Agent Workspace 三层模型 会话互联协议 额度治理与德勤落点.md
  - 2026-10-28 - DeepSeek Harness + DS Bot - 架构分析与德勤项目借鉴点.md
  - 2026-11-30 - Agnes Harness (AGH) 分析 - 账本权威内核 + 双系统 + 受治理 RSI 与德勤调度内核对照.md
  - 2026-12-22 - Vork（Voyager）- Rust 写的 AI Agent 专用 3D VFX 渲染引擎（可证伪验收 × 场景即代码 × 基准诚实披露）与德勤落点.md
  - 2026-12-12 - World Labs Atlas - 自回归视角合成统一 3D 重建与生成 与德勤 Physical AI 落点.md
source_article: /root/vault/2-Areas/公众号文章/2026-12-22 - Pi ！开源 Coding Agent 成为操作系统！.md2026-12-22 - Pi ！开源 Coding Agent 成为操作系统！.md
---

# Pi Roam —— 从「一个人的极简终端 Agent」到「多人共处的 Agent 操作系统」

> 这篇公众号本身信息密度不高，但**指向的东西对德勤 AI Native Workspace 极重要**：它不是又一个 Agent CLI，而是**第一次把「多人 + 多 Agent + 自托管 + 可插拔插件」打包成一个开源操作系统形态**。本篇的价值在**核验 + 挖架构**：公众号只说了「Pi Durable / Chord」两个名字，源码里是两套**语义极其严谨**的基础设施 —— **Chord = 跨进程对象运行时 + 能力刻度（tick）权限模型**，**Durable = 事务化持久执行内核**。这两套语义，恰好补上了我们德勤方案里最缺的两块：**可撤权的权限**与**崩溃可恢复的执行**。

---

## 0. TL;DR

1. **Pi = Earendil 的极简 Agent harness**（`github.com/earendil-works/pi`，**MIT**，TypeScript，**⭐128,598 / fork 16,718 / 340 open issues**，2025-08-09 建仓，2026-12-23 仍在推）。官方口径：Pi "minimal, extensible, model-agnostic"，**"ships with powerful defaults but skips features like sub-agents and plan mode"** —— 即**故意做薄**，把组织能力留给插件。**Pi README 直接点名 OpenClaw 为「real-world integration」案例**（对我们是现成的对照物）。
2. **Pi Roam（公开 Alpha，2026-12-21）= Pi 的桌面/浏览器多人形态**，官方定位 **"a first-of-its-kind agentic operating system for building, sharing and running agentic applications"**。形态：**One Pi per person** —— 你机器上的一个 server + **每个 session 一个 worker 进程** + `pi-roam` 命令。跑在**你自己机器**上，对话/文件/凭据本地保管，可从浏览器/手机接入。
3. ⭐⭐ **Chord（`@earendil-works/chord`）= 跨进程对象运行时 + 能力刻度权限**。核心概念只有九个：**object type（契约）/ object / reference（活引用，不是对象）/ facet（插件在某 host 上的声明）/ document（事务化 JSON）/ derive / job / registry / principal（谁在调）**。**「人人都拿 reference，不拿 object」**；**「link 打 principal，调用方的数据永远不能自己声明 principal」**。
4. ⭐⭐⭐ **本篇最值钱的一条：权限不是角色枚举，是「tick（能力刻度）」的闭包**。契约声明 `ticks: { write: { gives: [...] } }`，**某个 member 只有在被授予的 tick（含其传递闭包）给出时才存在**；**没被任何 tick 给出的 member = 人人可见**；**给出什么都不给的 tick = 一项纯权利**（如 `export`）。比较两次授权用**位掩码闭包**（每个契约 ≤60 个 tick）→ **`["manage"]` 与 `["manage","export"]` 判为同一决定，不触发重建**。角色（Viewer/Participant/Editor/Admin）只是**映射到 tick 集合的一层**，不是一个 if/else。
5. ⭐⭐ **Admission 与执行分离 + 撤权语义**：`admit` 先行 → 返回 `allow({ granted: [...] })` 或 `deny(reason, message?)`；**reason 面向日志（英文）、message 面向人（MessageSchema 走 i18n）**。**撤权是应用层的一个类型化函数**：`host.revoke({ grant })` → **一次性终止该 principal 的全部对象 + 关闭子链接 + 向下传播 revoke 消息**；**没有「重新盖章」**：客户端必须重新认证，**重连永远不恢复被撤销的权限**；被撤者持有的句柄收到 `forbidden/revoked`（专属 reason，UI 可显示「访问已撤销」）。
6. ⭐⭐ **Durable（`@earendil-works/pi-durable`，官方标注 **Experimental**）= 事务化持久执行内核**：「对话、模型轮次、工具调用和你自己的状态，**在展示任何东西之前**就提交到存储」。进程中途死了 → 重开存储即从断点续跑；**模型请求在死亡中被计为失败尝试并重试**（反复杀死进程的请求会终止）。**幂等**：`requestId` 相同 → 返回原 submission，不重复提交。
7. ⭐⭐ **Durable 的可观测性口径可直接抄**：`pi.durable.submit` / `pi.durable.phase` 两类 span；**错误分类固定为三种**（`task_faulted` / `task_failed` / `task_orphaned`）；**属性只放 ID 与控制元数据，绝不放消息、参数、结果**；诊断信息截断 500 字符且**不记录异常名**；`aborted` 的 outcome 仍是 `ok`（中断不等于失败）。
8. ⭐ **插件热重载（reload）是 Chord 的原生语义**：换插件代码**按 host 逐个下发**，**进程不重启、数据/连接/在途任务尽量存活**；改 base（`src/`）永不热加载 → 明确标 **"restart needed"** 并**指名是哪些文件**。`pi-roam apply` = 构建自上次以来的变更插件 → 滚动下发 → 报告 base 变更文件。
9. ⭐ **管理面直击政企客户**：**设备级策略**（`/etc/pi/<file>`、macOS `/Library/Application Support/Pi/…` + 管理偏好 `com.earendil.pi`、Windows 注册表 `HKLM\SOFTWARE\Policies\Pi\Policy`）声明插件 `ownFolder / sources / allowSources / required / deny`，**每次启动读取**，且**Plugins 页会预告「改了会变什么」**。另有 `pi-roam plugin check`（**一行一条 finding，error 时 exit 1**）与 `pi-roam config check`（逐层列出每个配置的来源、可见范围、问题、谁改过）。
10. ⚠️ **必须写进安全评审的两条红线**：① **没有 Shell 沙箱** —— Agent 拥有**运行账户的机器访问权限**，**Roam 的角色权限管不了 Shell 命令**（公众号原文明写）；② **Windows 客户端是实验版**，且 Windows 上**没有进程组、没有优雅信号**（stop 时一次性杀掉全部进程）、**内置密钥库在 Windows 上不加密**，只靠配置文件访问列表保护。→ **德勤交付环境不能用 Windows**。

---

## 1. 事实卡（2026-12-23 实测）

| 项 | 值 |
|---|---|
| 主体 | **Earendil, Inc.**（美国 **Public Benefit Corporation**，2025 年成立，自述使命「strengthen the agency of humanity」） |
| 主仓 | `github.com/earendil-works/pi` —— **MIT**（GitHub API `license.spdx_id = MIT`，根目录 `LICENSE` 1,069 B）/ TypeScript / **⭐128,598** / fork **16,718** / **340 open issues** / 建仓 2025-08-09 / 最后推送 2026-12-23 / 单仓 228 MB |
| npm 三包 | `@earendil-works/pi-coding-agent` **1.11.0**、`@earendil-works/pi-durable` **1.11.0**、`@earendil-works/chord` **1.11.0** —— **全部 MIT**，**锁步同版本**，最后一版均发布于 **2026-12-21**（= Roam Alpha 同日） |
| 包结构 | `packages/`: agent / ai / **chord** / codemode / coding-agent / **durable** / env / evals / mcp / schema / telemetry / tui；`apps/`: **roam** / roam-mac / roam-windows / p2 / p2-mac |
| 公开用户 | 官方称 **Adobe、Coinbase、Cloudflare、DeepSeek、GitHub、HuggingFace、NVIDIA、OpenRouter、Salesforce、Shopify** 公开集成或使用 Pi |
| 融资 | **种子轮 $25M**，**USV（Fred Wilson）+ Accel（Daniel Levine）+ Balderton（Daniel Waterhouse）** 领投；天使含 Cal Henderson、David Cramer、Fernando Terrés、Gustav Söderström、Ivan Zhang、Jan Oberhauser、Karri Saarinen、Peter Steinberger、Tobi Lütke、Vlad Yatsenko |
| Radius | **可选付费服务**（Roaming / Inference，将来 Storage / Compute）；**Radius Roaming 在公开 Alpha 期免费**；自建穿透亦可 |
| 运行时要求 | **Pi CLI**：Node **22.19+**（安装 `curl -fsSL https://pi.dev/install.sh \| sh`）；**Pi Roam**：**Node 26.15.1+** + 浏览器需 **Navigation API**（Chrome 102 / Safari 26.2 / Firefox 147+） |
| 平台 | macOS 桌面版已有；**Windows 实验版**；**Linux 仅 Web 界面** |
| 内置插件 | **41 个**（roam README 逐个列出）：runner / control / things / sign-in / auth / harness / context / sessions / transcript / mentions / markdown-documents / canvas / tools / model-tools / files / html-widgets / terminals / vcs / git / prompt / docs / environments / ssh / mcp / radius / ports / public-address / providers / shell-env / secrets / backup / search / layout / preferences / chrome / home / host-bridge / coding / debug / translations |
| 默认端口 | `default` 这个 Pi 默认 **8799**；`--port` / `pi.json.port` 可改 |
| 文档体量 | `apps/roam/docs/`：`target-api.md` **1.2 MB**、`things-decisions.md` 363 KB、`recipes.md` 217 KB、`page.md` 128 KB、`base.md` 78 KB、`sessions.md` 79 KB、`apps.md` 64 KB…；`packages/chord/docs/design.md` **567 KB**（**§1–§25 全量设计 + 决策日志，带 `ERNDL-####` 编号、owner 与日期**） |

---

## 2. 架构：两层地基（Chord + Durable）

### 2.1 Chord —— 跨进程对象运行时

> 官方一句话：**"Chord builds applications out of objects that live in several processes (a server, workers, browser tabs) and keep running while their plugins are reloaded."**

**九个概念（背下来即可读懂全部 Chord 代码）**：

| 概念 | 含义 | 关键约束 |
|---|---|---|
| **object type** | 契约：名字、选实例的参数、所在 host、成员（状态/方法）、版本 | 用 JSON Schema 描述，**运行时值** |
| **facet** | 一个插件在某个 host 上的**声明**（它提供哪些类型 + 向哪些 registry 贡献） | **只声明，不激活**；**「factory 只声明，Chord 激活」** |
| **object** | 契约的一个实例 | **每 (type, params, principalKey) 一个**；`local` 类型按 (type, params) |
| **reference** | `get` 返回的东西 | **活的、水合一次**；本地与跨 link 行为一致；**持有它就让对象活着** |
| **document** | 对象拥有的具名 JSON 值 | **在事务里写**、持久化在 Chord 的 store；可 `latest` / `rewindable` 历史 |
| **derive** | 从 watchable 算出的值 | 计算失败只报一次，不炸宿主 |
| **job** | 被拥有的、**比发起它的调用活得更久**的工作 | |
| **registry** | 共享表：**每个贡献者最多贡献一个值**；表是**不可变有序列表** | 顺序**按插件名排序（不是加载序）** → **确定性**，且**刻意无意义** |
| **principal** | 谁在调 | **links 打戳**；应用定类型；**Chord 从不持久化 principal** |

**⭐ 与 DSH「Capability Seam 三角色」的同构（本篇最重要的一条对照）**：

| DSH Capability Seam | Chord | 说明 |
|---|---|---|
| Service Definition（契约） | **object type / contract**（`remote()` / `local()`） | 两者都是「先定契约，再谈实现」 |
| Service Provider（实现方） | **facet**（`host.serve(Type, factory)`） | **facet 只声明、不激活**，激活权在内核 |
| Consumer（消费方） | **reference**（活引用） | **拿到的不是对象本身，是引用** |

→ 与 2026-10-28 那篇 DSH 笔记的判断一致：**DSH 是把「可插拔执行器」做得最彻底的框架，Chord 是把「可插拔运行时对象」做得最彻底的框架**。二者可合并成同一套德勤「执行器抽象层」模板。

**⭐ 插件之间的唯一契约面**：**「Between plugins only: object types and registries. No natives across plugins except through registry entries.」** —— 插件之间只能通过**对象类型**与 **registry 贡献**对话，**不能直接碰对方的 native**。这条纪律对我们「多执行器并存」有直接约束力。

**⭐ Registry 的「退役」语义（很硬的一条）**：
- `compose(table, { report })` 是**运行时组合**，不是静态检查（贡献可以动态）。
- **`compose` 抛错 → 保留上一次成功组合的 `.value`，但前提是它依赖的每个贡献者还在表里**；贡献者一走 → **上一次好组合立即作废，`.value` 抛错**，绝不 handing out 一个「已经退休的代码」贡献的 native。
- **贡献者离开 → 沿依赖图递归退役**（环会终止）。
- **新 provider 装上 → 立即退役前任在**任何版本**上的计算值**（不是"有更好的就替换"，是"旧的必须死"）。

### 2.2 Durable —— 事务化持久执行

> **官方标注 Experimental，README 首行即写「The API changes without notice between releases.」** → **只能抄语义，不能依赖 API**。

**核心模型**：
- `Harness.open(storage, { models, registry })` → `root()` 拿根对话 → `submit()` 返回 `Submission` → `wait()` 等结果（`done` / `unanswered` + reason）。
- **「在展示任何东西之前就提交」** —— 对话、模型轮次、工具调用、自有状态全部先落盘。
- **恢复**：`harness.resume()` 启动任务调度器；被崩溃打断的工作保持 `pending`，重启后重跑。**模型请求在死亡中被计为失败尝试并重试**，**反复杀死进程的请求会终止**。
- **只读会话**：`readOnly: true` 的打开方式 → 恢复不了任何东西，所有写、`resume()`、会跑任务的调用一律 `ReadOnlySession` 拒绝（适合「另一个进程在驱动，我只看」的观察面）。
- **幂等**：`requestId` 相同 → 返回**已有**的 submission（重启后仍成立）；`harness.submission(id)` 按 ID 重新获取。
- **睡眠即检查点**：`runtime.sleepUntil(at)` → **睡眠被存下来**，任务期间不持有调用，**重启后从检查点恢复**（长周期交付任务的天然语义）。
- **重置与交接**：`reset()` 开新上下文，**旧条目仍留在存储**；`reset("我们刚才在修 flaky 登录测试，继续。")` = **带交接说明的重置**；工具返回 `control: { handoff }` 可在**不中断当前 run** 的情况下写入同样的重置（下一个模型请求已在新上下文）。
- **任务图**：`watchTaskGraph()` 观察整个 Session 的活任务（归属边、状态 `pending/running/waiting/sleeping/completing`、是否 background、是否被 abort 标记）；**重启后原本 `running` 的任务显示为 `pending`**。
- **子 Agent 与归属**：子对话由 `ownership: { kind: "task", taskId }` 创建，**父空闲的前提是子空闲**；**abort 父会连带 abort 子**；`background: true` 是**边界**（它的工作能在父被 abort 后存活，且不让父一直忙）；工具声明 `replay: "safe"` → **崩溃重跑会找到同一个子与同一个 submission**。
- **自己的状态**：`defineDoc({ kind, version, scope, history, fork, initial, checkpointWhen })`；`history: "rewindable"` 可读旧值（`snapshotAsOf`）；`fork: "initial" | "current" | "asOf"` 决定派生会话的起点。
- **延迟落盘（deferred persistence）** ⭐ —— 这条值得抄进我们的纪律：
  > 「A crash loses what was not stored yet, so **derive nothing durable from such a value outside a commit that reads it**.」

  即：**未落盘的东西不许拿来推导持久结论**。这是「工具成功 ≠ 任务完成」的存储层版本。

---

## 3. 多人协作与权限模型（⭐ 图 4 是全篇最有信息量的一张图）

公众号图 4 是 `Share "Family calendar"` 的分享页，成员列表把**人、Agent、角色三者平铺在一张表里**：

| 成员 | 类型 | 角色 |
|---|---|---|
| Mira | You | **Admin** |
| Sam | Person | **Editor** |
| **Pi** | **Agent** | **Editor** |
| Tom | Person | **Participant** |
| Grandma | Person | **Viewer** |
| Leo | Person | **Participant** |

→ **Agent 与人同列、同权限体系**，且每个成员右侧是**可改的角色下拉框**。

**源码里的对应实现（`apps/roam/docs/things.md`）**：
- 角色不是硬编码，而是**「rung（梯级）」**：`thing-rung.ts` 里**一个 thing 的 rung 决定「它自己的 place」与「它下面的 place」的 ticks**，**上限封顶在 Participant**（"capped at Participant through a place below the thing's own"）。
- **ticks 通过 place 传递**：`AccessRules.#ticksOn` 与 `newAgentsTicks` 决定「一个 thing 自己的 role」与「经过某个 place 时下方 place 的 here ticks」。
- **`elevations`（提权）**：**一个 Agent 可以被临时提为 Admin 一段时间**，有到期回收循环（`deadlines.ts`）与「Take back」的检查 → **临时授权也必须显式建模并可回收**。

**Chord 侧的完整权限语义（比公众号说的「Viewer/Participant/Editor/Admin」细得多）**：

1. **授权 = tick 集合**：`ticks: { write: { label, gives: ["authored","add","remove"] }, export: { label } }`。**某个 member 只有被授予的 tick（含其 `gives` 传递闭包）给出时才存在**；**没有任何 tick 给出的 member = 对所有人开放**。
2. **决策比较用闭包位掩包**：契约 ≤60 tick，每个 tick 的闭包预计算成两个 30-bit 字 → **授权顺序、重复、冗余项都不改变决定** → 不触发无谓重建。
3. **Admission 先于工厂**：`admit` 返回 `allow({ granted: [...] })` 或 `deny(reason, message?)`；**`reason` 英文（进日志与 forbidden 错误），`message` 是 MessageSchema 数据（进 `details.message`，由客户端按用户语言渲染）**。
4. **撤权是类型化应用函数，不是字段匹配**：`revokedBy: (p) => Revocation[]`（`grant` / `device` / `session`），`host.revoke(r)` 一次性终结该 principal 的**全部对象** + 关闭子链接 + 沿 route link 向下传播 revoke；**被撤者持有的引用收到 `forbidden/revoked`**（专属 reason，UI 可显示「访问已撤销」）；**顺序有讲究**：revoke 消息先发出去，链接后关 → 避免被误判成「用户关标签页」。
5. **「向上是边界」**（*upward is a boundary*）：worker 通过父链接拿 server 类型时，**server 忽略子传来的 principal 字段**，自己以 worker 身份行事；**一个标签页不能声称自己是 owner**，relay 会覆写客户端传来的 principal。
6. **`admittedOrigin`**：服务端能知道请求来自哪个 web origin，**且只能从 Chord 的 admission 读，不能从页面输入读** → 防止页面伪造来源。

---

## 4. 最值得抄的 8 条（对德勤）

> 框架口径提醒：**Hermes v0.14 仍是德勤唯一 Agent 框架（2026-06-29 决策不变）**。本篇属**Agent Workspace / 运行时平台**线，不参与框架选型；抄的是**语义与验收纪律**。

### C1 · 角色 → 能力刻度（tick 闭包），而不是 if/else 权限
把「角色 → 能做什么」从**枚举分支**改成**能力集合的闭包**：`granted` 是集合，比较用闭包位掩包，**授权冗余不触发重建**。
**德勤落点**：我们的「一次性授权 + 作用域分级 + 服务端权威」这条内核下限可以升级为**可比较的授权集**；再加一条 **`principalKey` 必须包含 grant revision**（源码明写：被撤销的授权产生的对象必须与新授权产生的对象**天然不同**）→ **撤权 = 断链，不是改标志位**。

### C2 · Admission 与执行分离，拒绝要带「给人看的消息」
`deny(reason, message)`：**reason 进日志（英文、可检索），message 是 i18n 数据、随错误一起送到客户端**。
**德勤落点**：**「为什么被拒」必须是一等公民**（与 Unitree 的 refusal 语义、AGH 的 `E_SEAM_MISSING` 同族，但这条多给了「面向人的可本地化解释」这一层）→ 可直接写成我们内核下限的**第 9 条**。

### C3 · 撤权语义：杀句柄，不改数据库
`host.revoke()` 一次性终结对象 + 关链接 + 传播 revoke；**没有重新盖章，重连不恢复权限**。
**德勤落点**：客户安全评审会问「**离职的人昨天开的会话今天还在跑吗**」—— 答案必须是「**句柄已终结，不是标志位改了**」。

### C4 · 插件热重载 + 变更影响面指名
**换插件代码不重启进程**，数据/连接/在途任务尽量存活；**改 base 必须重启且指名哪些文件**（`restart needed`）。
**德勤落点**：与 Vork 的「**被拒帧中止渲染 + 列出被拒帧索引**」同构 —— **「部分成功必须能被机器识别为失败，并指名失败在哪」**。我们的「可插拔执行器」应支持热替换，且**变更影响面必须被指名**（不是"重启一下就好了"）。

### C5 · 「未落盘 ≠ 已发生」
Durable 明写：崩溃会丢未存储的值，**所以不得从这类值派生任何持久结论**。
**德勤落点**：交付物 receipt 的铁律 —— **只有进入账本的才算证据**；执行器返回的"做完了"在没有落盘前**不得升级为完成态**（与 AGH 的 `TOOL_OUTCOME_UNKNOWN` 是同一族，但这里是从存储层给出的理由）。

### C6 · 任务图 + 归属 + 可重放性声明
子任务有**归属边**；`replay: "safe"` 明确承诺「崩溃重跑会找到同一个子与同一个 submission」；`background: true` 是一条**明确的边界**（父 abort 不杀它、也不让它拖住父）。
**德勤落点**：我们的执行器契约要**显式声明幂等/可重放等级**（这正是我们「工具成功 ≠ 任务成功」的另一半：不是所有工具都能重放）。

### C7 · 交接（handoff）而不只是压缩
`reset("我们刚才在修 flaky 登录测试，继续。")` = **历史留在存储、模型上下文换成一段交接说明**。
**德勤落点**：与 DSH 的 context steward checkpoint 同构 → **德勤长周期交付任务的「换手机制」标准件**（人在场时人接手，人不在场时 Agent 接手，都有统一语义）。

### C8 · 可观测性口径：只放 ID，不放正文
span 两类（`submit` / `phase`）+ 固定错误三分类（`task_faulted` / `task_failed` / `task_orphaned`）+ **属性绝不含消息/参数/结果** + 诊断截断 500 字符 + **不记异常名** + `aborted` 的 outcome 仍是 `ok`。
**德勤落点**：**可直接抄成我们的日志与遥测规范**（正文进账本、遥测只放 ID 与控制元数据）→ 这一条同时满足「可审计」与「不泄内容」两个客户要求。

### C9 · 设备级策略 + 变更预告
策略可由 OS 级路径下发（`/etc/pi/*`、macOS 管理偏好、Windows 注册表），声明插件 allow/deny/required；**每次启动读取**，Plugins 页**预告「改了会变什么」**。
**德勤落点**：政务/金融客户的「**策略下发 + 变更可见 + 重启生效**」三件套模板；配 `pi-roam plugin check`（一行一条 finding，error → exit 1）作为**插件准入门禁**。

### C10 · 自托管优先，数据不出机
Roam Server 在自己机器上，对话/文件/凭据本地保管；Radius 是**可选**付费服务（Roaming / Inference），自建穿透亦可。
**德勤落点**：**「AI Native MVP 私有化交付」的最贴近形态** —— 一台常开的机器 + 浏览器接入 + 数据不出机。但注意 **Radius 仍是闭源可选依赖**，交付物里要说清「哪些路径会出境」。

---

## 5. ⚠️ 红线与风险（务必写进客户材料）

1. 🔴 **没有 Shell 沙箱**。公众号原文：**「目前没有 Shell 沙箱，Agent 拥有运行账户的机器访问权限，Roam 的角色权限无法约束 Shell 命令。」** → **与我们的内核下限「Agent 不得绕过 refusal」直接冲突**。德勤方案必须显式写：**Roam 的角色模型只管 Roam 内的对象，管不住 Shell** → 必须外置工具代理 / 沙箱 / 审批闸门。
2. 🔴 **Windows 客户端是实验版**。Roam README 明写 Windows 上**没有进程组、没有优雅信号**（stop 时一次性杀掉全部进程）、SSH 主机也会拒绝；**Windows 的内置密钥库不加密**，只靠数据目录的配置访问列表保护 → **生产交付环境用 Linux/macOS**（注意 Linux 只有 Web 界面，桌面版要 macOS）。
3. ⚠️ **`pi-durable` 官方标注 Experimental**：「The API changes without notice between releases.」 → **抄语义，不引用 API**；若要试点，**锁 commit/tag**。
4. ⚠️ **Roam 是 Alpha**。官方自陈「Its foundations are solid, but **expect changes**」；`apps/roam` 目录里 `target-api.md` 有 **1.2 MB**，说明**目标 API 尚未收敛**（v2 设计文档 567 KB 带 `ERNDL-####` 决策日志）。
5. ⚠️ **热重载 ≠ 无风险**：Chord 明说插件换码时「数据、连接与在途工作**在能保住的地方**存活」——**不是保证**；base 改动永远要重启。企业环境要么锁版本，要么把插件仓当部署物管。
6. ⚠️ **许可**：仓库与三个 npm 包**都是 MIT ✅**（GitHub API 与 npm registry 双向确认）→ **可进闭源客户交付物**；但**第三方依赖仍需逐条过 NOTICE**（Chord 依赖 esbuild、React 等）。与 Datawhale（CC BY-NC-SA）/ Apple HALO（专有）这类不同，**Pi 是本批最"干净"的开源样本**。
7. ⚠️ **主仓极活跃**（2026-12-23 仍有推送、340 open issues）→ **引用一律锁 tag/commit**，别引 `main`。
8. ⚠️ **所有数字来自官方自述**，无第三方复核；本机 **Node v22.22.2 < 26.15.1**，**Roam 在本机跑不起来**（只能读不能跑），性能类结论一律不作数。
9. ⚠️ **别过度联想**：Pi Roam 与德勤**框架选型无关**（Hermes v0.14 仍是唯一框架）；它属于 **Agent Workspace / 运行时平台**线，与 Mira（闭源商业 Workspace）是**同一条产品线上的两个极端**（一个开源自托管、一个闭源云协作）—— 汇报时应把两者**并排**呈现：Roam 给「我们要自建的东西提供一份 MIT 参考实现」，Mira 给「客户会拿来对比的商业产品长什么样」。

---

## 6. 待续 / 需实测

- [ ] **实机跑 Roam**：需 Node 26.15.1+ 与支持 Navigation API 的浏览器；本机 Node 22.22.2 不满足 → 建议用 nvm 起一个 26.x 再试 `pi-roam plugin check` / `pi-roam apply` / `pi-roam config check` 的真实输出（**三个都是「给出可读结论 + 非零退出」的验收型命令**，正好对照我们「可证伪验收」范式）。
- [ ] **读 `packages/chord/docs/design.md` §6 Admission / §7 References / §19 Presence / §23 HTTP**（567 KB，只读四节即可）；重点看 **presence**（多人实时在场）与 **§21 staging**（贡献的上线顺序）—— 这两节直接对应「多人协作」的落地语义。
- [ ] **读 `apps/roam/docs/harness.md`（66 KB）与 `sessions.md`（79 KB）**：Roam 的 harness 插件如何把 Durable 的 kind/工具接进 session；以及 `SessionAccess` 的准入规则（谁能让一个 session 的 worker 起来）。
- [ ] **核 `packages/agent` 与 `packages/tui`**：Pi 的 TUI 面与 Chord 的 `tuiSurface`（终端面 sandbox）—— 对「CLI 形态仍是主战场」的判断有影响。
- [ ] **对比 OpenClaw**：Pi README 直接点名 OpenClaw 为真实集成案例 → 可做一篇「Pi vs OpenClaw 的 harness 抽象对照」，对我们自己的产品定位有直接价值。
- [ ] **注意 Chord v2 文档状态**：`design.md` 是 v2 目标设计（**566 KB，含 `ERNDL-####` 决策号、owner、日期**）→ 这套「**决策日志写进代码仓**」的做法本身可抄成我们的架构治理规范。

---

## 附：可直接引用的原话

> 「**Pi Roam is a first-of-its-kind agentic operating system for building, sharing and running agentic applications.**」 —— earendil.com 官方公告

> 「**Multiplayer agentic apps need an agent harness, shared state and permissions, and all three are hard to build well. Pi Roam provides robust primitives so that whatever you build is solid from the start.**」 —— pi.dev/roam

> 「**A member a tick gives exists for a caller only if a granted tick gives it, directly or through the ticks it gives; a member no tick gives is plain, there for everyone admitted.**」 —— packages/chord/docs/design.md §5

> 「**Between plugins only: object types and registries. No natives across plugins except through registry entries.**」 —— 同上 §16

> 「**A crash loses what was not stored yet, so derive nothing durable from such a value outside a commit that reads it.**」 —— packages/durable/README.md

> 「**Currently there is no shell sandbox. The agent has access to the machine under the account it runs as, and Roam's role permissions cannot constrain shell commands.**」 —— 公众号原文（作者转述官方口径）
