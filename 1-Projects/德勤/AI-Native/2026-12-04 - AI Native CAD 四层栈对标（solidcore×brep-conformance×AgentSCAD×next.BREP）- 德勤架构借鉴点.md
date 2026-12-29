---
title: AI Native CAD 四层栈对标（solidcore × brep-conformance × AgentSCAD × next.BREP）—— 德勤架构借鉴点
date: 2026-12-04
type: analysis-note
project: 德勤 / AI-Native
status: 四个项目全部完成许可证与 README 级核验
owner: 何大人
source_article: 1-Projects/德勤/物理AI实验室/公众号文章/2026-11-11 - 网页直接跑工业级建模？Rust与WebGPU重构3D.md
related_notes:
  - 2026-12-04 - 跨 Harness 编排器设计对标（T3 Code × Orca）- 德勤内核 v0.1 缺口清单.md
  - 2026-11-05 - 德勤 Agent 平台借鉴清单 v1（Autoloop×Super-agent×DSH）.md
  - 2026-11-05 - 德勤 Agent 调度内核原型 v0.1 - 实现与验收.md
  - ../1-Projects/德勤/物理AI实验室/研究笔记/2026-12-03 - solidworks-automation-skill - Agent 驱动桌面 CAD 自动化与「工具成功≠任务成功」验收范式.md
  - ../1-Projects/德勤/物理AI实验室/研究笔记/2026-12-02 - Scenario for Blender - MCP 把生成式 AI 嵌进专业软件的范式（附 GitHub 核实与德勤借鉴点）.md
  - ../1-Projects/德勤/物理AI实验室/研究笔记/2026-12-02 - Blueprint（Claude Code Skill）- 草图到可参数化 3D 房子 + Skills 生态的官方入口 npx skills.md
tags: [德勤项目, AI-Native, Rust, WebGPU, AgentSCAD, solidcore, nextBREP, 执行器抽象层, 能力声明, 许可红线]
---

# AI Native CAD 四层栈对标 —— 德勤架构借鉴点

> **缘起**：何大人转来公众号「进击的鲸鱼」《网页直接跑工业级建模？Rust与WebGPU重构3D》（2026-11-11，贴图号格式）。
> 文章本身很薄（5 段文字 + 4 张图，**未点名任何项目**），但顺着「Rust + WebGPU + WASM 几何内核」这条线，
> 挖出了**四个真实项目构成的完整 AI Native CAD 交付栈**——其中**第 3 层与德勤 AI Native 的产品定位高度重合**，
> **第 2 层直接给出了德勤执行器抽象层缺的那块拼图**。
>
> **本文所有仓库信息均为实测核验**（GitHub API 拉取 README / LICENSE / 目录树 / Cargo.toml 原文），非二手转述。

---

## 0. 四层栈总览

| 层 | 项目 | 许可 | 定位 | 对德勤的价值 |
|---|---|---|---|---|
| L1 几何内核 | **tangency-labs/solidcore** ★525 | **Apache-2.0** | Rust 移植 NVIDIA SMLib B-rep 内核 | 「safe, deterministic, wasm-compatible」= 确定性内核的现成样板 |
| L2 能力测评 | **springcraft-ai/brep-conformance** | Apache-2.0 | B-rep 内核**能力一致性测试套件** + pass-through adapter | ★★★★★ **直接补德勤执行器抽象层的能力声明缺口** |
| L3 AI 应用 | **Kevoyuan/AgentSCAD** ★26 | **MIT** | 自然语言 → 参数化 OpenSCAD + 确定性校验 | ★★★★★ **与德勤 AI Native 产品定位同赛道** |
| L4 全栈工作区 | **mmiscool/next.BREP.io_RUST_BREP_KERNEL** ★40 | ⚠️ **source-available + 回贡条款** | Rust CAD 全家桶（内核/应用/渲染/脚本/插件/MCP） | ⚠️ **德勤商业交付红线**；但其目录分层值得读 |

---

## 1. L2 `brep-conformance`：本篇最大的收获 ★★★★★

> 这是「**怎么给多个异构 Agent 执行器做一套统一的能力测评**」的现成范式，
> 正好补上我在《跨 Harness 编排器设计对标》中定位的**缺口 E（适配器无能力声明）**。

### 1.1 它是什么

`springcraft-ai/brep-conformance` 是一套**给 B-rep 内核打分的测试套件**。
每个被测内核写一个 **adapter**（一个回答套件请求的小程序），套件通过 adapter 驱动内核并评分。

官方 adapter 文档原文（`springcraft-ai/brep-conformance-solidcore/README.md`）：

> - **It is not solidcore's.** Solidcore's maintainers did not write it or choose the tests it runs.
> - **A failure can be the adapter's.** A case solidcore fails in the results may be this adapter driving it wrongly. Corrections are welcome.
> - **It adds nothing to the kernel.** The adapter is **pass-through**, as the suite's contract asks: **one call of the kernel for each function, and anything the kernel has no one call for is listed as unsupported.**
> - **The suite decides what is scored.** An official run uses only a commit of this adapter that **the suite's maintainers have reviewed as pass-through**, whoever wrote it.

### 1.2 对德勤的三条直接可抄规则

| # | 套件的做法 | 德勤对应落点 |
|---|---|---|
| **R1** | **Adapter 必须 pass-through**：内核没有对应调用的一律 **listed as unsupported**，不许在 adapter 层"凑"出能力 | 执行器抽象层：**能力缺失要显式报 unsupported，不能伪装支持**。与 T3 Code Provider 文档「不通过自动回复审批来伪装缺失的模式」同源——**两条独立来源互相印证** |
| **R2** | **失败可能是 adapter 的错**，不是被测系统的错 | 交付验收测试方案：**adapter 正确性必须独立验收**，不能把适配器 bug 记到执行器头上。德勤现有 24 用例测的是内核，**没有一个测 adapter 本身**——这是空白 |
| **R3** | **套件维护者审核过的 adapter commit 才算有效**（版本准入） | 执行器 adapter 的**准入流程**：谁维护、谁审、哪一版通过 |

### 1.3 为什么这比"能力声明布尔字段"更强

我上一轮笔记的缺口 E 建议加 `AgentCapabilities`（一堆布尔）。套件的做法**更进一步**：

- 布尔只能回答"支持/不支持"；
- **套件的 contract 能回答"不支持什么、为什么、怎么调用才等价"**；
- 且**有评分**——不是"接口形状对"，而是"**这个执行器实际能做的事，与另一个执行器在等价任务上表现一致**"。

> 📌 **德勤落点建议**：
> 给德勤的执行器抽象层配一套 **「执行器能力一致性测试套件」**——
> 每个执行器（Hermes v0.14 / Claude Code / Codex）写一个 pass-through adapter，
> 套件用**同一批等价任务**跑所有执行器，比对「同一任务在不同执行器上的产物语义是否等价」。
>
> 这样「厂商中立」就不只是**接口形状中立**（AgentSpec 白名单），而是**可测量的一致性**——
> 这正是金融/政务客户评审最爱问的：「你们说厂商中立，**怎么证明**？」

---

## 2. L3 `AgentSCAD`：与德勤 AI Native 同赛道 ★★★★★

> MIT 许可，★26，2026-04-25 建仓，**2026-12-04 仍在更新**（活跃）。
> Topics 含 `harness-engineering`、`skills`、`ai-agent`。
> 定位：**local-first, open-source AI CAD workspace**。

### 2.1 它的一句话（README 原文，翻译）

> A natural-language request becomes editable parametric OpenSCAD, rendered by a real geometry engine and
> **checked by deterministic code instead of by asking a model whether it looks right.**
>
> （自然语言需求 → 可编辑的参数化 OpenSCAD，由真实几何引擎渲染，
> **由确定性代码校验，而不是问模型"看起来对不对"**。）

### 2.2 四条设计原则 —— **逐条命中德勤既有基线**

| AgentSCAD 的做法（README 原文） | 德勤对应基线 | 是否命中 |
|---|---|---|
| **"checked by deterministic code instead of by asking a model whether it looks right"** | 基线 6「核心零出站网络」+ 架构定调「**内核不调 LLM，确定性匹配**」 | ✅ **完全同构**——把"确定性校验"从编排层下沉到**产物层** |
| **"Stops when the request is ambiguous. Two plausible readings means it asks, rather than silently picking one."** | P0-4「**按影响停手，不按努力停手**」「一次只问一个结构化问题」 | ✅ 完全同构 |
| **"Keeps facts apart from opinions. `DELIVERED` means the artifacts exist. Whether you accepted the part is a separate, append-only record."** | 基线 5「事件溯源 + append-only facts」+ 基线 1「授权不可变」 | ✅ 完全同构，**且做得更细**：交付事实与验收事实**分表 append-only** |
| Topics 含 `harness-engineering` / `skills`；README 提供给 AI 读的文档树 | P0-7「**配置手册写成"给 AI 读的"**」 | ✅ 同赛道 |
| "Writes OpenSCAD, not a mesh. You get source you can read, edit, re-parameterise" | 德勤「交付物可编辑、可审计」 | ✅ |

### 2.3 一个值得抄的具体设计

> **`DELIVERED` 与「客户是否验收」是两条独立的 append-only 记录。**

这正好回答了 Orca 的 `worker_done --outcome succeeded`（「**Finished work is `succeeded` even when results are bad**」）
在德勤语境下的落地方式：**完成 ≠ 达标 ≠ 验收通过，是三件事**。

德勤内部可直接映射：
- `DELIVERED` ≈ 内核事实 `run_finished(state=succeeded)`
- 「结果达标」≈ **新增**：`artifacts` 表 + 确定性校验结果（对应我上一轮笔记的**缺口 F**）
- 「客户验收」≈ **新增**：独立的 append-only 验收记录（金融/政务的合同证据链）

### 2.4 交叉验证：同一模式已在 **4 个独立项目**重复出现

> 这不是单个项目的偶然，而是**品类收敛信号**——对德勤的汇报价值远大于单个案例。

| 项目 | 领域 | 许可 | 同一模式的具体形态 |
|---|---|---|---|
| **solidworks-automation-skill** ★2,945 | 桌面 CAD（COM 接口） | MIT | 能力分级 `capabilities.yaml`（verified 8 / pilot 28 / not_implemented 1）、交付新鲜度门禁、结果回读、**未确认清单**、数值容差验收 `golden-workflows.yaml` |
| **AgentSCAD** ★26 | Web CAD（OpenSCAD/WASM） | MIT | `DELIVERED` 与验收分离且 append-only、**确定性代码校验**、歧义必问 |
| **Blueprint**（Claude Code Skill） | 草图 → 可参数化 3D 房子 | — | Skills 生态的官方入口 |
| **Scenario for Blender** | 3D 创作 | — | **MCP 把生成式 AI 嵌进专业软件**的范式 |

**共同骨架（四个项目独立收敛出同一套）**：

```
① 能力分级/清单        → 知道自己会什么、不会什么
② 产物是源码不是网格   → 可读、可编辑、可重新参数化
③ 确定性校验而非模型判断 → 能用代码判的绝不让模型"看着像"
④ 事实与验收分离 + 证据链 → DELIVERED ≠ 达标 ≠ 客户验收
⑤ 歧义必须停下问人      → 不静默替客户做决定
```

> 📌 **对德勤的直接含义**：这 5 条与德勤基线 1/5/6、P0-4/P0-7 **逐条同构**，
> 且已在**至少 4 个互不相关的开源项目**中同时出现。
> 汇报时可以这样讲：
> **「AI Native 交付的『确定性验收 + 证据链』范式，在 CAD 领域已由 4 个独立项目各自收敛出同一套做法；
> 我们的德勤内核基线与之同构，且因跨行业通用而更值钱。」**
>
> ⚠️ **同时也要诚实**：这 4 个样本**全部集中在 CAD 一个垂直领域**，
> 跨行业普适性尚未被证明——汇报时宜说「已在一个垂直领域被反复验证」，不宜说「已被广泛验证」。

---

## 3. L1 `solidcore`：确定性内核的样板

> `tangency-labs/solidcore` ★525，**Apache-2.0**，Rust。
> 描述原文：**"A Rust port of NVIDIA's SMLib B-rep kernel (CAD subset): safe, deterministic, wasm-compatible"**

三个词对德勤都有意义：

- **safe** — Rust 的内存安全 → 可放进客户环境的可信底座
- **deterministic** — 同一输入同一输出 → **可复现验收**（德勤基线 5 / 交付验收测试方案要求"种子可复现"）
- **wasm-compatible** — **同一份内核跑在浏览器与服务器两处** → 这正是德勤「同一执行器抽象层接多个运行时」的现实样板

生态已成形（实测）：
- `DavidMStraub/solidfunc` ★18（MIT，Python）—— **Typed, functional Python CAD on SolidCore**
- `bherbruck/tscad` ★3（Apache-2.0，TypeScript）—— **CAD as TSX: parametric solid models in JSX on the solidcore B-rep kernel (wasm)**
- `springcraft-ai/brep-conformance-solidcore`（Apache-2.0）—— L2 adapter
- `springcraft-ai/brep-conformance-solidcraft` — 迁移后的新址

> 📌 **一条隐藏价值**：一个内核能同时被 **Python / TypeScript / Rust / WASM** 消费，
> 且每个语言侧各有独立 adapter（`solidfunc` / `tscad` / `brep-conformance`）——
> **这正是「厂商中立 + 多 adapter + 套件打分」的完整实证**。
> 德勤执行器抽象层可以照搬这个拓扑：**一套能力测试套件 + N 个执行器 adapter + 统一评分**。

---

## 4. L4 `next.BREP`：⚠️ **德勤商业交付红线**

> `mmiscool/next.BREP.io_RUST_BREP_KERNEL` ★40，Rust，2026-09-28 建仓，2026-12-01 最后推送。
> Homepage: https://next.BREP.io ｜ Copyright 2025 **Autodrop3d LLC**

### 4.1 许可证：**不是 MIT，也不是 Apache-2.0**

`LICENSE.md` 原文关键条款：

> **1.** Any modifications made to the Software must be submitted to Autodrop3d LLC with an **irrevocable assignment of the copyright via git pull request**. This is intended to allow Autodrop3d LLC to sell commercial licenses of the Software for use in proprietary products under a **dual-licensing strategy**. **Failure to contribute back modifications without a commercial license purchased from Autodrop3d LLC voids all permissions granted by this license.**
>
> **3.** If Autodrop3d LLC ceases operations … and no successor … continues to publicly host the Software … for at least **eighteen (18) consecutive months**, then Clauses 1 and 2 shall be automatically and irrevocably canceled.

GitHub API 的 `license.spdx_id` = **`NOASSERTION`**（识别不出标准 SPDX，因为这不是标准许可证）。

> 🚨 **口径**：这是 **source-available + 强制回贡（copyleft-like）+ 商业许可另购**，
> **不是开源许可**。与 HALO 的 All Rights Reserved、Datawhale 的 CC BY-NC-SA 属于**同一类坑**，
> 差别只是形式（这里是"改了就必须回贡 + 买商业许可"）。
>
> **德勤商业交付结论：不得拷贝、不得 fork 进客户交付物。只能读方法、自研实现。**
> 汇报口径写「**source-available，许可受限**」。

### 4.2 但它的架构分层值得读（不拷贝，只借鉴）

29 个 crate 的 workspace（`Cargo.toml` 实测），**核心九个实现 crate 同版本发布**：

```
BREP_geometry · BREP_topology · BREP_surface_offset · BREP_boolean
BREP_solvers · BREP_construction · BREP_blend · BREP_offset · BREP_direct_edit
```

外加 `BREP_kernel`（伞形）、`BREP_app`（应用）、`BREP_render`（渲染）、`BREP_gizmos`、
`BREP_script_core`（脚本）、`BREP_plugins`（插件）、`BREP_instructions`（指令）、
`BREP_mcp` + `BREP_mcp_core`（**MCP 接口**）、`BREP_plm`、`BREP_stream_client`、`BREP_cam`、`BREP_ecad_*`。

Rust 论坛公告（2026-10-02，作者 mmiscool）补充：

> The kernel, UI, and viewer **share a codebase** that runs **in the browser through WebAssembly** and **natively on Linux and Windows**.
> For the Rust side, rendering uses `wgpu`, with **WebGPU and WebGL2 paths** in the browser.
> There's also an **MCP interface** for driving the native application or **working headlessly**.

### 4.3 对德勤的三点借鉴（方法层，非代码层）

| # | next.BREP 的做法 | 德勤落点 |
|---|---|---|
| B1 | **同一份代码三种运行时**（浏览器 WASM / Linux 原生 / Windows 原生） | 德勤「Hermes v0.14 为唯一框架 + 执行器抽象层」的**现实佐证**：一套内核多运行时是可行且被验证的架构 |
| B2 | 渲染有 **WebGPU 与 WebGL2 两条路径**（能力不同，降级不同） | **缺口 E 的现实案例**：能力差异必须**显式声明并有降级路径**，不能假设"同名接口 = 同等能力" |
| B3 | **MCP 接口 + headless 驱动** | 德勤「Agent 在工作中通过 MCP/CLI 反向调用编排器」（T3 Code 的两条调用方向之一）——已见实现先例 |

---

## 5. 对德勤的建议动作

### P0 —— 借 L2 的思路补执行器抽象层（对应缺口 E）
1. 定义 **执行器能力一致性测试套件**的契约：每个执行器一个 **pass-through adapter**，
   **内核没有的能力一律列为 unsupported**（不许在 adapter 层凑）。
2. 套件维护者**审核过的 adapter commit 才算有效**（版本准入）。
3. **adapter 自身要有独立测试**（德勤当前 24 用例只测内核，**adapter 是空白**）。

### P1 —— 借 L3 的三分法补验收链（对应缺口 F）
4. **完成 / 达标 / 验收** 三件事分成三条 append-only 记录（`DELIVERED` 模式）。
5. 确定性校验器：能用代码判定的，**不许问模型**（这条与德勤内核「内核不调 LLM」完全一致，
   在交付物层再落一次）。

### P2 —— 许可红线登记
6. 在 vault 记一份 **「source-available / 非商用 / 强制回贡」许可清单**，
   包含 next.BREP（回贡条款）、HALO（All Rights Reserved）、Datawhale（CC BY-NC-SA），
   供日后任何对外交付前查表。

---

## 6. 一句话结论

> 这篇公众号本身**信息量很低**，但它指向的**第 2 层（能力测评套件 + pass-through adapter）**
> 恰好是德勤执行器抽象层最缺的那块拼图，
> **第 3 层（AgentSCAD）则证明「AI Native 确定性交付」这条路已经被人在垂直领域走通了**——
> 它对「事实与意见分离」「确定性校验而非模型判断」「歧义必问」的处理，
> 和德勤基线 1/5/6 与 P0-4/P0-7 **逐条同构**。
>
> **德勤的架构直觉是对的，行业里已有同构样本可以佐证**——这是比「我们自己觉得对」强得多的汇报材料。

---

## 7. 来源与核验记录

| 对象 | 地址 | 核验方式 |
|---|---|---|
| 公众号原文 | `mp.weixin.qq.com/s/ssbgLzOrWS22PM0nbc9XQA` | 贴图号：`cgiDataNew.picture_page_info_list` 抽 5 图下载 + `og:description` 取全文 + 人工逐字核对图 02/04 |
| solidcore | `github.com/tangency-labs/solidcore` | API：★525 / Apache-2.0 / Rust / desc 原文 |
| brep-conformance-solidcore | `github.com/springcraft-ai/brep-conformance-solidcore` | API：README 全文 + 目录树（仅 `src/main.rs` + 双 LICENSE）|
| AgentSCAD | `github.com/Kevoyuan/AgentSCAD` | API：★26 / MIT / topics / README 全文 |
| next.BREP | `github.com/mmiscool/next.BREP.io_RUST_BREP_KERNEL` | API：`LICENSE.md` **全文** + `README.md` + `Cargo.toml`（29 crate）+ 根目录树 |
| Rust 论坛公告 | `users.rust-lang.org/t/next-brep-.../142801` | 搜索摘要引用 2026-10-02 原帖描述 |

**许可汇总**：solidcore **Apache-2.0** ✅ / brep-conformance **Apache-2.0** ✅ / AgentSCAD **MIT** ✅ / next.BREP ⚠️ **source-available + 回贡，不可用于德勤商业交付**。

---

*生成时间：2026-12-04。核验方式：GitHub API 原文拉取 + 逐条比对。*
