---
title: Sculta 更新 —— 改名（Forma → Sculta）+ 补上部分 B-rep + 数据刷新，与德勤落点修订
date: 2026-12-11
type: research-note
subject: github.com/wrong-nebula/sculta（原 wrong-nebula/forma / GPL-3.0-or-later / Rust / ★17,797 / 2026-12-02 建仓 / v0.4.6）+ 公众号《Agent 专用的 3D 建模引擎！》(开源星探, 2026-12-04)
tags:
  - 德勤项目
  - AI-Agent
  - 3D建模
  - CAD
  - B-rep
  - 执行器抽象层
  - 约束解码
  - 上下文预算
  - 开源许可
status: 已核验（GitHub API + README + docs/reference/language-and-formats.md + releases + npm registry）
related_notes:
  - 2026-12-06 - Forma - Rust 无头 3D 引擎（1.7MB）与德勤执行器契约 能力声明 产物 receipt 的落点.md
  - 2026-12-04 - CadAgent（FreeCAD 插件）分析 - ReAct 循环 × 快照回滚 × 分级质量门禁与德勤内核的同构与分歧.md
  - 2026-12-03 - solidworks-automation-skill - Agent 驱动桌面 CAD 自动化与「工具成功≠任务成功」验收范式.md
  - 2026-12-06 - Pascal Editor - AI 原生建筑设计软件与德勤执行器契约落点.md
  - 2026-12-10 - Visualize - 3D-2D 原理可视化课件与德勤双盲独立审查 哈希锁验收范式.md
---

# Sculta 更新 —— 改名 / B-rep / 数据刷新

> **一句话**：这个项目 9 天内从「Forma」改名成「**Sculta**」，并**补上了部分真正的 B-rep**（STEP AP214 解析曲面，已与 OpenCASCADE 8.0 对拍）。
> 好消息是它印证了我们抄过的执行器契约路线，**并且新增了一个我们还没抄的强手段：GBNF 约束解码**。
> 坏消息是：**星数从 9.9K 涨到 17.8K、open issues 从 141 涨到 243、作者仍是匿名** → **单点风险在放大，不是缩小**。
> 许可**没有**变：**GPL-3.0-or-later**。

---

## 0. 触发与来源

- 何大人转来公众号链接（无正文）：《**Agent 专用的 3D 建模引擎！开源不到 24 小时就斩获 3.2K Star！**》（公众号「**开源星探**」，2026-12-04 07:36）
- 文章存档：`/root/vault/1-Projects/德勤/物理AI实验室/公众号文章/2026-12-04 - Agent 专用的 3D 建模引擎！开源不到 24 小时就斩获 3.2K Star！.md`
- ⚠️ **这篇文章用的是旧名 `forma` / `forma-3d` / `Forma-Pipe` / 「723 token」口径 → 全部已过时**，本篇是修订版事实源。
- 前序核验笔记（2026-12-06，本篇是它的**更新**）：`2026-12-06 - Forma - Rust 无头 3D 引擎（1.7MB）与德勤执行器契约 能力声明 产物 receipt 的落点.md`

---

## 1. 事实卡（2026-12-11 实测）

| 项 | 值 | 核验方式 |
|---|---|---|
| 仓库 | **`github.com/wrong-nebula/sculta`**（旧 `wrong-nebula/forma` → 301 重定向到 repo id **1481116531**） | GitHub API |
| 描述 | `A 1.2 MB pure-Rust 3D modeling engine for AI agents, an independent alternative to headless Blender: B-rep modeling, CLI, and MCP server` | GitHub API |
| ★ / fork / open issues | **★17,797 / 1,426 / 243**（12-06 时为 9,936 / 792 / 141） | GitHub API |
| 许可 | **GPL-3.0-or-later**（不变；v0.4.2 release note 明写 "Switch license to GPL-3.0-or-later"） | API + releases |
| 语言 / 架构 | Rust / 6 crate workspace | README |
| 版本 | **v0.4.6**（2026-12-07 发布） | releases |
| 建仓 / 最后推送 | **2026-12-02** / 2026-12-10 | API |
| topics | `3d · 3mf · ai-agents · cad · gltf · mcp · rust · step` | API |
| 体积 | README：**~1.7–1.8 MB native / ~0.8–0.99 MB WASM**；仓库描述仍写「1.2 MB」 | README vs API（**两处仍不一致**） |
| npm | **`sculta-3d` v0.4.6**（2026-12-07 13:48）；`forma-3d` 停在 **v0.4.6**（同日 06:26）= **遗留别名，不再更新** | npm registry |
| 二进制名 | `sculta` / `sculta-mcp` / `sculta-server`（原 `forma` / `forma-mcp` / `forma-server`） | README |
| DSL | **Sculta-Pipe**（原 Forma-Pipe） | README |
| MCP 表面 | 4 工具（`eval` / `inspect` / `tx` / `export`），预算 **900 `o200k` tokens**（旧文档的 723 口径仍在 → 不一致仍在） | README |

### 同门仓库许可复核（2026-12-11）

| 仓库 | 作用 | ★ | API `spdx_id` | 结论 |
|---|---|---|---|---|
| `wrong-nebula/sculta` | 几何 / CAD 导出 | 17,797 | **GPL-3.0** | 🟡 黄灯（copyleft） |
| `wrong-nebula/jolteon` | 纯 Rust/WASM 无头渲染 | 201 | MIT | ✅ 绿灯 |
| `wrong-nebula/bonedry` | 绑定 / 运动学 / 程序化动画 | 94 | MIT | ✅ 绿灯 |
| `wrong-nebula/hullyeah` | 扫描 / 网格调理 / QEM 减面 | 57 | `NOASSERTION` | ✅ 绿灯（12-06 已逐字读正文：MIT-or-Apache 双许可；**GitHub 识别不了双许可**） |
| `wrong-nebula/caulker` | CSG 笔刷级架构 | 7 | `NOASSERTION` | ✅ 绿灯（同上） |

> ⭐ **第二次印证「不能信 GitHub API 的 license 字段」**：双许可仓库一律报 `NOASSERTION`。德勤选型纪律不变：**逐仓库读 LICENSE 正文**。

---

## 2. ⭐ 本轮最大变化：它**补上了部分 B-rep**

README 原话（2026-12-11 快照）：

> native `.glb` (PBR factors + generated LSCM UVs), **analytic B-Rep ISO 10303-21 `.step` AP214** (lifts `PLANE`, `CYLINDRICAL_SURFACE`, `CONICAL_SURFACE`, `SPHERICAL_SURFACE`, and `TOROIDAL_SURFACE` with exact `LINE`/`CIRCLE`/`ELLIPSE`/C¹ `B_SPLINE_CURVE` edges, **verified against OpenCASCADE 8.0**, with **automatic watertight planar-facet fallback** for deformed/imported meshes)

`docs/reference/language-and-formats.md` 的格式矩阵写得更精确：

> `STEP AP214` → **No in core (opt-in `sculta-cad` crate)** → Yes (`--out`, `--scene`) → Lifts analytic B-Rep surfaces … **on tagged primitives/booleans**, and **falls back to watertight planar facets on untagged, imported, or deformed meshes**; supports multi-solid `--scene`.

### 这对德勤意味着什么（修订 12-06 的结论）

| | 12-06 旧结论 | 12-11 修订 |
|---|---|---|
| 几何内核性质 | 多面体网格（polyhedral），`.step` faceted | **混合**：打标图元/布尔结果 → **解析 B-rep**；未打标 / 导入 / 变形 → **平面 facet 回落** |
| 能否说「替代 solidcore」 | ❌ 不能 | ⚠️ **仍不能**——因为回落路径存在，且 solidcore 是纯 B-rep；但「没有解析曲面」这句必须删 |
| 德勤四层栈定位 | 平行的第五条路线（网格优先） | 仍是第五条路线，但**多了 B-rep 出口**，离 L1 更近一格 |
| 汇报口径 | 「用网格精度换确定性」 | 「**打标几何可出解析 STEP（已对拍 OpenCASCADE），导入/变形几何回落到水密平面 facet**」——**要报两种口径，不能只报好的那种** |

> 📌 **「同一项目里两种精度口径并存」这件事本身值得记**：它正是**交付物口径纪律**的又一个实例——**报告必须按产物路径分档报数，不能取最好的一档当全局结论**。

---

## 3. ⭐⭐ 新增能力：GBNF 约束解码（我们还没抄的强手段）

README 原文：

> **Constrained-decoding grammar:** [`grammar/sculta_pipe.gbnf`](grammar/sculta_pipe.gbnf) (`sculta spec --gbnf`)

**含义**：模型不是「被提示要写合法 DSL」，而是**解码期就只能吐合法 DSL** → 语法错误、参数类型错、未知算子**从模型侧彻底消失**。

→ **德勤落点（新，且我认为这是本轮最值钱的一条）**：
> **缩小「合法空间」，比缩小「描述空间」更有效。**
> 我们此前的收敛手段是「工具少 + schema 小 + 预算硬上限」（内核下限清单里的上下文预算那条），那是在**缩小描述空间**。
> 约束解码是在**合法空间**上动手：**把执行器调用协议做成可约束解码的语法**（Hermes / DSH 的执行器调用 JSON → JSON-Schema 或 GBNF），让「Agent 调错接口 / 传错参数」从 prompt 祈祷变成**结构上不可能**。
> → 直接写进内核下限清单，作为上下文预算条款的**加强版**。

配套的 agent 接入三件套也值得抄：
> `SKILL.md` + `llms.txt` + `AGENTS.md` + `docs/agent-setup.md`，并给一条**自举安装指令**：
> `Run curl -fsSL https://raw.githubusercontent.com/wrong-nebula/sculta/main/docs/agent-setup.md, read all of it, and set up Sculta for me.`

→ **德勤落点**：执行器要能被**客户自己的 Agent 自助装起来**（不是靠我们驻场教）。这是把执行器从「内部工具」变成「**可被客户 Agent 直接消费的产品**」的关键路径。

---

## 4. 其余新增能力（12-06 之后）

| 能力 | 说明 | 德勤关联 |
|---|---|---|
| `features(part)` | **确定性几何事实抽取**：平面、孔/凸台、对称性、最小/p01/中位壁厚、Euler genus `g`，**懒加载缓存** | 与「内核不做模型判断」同族：结论来自确定性代码，不来自模型 |
| `lint` / `--critique` / `inspect({lint:true})` | 零 ML 权重的工艺检查 + 装配两两接触图（`INTERSECTING`/`CONTACT`/`NEAR_GAP`/`DISJOINT`），**干净构建额外 0 token** | 校验器「通过时 0 token」原则再获一例 |
| 跨引擎 goal planner | producer 池：**sculta**(几何/CAD) + **hullyeah**(调理/凸包) + **bonedry**(绑定动画) + **jolteon**(渲染) + RootCause(环境)；「从目标反推产物 → 选 producer → 复用共享前置」 | 与 DSH **Capability Seam** 同构：**能力 = 角色集合，不是单体** |
| 约束/关系放置 | `on(base)` / `align(axis, min|center|max, val)` | 「语义寻址」从「选择器」扩展到「**关系**」 |
| `sculta-server` | opt-in HTTP/1.1 worker crate，`FROM scratch` 镜像 **< 5 MB**，**对核心 CLI/MCP/npm 零影响** | 「每组件独立可部署」样板 |

---

## 5. ⚠️ 风险与边界（诚实报数）

| 项 | 事实 |
|---|---|
| **许可** | **GPL-3.0-or-later**（不变）→ 只能作独立进程试点 + 方法借鉴，**不能链接进闭源交付物** |
| **作者** | 仍是匿名（`wrong-nebula`）→ **单点风险**：无公司、无承诺、无 SLA |
| **成熟度** | 建仓 **9 天**、★17,797、**243 open issues**、v0.4.6 → **热度高但极不成熟** |
| **改名** | 9 天内改名 + npm 包名迁移 + `forma-3d` 遗留别名未标 deprecated → **生态处于半迁移态**，写文档要同时给新旧名 |
| **README 自相矛盾** | 「1.2 MB」（描述）vs「~1.7–1.8 MB」（README）；「723 tokens」（旧文档）vs「900 tokens」（README 表） |
| **数字口径** | 77× 加速 / 3.49× 省 token / 95.5–100% pass rate **全是作者自测**（对照 stock headless Blender 5.3） |
| **B-rep 覆盖不完整** | 只有**打标图元/布尔结果**走解析曲面；导入/变形网格回落 facet |

---

## 6. 德勤落点（修订版结论）

### P0 —— 新增一条内核下限（约束解码）

> **执行器调用协议必须可约束解码**（JSON-Schema / GBNF / 等价的语法约束），
> 让「非法调用」在解码期就不可能产生，而不只是靠 prompt + schema 描述去劝阻。
> 这是上下文预算条款的**加强版**：预算限制**描述空间**，约束解码限制**合法空间**。

### P0 —— 许可口径不变

`sculta` = GPL-3.0-or-later → **独立进程试点 + 方法借鉴**；不进闭源交付物，不链接。
同门 `jolteon`(MIT) / `bonedry`(MIT) / `hullyeah`·`caulker`(MIT-or-Apache) 可作绿灯试点。

### P1 —— 口径纪律（新增一条）

> **同一项目里两种精度/性能口径并存时，报告必须按产物路径分档报数**，不能取最好的一档当全局结论。
> （Sculta：打标几何解析 B-rep vs 导入几何 facet 回落 —— 正是这条的实例。）

### P1 —— agent 自举安装说明书

执行器必须提供「**客户 Agent 可自助安装**」的说明书（SKILL.md + llms.txt + AGENTS.md + 一条 curl 自举指令）。

### 保持不变的抄件清单（12-06 结论继续有效）

`revision` 拒绝陈旧写回 + 失败原子丢弃 + **SHA-256 receipt**（缺口 A/D）· `kind`/`requires` **类型化能力声明**（缺口 E）· **语义选择器**（不许整数索引）· **O(1) 快照事务 + 失败自动回滚** · **校验通过 0 token** · **宿主固定权限档** · **1.7 MB 独立二进制 / <5 MB scratch 镜像**部署。

---

## 7. 一句话结论

> **Sculta（原 Forma）用 9 天证明了「Agent-first 执行器契约」这条路是对的，也证明了它的风险是真的。**
> **可抄**：约束解码（新增）+ 一整套执行器契约（不变）。
> **不可抄**：GPL 代码进闭源交付物；「自测数字」当第三方评测；「1.7 MB」当唯一体积口径。
> **必须改口径**：它不再是「纯多面体」，但**仍不是纯 B-rep** —— 报告时按产物路径分两档说。

---

## 8. 核验记录（2026-12-11）

- GitHub API：`/repositories/1481116531`（改名重定向目标）、`/repos/wrong-nebula/sculta`（★17,797 / GPL-3.0 / v0.4.6 / 243 issues / topics / pushed 2026-12-10）
- GitHub API raw：`README.md`（21,070 B）、`docs/reference/language-and-formats.md`（17,375 B）
- GitHub API：`/releases`（v0.4.6 2026-12-07；v0.4.2 "Switch license to GPL-3.0-or-later"）
- GitHub API：同门 `hullyeah`(★57) / `caulker`(★7) / `jolteon`(★201, MIT) / `bonedry`(★94, MIT)
- npm registry：`sculta-3d` v0.4.6（GPL-3.0-or-later，2026-12-07T13:48Z）、`forma-3d` v0.4.6（2026-12-07T06:26Z）
- 公众号原文：《Agent 专用的 3D 建模引擎！开源不到 24 小时就斩获 3.2K Star！》（「开源星探」，2026-12-04 07:36:00，描述「有人用 Rust 把 Blender 重写到了 1.7MB，专门给 Agent 用。」）
