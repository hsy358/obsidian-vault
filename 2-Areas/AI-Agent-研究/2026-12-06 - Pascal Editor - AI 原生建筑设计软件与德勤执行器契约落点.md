---
title: Pascal Editor —— AI 原生建筑设计软件，与德勤执行器契约 / 能力声明 / 确定性验收的落点
date: 2026-12-06
type: research-note
subject: github.com/pascalorg/editor（MIT / TypeScript / ★26,016 / 建仓 2025-10-16）+ 小红书《2.6 万 Star！AI 原生建筑设计软件来了》(2026-12-06, NOTE YANG)
tags:
  - 德勤项目
  - AI-Agent
  - 建筑BIM
  - 执行器抽象层
  - Agent-First
  - 确定性验收
  - 能力声明
  - 许可与分发
  - 物理AI
status: 已核验（GitHub API + README + DECISIONS.md + skills/*/SKILL.md + VALIDATION.md + packages/mcp 源码 + npm registry）
related_notes:
  - 2026-12-06 - Forma - Rust 无头 3D 引擎（1.7MB）与德勤执行器契约 能力声明 产物 receipt 的落点.md
  - 2026-12-05 - Cua + ego-lite - 桌面与浏览器双执行器与德勤执行器抽象层落点.md
  - 2026-12-04 - CadAgent（FreeCAD 插件）分析 - ReAct 循环 × 快照回滚 × 分级质量门禁与德勤内核的同构与分歧.md
  - 2026-12-04 - 跨 Harness 编排器设计对标（T3 Code × Orca）- 德勤内核 v0.1 缺口清单.md
  - 2026-11-05 - 德勤 Agent 平台借鉴清单 v1（Autoloop×Super-agent×DSH）.md
---

# Pascal Editor 分析 —— 与德勤内核的落点

> **一句话**：Pascal Editor 是目前**把「Agent First」写成了可执行规范**的开源样本——
> 它有一份 30 条的 `DECISIONS.md` 架构不变量清单、有 106 个 MCP 工具的**逐工具安全注解与理由**、
> 有**「工具说成功 ≠ 任务完成」**的强制验收链、有**效果分级（read/propose/write/simulate/act）**的权限模型、
> 还有一个**故意写明的诚实边界**（哪些是「已验证的」、哪些**明确不算**）。
>
> ⭐ 它和 Forma 一样是 MIT/开源，但**方法论含量远高于几何含量**——
> 德勤要抄的是**规范怎么写、验收怎么判、边界怎么声明**，不是它的建筑建模代码。

---

## 0. 事实核实（2026-12-06 GitHub API + 源码实测）

| 项 | 帖子口径 | 仓库实况 | 结论 |
|---|---|---|---|
| 仓库 | `github.com/pascalorg/editor` | ✅ 存在 | 一致 |
| Star | 「2.6 万」 | **★26,016** / fork **3,251** | ✅ 一致 |
| 许可 | 「MIT 协议」 | ✅ **MIT**（`LICENSE` 文件在根目录）；npm 包 `@pascal-app/*` 亦 MIT | ✅ **可商用** |
| 语言 | 「开源三维建筑设计软件」 | **TypeScript**（React Three Fiber + WebGPU） | ✅ |
| 建仓 | 未提 | **2025-10-16**（建仓 14 个月） | ⚠️ **不是新项目**，比 Forma（4 天）成熟得多 |
| 活跃 | 未提 | 最后推送 **2026-12-05**；50 open issues | ✅ 活跃 |
| 在线体验 | `editor.pascal.app` | ✅ homepage 一致；容器 `ghcr.io/pascalorg/pascal-editor` | ✅ |
| IFC | 「支持 IFC 建筑数据格式」 | ✅ 独立包 `@pascal-app/ifc-converter`；README 明确：**参数可还原的元素变成原生 Pascal 节点，其余保留为可选中的导入网格** | ✅ 一致 |
| 「不打开图形界面也能建模」 | ✅ | `core` 包**不 import Three.js/R3F**（E-001 强制），MCP/CLI/worker 走同一套 core | ✅ 可信 |
| 家具插件 v0.2.0 | 「Furnishings v0.2.0」 | ⚠️ **最新 release 是 v0.3.0**（2026-12-05，Caller-Injected Per-Node BOM Parts）；npm `latest` = **0.2.1** | ⚠️ 帖子写的是**上一版** |
| 「86 种程序化模型」 | 86 | ✅ README/正文 **86**；但**仓库 description 写 83** | ⚠️ 官方自己两处不一致（README 86 更新） |
| 「11 项净空及人体工学审核」 | 11 | ✅ 实测 `FRN-*` 码 **11 个**（CLR×3 / ERG×1 / AV×2 / ELC×2 / BOT×3） | ✅ 一致 |
| 「10 个 Agent 工具」 | 10 | ✅ README 明确「`/agent-tools` 10 pure Zod tool contracts」 | ✅ 一致 |
| 「景观植物实时四季切换」 | ✅ | ✅ README：spring/summer/autumn/winter + 生长阶段（sapling→specimen）+ 确定性 `mulberry32` 种子 | ✅ |
| 「联动电气、暖通插件」 | ✅ | ✅ 依赖 `@kruschdev/pascal-mep-kernel`；`electricalDemand` 元数据驱动插座/开关自动配置 | ✅ |
| 「86 种模型无需外部素材服务器」 | ✅ | ✅ 全部程序化生成（clean-room procedural Three.js），可选 `customGlbUrl` 覆盖 | ✅ |
| 作者 | 「第三方开发者」 | `kruschdev`（插件作者，非 Pascal 官方）；主仓作者 `pascalorg` | ⚠️ 插件与主仓是**两个主体**，许可/质量分开评估 |

**⚠️ 帖子没提、但决定德勤能不能抄的三条**

1. **主仓的 `DECISIONS.md` 是一份 30 条的架构不变量清单**（E-001 ~ E-030），**每条格式固定为「决定 · 为什么 · 由什么强制 · 何时重新审视」**。这是本篇最大的可抄物。
2. **skills 尚未在 ClawHub / OpenClaw 发布**：README 原文「ClawHub and OpenClaw | **Not published**; waiting on an authorized publisher accepting the MIT-0 terms」。→ **本机现在 `openclaw skills install @pascalorg/pascal-3d` 装不了**（VALIDATION.md 0.1.6 记录了 OpenClaw 2026.9.3 的隔离安装测试通过，但 ClawHub 发布仍待授权）。
3. **主仓 MIT ≠ skills 的 ClawHub 发布条款是 MIT-0**（两者不同协议，别混）。

---

## 1. ⭐ 最值得抄的一条：`DECISIONS.md` 的「不变量清单」格式

这是德勤内核 v0.1 目前**最缺的东西**——我们写了缺口清单，但**没有一份「每条决定 + 强制手段 + 复审触发条件」的架构宪法**。

### 1.1 它的条目格式（原文照抄结构）

> **E-001 Dependency arrow.** `core → viewer → editor`；`nodes`（内置插件）依赖这三个，且除宿主外无人 import `nodes`。`core` 无运行时 Three.js/R3F import；`viewer` 不知道编辑器状态（`useEditor`、tools、modes、paint、floor-plan editing）；其只读 UI（`viewer/ui`，含只读平面图）与音效（`viewer/sfx`）遵循同一规则。`nodes/render` 永不 import `editor`，由渲染 bundle gate 强制。· **Why**：core 要能无头跑（MCP、CLI、workers），viewer 要能独立发布。· **Enforced**：`biome.jsonc` `noRestrictedImports`、`packages/core/src/architecture.test.ts`、`review-architecture` skill。· **Revisit**：never。

四个字段，缺一不可：

| 字段 | 作用 | 德勤现状 |
|---|---|---|
| **决定** | 一句话说清是什么 | ✅ 有 |
| **Why** | 为什么（防止后人"优化"掉） | ⚠️ 部分笔记有 |
| **Enforced** | **由什么机器强制**（lint 规则 / 测试文件 / 脚本） | ❌ **德勤最缺**——我们的多数约束只在文档里 |
| **Revisit** | 什么条件下才允许重开这个决定 | ❌ 德勤没有 |

### 1.2 ⭐ `Enforced` 字段是德勤最该抄的一条

德勤内核 v0.1 的「24 用例可无 GUI 跑完」「Python 3.12 仅标准库」这类约束，**目前写在文档里，没有机器强制**。Pascal 的做法是：**每条不变量都必须指向一个具体的 lint 规则 / 测试文件 / CI 脚本**。

- E-002（注册表驱动组合）→ 强制物：`scripts/biome/kind-switch.grit`、`nodes/src/index.test.ts` 注册门禁
- E-004（吸附是可见的 per-context 模式）→ 强制物：`scripts/biome/shift-snap-bypass.grit`
- E-015（公开仓卫生）→ 强制物：`scripts/validate-skills.ts` + 策略测试
- E-019（Pascal 只做世界侧，不做电机控制/物理引擎/导航栈/训练基础设施）→ 强制物：**review**（"把 ROS/GPU/Python/account 放进 quickstart 路径的包要重新设计"）——**注意这条是 review 而非自动检查，Pascal 自己诚实标注了**

→ **德勤落点（建议作为内核 v0.1 交付物之一）**：
> **把内核的每条架构不变量写成 `DECISIONS.md` 同款四段式，且 `Enforced` 字段必须填一个真实的检查入口（测试文件 / lint 规则 / CI 命令）。填不出强制手段的条目，要么补强制，要么降级为「约定」而不是「不变量」。**

### 1.3 `Revisit: never` 是敢写的

E-001 / E-003（旧场景永远能加载）/ E-010 的部分条目直接写 `Revisit: never`——**明确关掉「后人顺手改一下」的通道**。德勤的缺口清单里的结论目前多是「应该补」，但**哪些是永不重开的、哪些是允许重开的，没有分层**。

---

## 2. ⭐ 「工具说成功 ≠ 任务完成」的第三个独立证据，且是**强制写进 skill 契约**的

我们已有：
- `solidworks-automation-skill`（2026-12-03）：静默失败唯一判据 + 未确认清单
- `Forma`（2026-12-06）：lint 通过时 0 token + receipt
- **Pascal**（本次）：把这条写进 **Skill 文件正文**，并配了**具体的反例工具**

### 2.1 原文（`skills/pascal-3d/SKILL.md`）

> An HTTP success, a tool response with `isError: false`, or a non-empty scene ID **does not by itself prove the requested result**. For example, `export_glb` currently returns a structured `not_implemented` status in the open-source headless MCP server. **Report that as unsupported; do not claim a file exists.**

> Call `verify_scene`: schema validity (`valid`, each `schema_invalid` with its node and path) and practical scene issues.
> → Resolve relevant reported issues **or state them plainly**.

### 2.2 三条可直接抄的执行规则

| # | 规则 | 德勤落点 |
|---|---|---|
| 1 | **成功判定必须由独立校验工具出具**，不能由写操作自己的返回码出具 | → 德勤 `artifacts` 表的 `verified_by` 必须是**另一个执行器**，不能是产出者自报（接 solidworks 的 worker 侧取证） |
| 2 | **不支持的能力要返回结构化 `not_implemented`**，不许假装成功、不许声称文件存在 | → 德勤能力声明加 `implemented: bool` + `status: not_implemented`；**执行器缺能力时应明确报错，而不是静默降级** |
| 3 | **未解决的问题要么修掉，要么明说**（"state them plainly"） | → 德勤 `artifacts` 表的 `unconfirmed` 清单（solidworks 已有此设计）→ 升级为**必填字段** |

### 2.3 ⭐ 更狠的一条：**「不许把画面当结论」**
> `view_scene` … It returns **a picture, not measures**: take sizes and counts from the tools.

→ 渲染图**只是给人看的**，尺寸和数量必须从确定性工具取。
→ **这是「模型只消费输入、不出具结论」的物理域版本**——但注意：这里防的是**Agent 自己拿截图当数据**，与我们防的「模型自证通过」是同一族问题的两个方向。

---

## 3. ⭐⭐ 效果分级（read / propose / write / simulate / act）——权限模型的第五代

这是本篇对德勤最有价值的**单条**设计。

### 3.1 原文（`DECISIONS.md` E-027 第 12 条）

> **(12) effects are classed (read, propose, write, simulate, act) and gated on every surface without convenience exceptions**: the host still decides what it offers (E-016) but **never lets a key exceed its classes**, and `act` needs a person's grant and a passing simulation on the current release.

### 3.2 与我们见过的四代模型对比

| 代 | 来源 | 粒度 | 缺什么 |
|---|---|---|---|
| 1️⃣ 布尔能力堆 | 德勤 `AgentCapabilities` 草案 | 布尔字段 | 答不了「能不能接上我的产物」 |
| 2️⃣ 权限模式三档 | Cua `standard`/`bounded`/`unrestricted` | 进程级 | 是**模式**不是**能力**；一个模式覆盖所有工具 |
| 3️⃣ 宿主固定档位 | Forma `forma-server` 硬化 | 进程级参数 | 同上 |
| 4️⃣ 类型化产物契约 | Forma `kind`/`requires` | 产物类型 | 不管**副作用强度** |
| **5️⃣ 效果分级** | **Pascal E-027(12)** | **每个操作** | ✅ 把「副作用强度」变成**逐操作的一等属性** |

**关键洞察**：Cua/Forma 的档位是**进程级**的（整个 daemon 一个模式），而 Pascal 的分级是**逐操作**的（106 个工具每个都有注解）。
→ 一个执行器可以同时暴露「只读工具 + 一个 write 工具 + 一个 act 工具」，而宿主可以**只放行前两类**。这比「整个进程一个档」精确一个数量级。

### 3.3 落地形态：106 个工具逐个标注，且**每个注解都要写理由**

实测 `plugin-evals/tool-annotation-justifications.json`：

```json
{
  "name": "add_column",
  "annotations": { "readOnlyHint": false, "destructiveHint": true, "openWorldHint": false },
  "justifications": {
    "readOnlyHint": "Creates or rebuilds a column in the active scene.",
    "destructiveHint": "Rebuilding can replace the geometry of an existing column.",
    "openWorldHint": "Uses the active scene and configured artifact store."
  }
}
```

**实测分布（106 个工具）**：

| 组合 | 含义 | 数量 |
|---|---|---|
| `(read=F, destructive=T, openWorld=F)` | 破坏性写 | **41** |
| `(read=F, destructive=F, openWorld=F)` | 增量写 | 31 |
| `(read=T, destructive=F, openWorld=F)` | 只读 | 27 |
| `(read=F, destructive=T, openWorld=T)` | 破坏性 + 触达外部世界 | 3 |
| `(read=T, destructive=F, openWorld=T)` | 只读 + 触达外部世界 | 2 |
| `(read=F, destructive=F, openWorld=T)` | 写 + 触达外部世界 | 2 |

**三条注解的语义**：
- `readOnlyHint` —— 只读
- `destructiveHint` —— 会破坏/覆盖既有状态（注意：`add_column` 这种"创建"也标 destructive，因为**重建会替换已有柱子**）
- `openWorldHint` —— 会触达系统外的实体（外部文件、照片分析、Hosted API）

> 📌 **德勤落点**：
> **能力声明应该长成「逐操作的三元注解 + 每条注解的书面理由」，而不是一串布尔字段。**
> 理由字段是关键：**它让「为什么这条是破坏性的」变成可评审的文本，而不是拍脑袋的 flag**。
> 而且它直接可以映射到 MCP 官方规范（`readOnlyHint` / `destructiveHint` / `openWorldHint` 是 MCP tool annotations 的标准字段）——**我们如果自己造一套，接 MCP 生态时就得翻译**。

### 3.4 关键约束：**"never lets a key exceed its classes"**

> the host still decides what it offers (E-016) but **never lets a key exceed its classes**

→ **凭据的能力 ⊆ 它能触达的操作的最低要求**。
→ 这比德勤现在的「内核管权限、模型管调用」更进一步：**内核在授权时按操作类别裁剪凭据，而不是给一把万能钥匙再指望调用方守规矩**。

---

## 4. ⭐ 插件自带 Agent 工具（E-016）——「每个执行器自带契约」的正面样本

> **E-016 Plugins own their agent tools** (owner, 2026-10-10). A plugin's agent tools ship with the plugin, not in core: contracts as a `PluginAgentTools` in its `./agent-tools` export (zod only, like `core/agent-tools`, and **versioned by the plugin**), pure operations as an `AgentOperations` in `./agent-operations`, browser execution and cards as a `PluginChatExtension`. The `Plugin` manifest does not change (E-014), and **one contract still serves both surfaces**. **Contract annotations are hints: the host decides which tools are offered, to whom, and with what authority.**

### 4.1 与德勤执行器抽象层的对应关系

| Pascal | 德勤对应物 |
|---|---|
| `Plugin`（节点类型 + 面板 + 参数） | **执行器插件/适配器** |
| `PluginAgentTools`（zod 契约，随插件版本） | **`AgentCapabilities` 的类型化版本** |
| `AgentOperations`（纯无头操作） | **执行器的确定性操作层** |
| `PluginChatExtension` | 交互式扩展 |
| 「一个契约服务两个表面」 | **一份契约同时供 MCP 与 CLI**（Pascal E-028） |

### 4.2 三条可直接抄的细节

1. **契约是 zod-only、纯类型、可独立 import**（`contracts-purity.test.ts` 强制）→ **契约层不许依赖实现**。德勤的执行器接口定义应当如此。
2. **注解只是 hint，宿主决定给谁、什么权限** → **能力声明 ≠ 授权**，两者分离。这跟我们「布尔能力堆 vs 权限档」的混乱正好对上。
3. **插件的版本化跟着插件走** → 契约版本与执行器版本绑定，改契约就是改插件版本。

---

## 5. ⭐ E-028：CLI 优先给编码 Agent，MCP 给受治理访问

> **E-028 CLI first for coding agents, MCP for hosted and governed access.** A coding agent in a repository works through **bundled docs, typed TypeScript calls and the `pascal` CLI**. MCP serves **hosted and governed agents** (the scene agent, building agents, robot harnesses on scoped keys), local and hosted, **stateless, with handles**. Tool results reuse the CLI's JSON, so **one skill serves both**. The default MCP tool set **shrinks to about a dozen grouped by job, with tool search for the rest** …

### 5.1 为什么这条对德勤重要

我们前面抄的三条（Forma 的 4 工具 / solidworks 的 66 工具 / Pascal 的 106 工具）其实指向同一个结论：**工具数是上下文成本**。
但 Pascal 给了**分层的答案**：

| Agent 类型 | 接入面 | 理由 |
|---|---|---|
| 仓库里的编码 Agent（Claude Code / Codex / Cursor） | **CLI + 随包文档 + 类型化调用** | 它已经有 shell 和文件，**不需要 MCP 的工具 schema 成本** |
| 受治理的 Agent（场景 Agent / 机器人 harness / scoped key） | **MCP** | 需要**作用域密钥 + 无状态 + 句柄** |
| 冷门操作 | **tool search** | 按需拉取，不常驻上下文 |

> 📌 **德勤落点（这条建议写进内核方案）**：
> **不要默认所有 Agent 都走 MCP。**
> - 我们的编排内核（自己写的 Agent）→ **CLI + 类型化调用**，工具 schema 一个 token 都不花；
> - 外部/客户侧 Agent → **MCP + scoped key**；
> - MCP 工具面**必须分组**（按 job），**默认只暴露核心的一打**，其余走检索。
>
> 这与 solidworks 的「66 工具 → discovery 模式只露 3 个检索入口」、Forma 的「4 工具 723 token」是同一族解法，**但 Pascal 是唯一明确说清「CLI 优先」并且把两种表面统一到同一份 JSON 契约的**。

### 5.2 附带一条：E-029 操作注册表

> **E-029 The operation registry is the single source of every surface.** Each operation is defined once: id, summary, input and output schemas, **effect class**, error codes, examples run in CI, and whether it is long-running … The TypeScript call, CLI command, MCP tool, HTTP route with its OpenAPI entry and the bundled doc page are **generated from it**, so a change is made once.

→ **一个操作定义 → 5 个表面自动生成**。德勤若要同时支持 CLI / MCP / HTTP / 文档，这是唯一能避免漂移的做法（对应 T3 Code 的 `ProviderAdapter` 范式，但更彻底）。

---

## 6. ⭐ 效果分级 + 沙箱 + 隔离：E-018 「Agent 计算跑在场景副本上」

> **E-018 Agent computation runs on a scene runtime.** Agent operations can compute on a **detached copy** of the scene as well as on the editor's store, with the same result: a scene store owns its history environment, so a second store **never reaches the editor's commits, history or subscribers**; ids come from a **synchronous allocator scope** (`effectIds` makes a recomputation **mint the same ids**); every derived write a saved document owes settles synchronously in `reconcileDocument`; shared operations select what they read (`queryNodes`), so **the recorded dependencies are precise**; and a patch reaches the live scene only through `applyPatchWithDependencies`'s check.

### 6.1 三条德勤立刻能用的

| # | 机制 | 德勤落点 |
|---|---|---|
| 1 | **在副本上算，验证通过才落到 live scene** | → **attempt fencing 的第四种实现**：不是「比对 attempt_id」，而是「**先在隔离环境算，出结果前必须过依赖检查**」。德勤内核可加 `runtime.detach()` |
| 2 | **`effectIds` 让重算产生同样的 id** | → **确定性重放**：同样的输入 → 同样的 id → 同样的 receipt → 可比对、可 diff。缺口 F 的「验收绑定具体提交」多了一种绑定对象 |
| 3 | **`queryNodes` 精确记录依赖** | → 精细化失效/重算：只有依赖被改的产物才需重建（Forma 的 `receipt:"changed"` 是同一思路的粗粒度版） |

### 6.2 更狠的：E-020「文档是记录，运行时世界是编译后即弃」

> **E-020** (proposed default, 2026-11-29). The document graph stays the authority: versioned, cited, changed only through the scene authority. A runtime world (transforms, velocities, colliders, joint, sensor, battery and task state on a fixed tick) is **compiled from a version of it** through the world bundle, which is **derived and cached, never edited by hand, and the same bytes for the same input**; **the runtime world is thrown away after the run**. Nothing crosses back except captures and statements: a simulated robot that finds a door too narrow **raises a statement on a branch, it does not edit the door**. Robot poses over time, joint state and telemetry **never enter scene JSON**.

→ ⭐ **这是德勤 Physical AI / NemoClaw 最该抄的一条**：
> **「记录」与「运行时」严格分层：物理仿真的中间态不写回事实库，只以「陈述（statement）」回写。**
> 德勤交付物理智能时一定会遇到「仿真跑出来的位姿/遥测要不要进项目档案」的争议——Pascal 给出了答案：**不进；只回写可举证的陈述**。
> 这和 HALO 的「训练数据不进交付物」、DSH 的「context steward checkpoint」是同族思路：**运行时状态 ≠ 事实记录**。

⚠️ 注意 E-019/E-020~E-027 明确标注 **"awaiting owner approval" / "proposed default"**——**这些是提案，不是已实现**。汇报时不能说成已有能力。

---

## 7. ⭐ 诚实边界声明：`VALIDATION.md` 是德勤交付物的模板

这是本篇最容易被忽视、但对德勤**最实用**的部分。

### 7.1 它的做法

`skills/VALIDATION.md` 每个 bundle 一节，结构固定：

```
Bundle 0.1.9 Cursor startup repair candidate
  → 候选包源码版本 / 已发布包版本 / 两个 skill 的 metadata 版本 / 记录日期
  → 这个候选修了什么（含根因）
  → 实际跑了哪些检查（具体命令 + 断言数）
  → 明确的否定边界：
    "These are bounded local checks, not a full furniture task cohort,
     hosted-key success, or marketplace release of this candidate."
  → 精确哈希：merged commit sha / release tag / 三个文件的 SHA-256
```

### 7.2 三条可直接抄的写法

| # | 写法 | 原文示例 |
|---|---|---|
| 1 | **每条结论后面跟一句「这不能证明什么」** | "…do not establish submission, review, approval, or listing in Anthropic's community or official marketplace; ClawHub, OpenAI, or npm publication; external installation; a new native task cohort; adoption; or retention." |
| 2 | **区分「已验证 / 候选 / 未做」三种状态**，用不同的动词 | "Candidate source: **0.1.9**. Latest released package source: **0.1.8**." |
| 3 | **发布物带精确哈希 + 明确说「包安装 / 任务完成 / 上架是三件不同的事」** | "Package installation, native task completion, and public directory listing are **separate results**." |

→ 📌 **德勤落点**：
> **我们的交付物报告也应该有这一段。**
> 现在德勤交付说明容易滑向「我们做了 X，效果是 Y」；
> Pascal 的写法是「我们做了 X（附哈希/命令/断言数），**这不证明 Z、Z、Z**」。
> 客户安全评审时，**主动划定边界比被追问才划界更可信**。

### 7.3 附一条：skill metadata 里的诚实字段

```yaml
metadata:
  version: "0.1.0"
  source-reviewed: "2026-09-08"
  native-host-validation: "source-hash-recorded-separately"   # ← pascal-3d
  native-host-validation: "package-checks-only"                # ← furniture-fit
```

→ **每个 skill 自己声明「我在真机上验证过没有」**，且两种值都合法（`package-checks-only` 不算失败，只是不声称）。
→ 德勤的 skill 目录可以照抄这个字段：**「来源审查日期」+「本机验证程度」**。

---

## 8. 对德勤的建议动作

### P0 —— 抄两条进内核 v0.1

1. **效果分级取代布尔能力堆**（第 3 节）：
   `AgentCapabilities` 从「布尔字段」改为「**逐操作的三元注解 + 每条注解的书面理由**」，并采用 MCP 标准字段名（`readOnlyHint` / `destructiveHint` / `openWorldHint`）以便生态互通。
   同时加一条内核硬约束：**凭据能力 ⊆ 操作类别要求**（"never lets a key exceed its classes"）。
2. **架构不变量清单升级为四段式**（第 1 节）：
   内核的每条不变量写成 `决定 · Why · Enforced（真实检查入口） · Revisit`。
   **填不出 Enforced 的条目，要么补强制，要么降级为「约定」**。

### P0 —— 验收链加两条硬规则（第 2 节）

3. **成功判定必须由独立校验器出具**，不能由写操作自己的返回码出具（`verified_by` ≠ 产出者）。
4. **不支持的能力必须返回结构化 `not_implemented`**，不许静默降级、不许声称产物存在。

### P1 —— 三条

5. **CLI 优先原则**（第 5 节）：自己写的编排 Agent 走 CLI + 类型化调用（工具 schema 成本为 0）；外部 Agent 走 MCP + scoped key；MCP 工具面按 job 分组，默认只暴露核心一打，冷门走检索。
6. **运行时隔离与记录分层**（第 6 节）：加 `runtime.detach()`（副本上算 → 过依赖检查 → 才落 live）；**物理仿真的中间态不回写事实库，只回写可举证陈述**（E-020）—— 这条直接对应德勤 NemoClaw Physical AI。
7. **交付物报告加「这不能证明什么」段**（第 7 节）+ skill metadata 加 `source-reviewed` / `native-host-validation` 两字段。

### P2 —— 可在本机做的实测

- 主仓是 TypeScript + Bun，`bun install && bun dev` 可在本机跑起来（Linux 无 GPU 也能跑，`--no-sandbox` Chrome 已在本机可用）。
- **但 skills 尚未在 ClawHub / OpenClaw 发布**（等授权发布者接受 MIT-0 条款）→ `openclaw skills install @pascalorg/pascal-3d` 目前**装不了**。
- 可做的最小实测：接 MCP → `verify_scene` / `apply_patch` → 看 `graph hash` 与 `node count` 的实际形态，验证「receipt 绑定」这套能不能落到德勤的 `artifacts` 表。
- ⚠️ 注意本机 Chrome 是 `attachOnly` 模式、无 DISPLAY（仅 Xvfb :2），跑浏览器端需 `DISPLAY=:2`。

---

## 9. 一句话结论

> **Pascal Editor 的价值不在「AI 能画建筑」，而在它把「怎么让一个软件对 AI 友好」写成了一份可执行、可评审、可强制执行的规范。**
> **可抄**：① 四段式架构不变量（决定·Why·**Enforced**·Revisit）② **逐操作效果分级 + 每条注解的书面理由**（取代布尔能力堆）③ 「工具成功≠任务完成」的强制验收链 + `not_implemented` 诚实返回 ④ CLI 优先 / MCP 分层 ⑤ 副本上算 + 记录与运行时分层 ⑥ **交付物报告的「这不能证明什么」段**。
> **不可抄**：建筑领域本体（IFC/BIM/机电）；它的代码可以抄（MIT），但抄代码不如抄规范。
> **对德勤**：这是「**内核不做模型判断**」的第四个独立印证，也是**第一次看到有人把「诚实的边界声明」当成工程制品来做**——这一点比任何一条技术细节都更值得学。

---

## 10. 核验记录

- GitHub API：`pascalorg/editor`（★26,016 / fork 3,251 / TypeScript / MIT / 建仓 2025-10-16 / 推送 2026-12-05 / 50 open issues / topics 19 个）
- GitHub API Contents（raw）：`README.md`(16,018 B)、`DECISIONS.md`(31,755 B)、`docs/architecture.md`(9,539 B)、`skills/README.md`(14,172 B)、`skills/VALIDATION.md`(27,834 B)、`skills/pascal-3d/SKILL.md`(28,792 B)、`skills/furniture-fit/SKILL.md`(20,472 B)、`packages/mcp/src/tools/{annotations,patch-guards,apply-patch,honest-patch-guard}.ts`、`plugin-evals/tool-annotation-justifications.json`(61,798 B)
- GitHub API：`kruschdev/pascal-plugin-furnishings`（★5 / MIT / TypeScript / 建仓 2026-11-29，release v0.1.0→v0.3.0）、`kruschdev/pascal-mep-kernel`（★2 / MIT）
- npm registry：`@kruschdev/pascal-plugin-furnishings` latest=0.2.1（MIT）、`@pascal-app/cli` latest=1.1.6（MIT）
- 小红书原帖（浏览器 + CDP 抓取，含 4 张配图转录）：note_id `6b14aeaa000000001401b918`，作者 NOTE YANG
- 原帖存档：`2-Areas/小红书/2026-12-06 - 2.6万Star AI原生建筑设计软件 Pascal Editor.md`（配图 `2-Areas/小红书/images/2026-12-06_PascalEditor_0{1..4}.jpg`）
