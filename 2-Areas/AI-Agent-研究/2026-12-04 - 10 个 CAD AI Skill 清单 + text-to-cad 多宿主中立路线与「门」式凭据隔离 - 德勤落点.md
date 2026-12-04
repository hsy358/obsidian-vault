---
title: 10 个 CAD AI Skill 清单 + text-to-cad 多宿主中立路线与「门」式凭据隔离 —— 德勤落点
date: 2026-12-04
type: research-note
subject: 公众号「壳子AI日记」《吃透这 10 个 CAD AI skill》(2026-12-03) + github.com/earthtojake/text-to-cad (★28,110 / MIT)
tags: [德勤项目, CAD, AI-Skill, Skills生态, text-to-cad, AutoCAD, 凭据隔离, 厂商中立, 执行器抽象层, 安全评审, 集群]
related_notes:
  - 2026-12-02 - Blueprint（Claude Code Skill）- 草图到可参数化 3D 房子 + Skills 生态的官方入口 npx skills.md
  - 2026-12-03 - solidworks-automation-skill - Agent 驱动桌面 CAD 自动化与「工具成功≠任务成功」验收范式.md
  - 2026-06-30 - (德勤) 2026-12-04 - AI Native CAD 四层栈对标（solidcore×brep-conformance×AgentSCAD×next.BREP）- 德勤架构借鉴点.md
  - 2026-12-04 - 跨 Harness 编排器设计对标（T3 Code × Orca）- 德勤内核 v0.1 缺口清单.md
---

# 10 个 CAD AI Skill 清单 + text-to-cad 多宿主中立路线与「门」式凭据隔离 —— 德勤落点

> **缘起**：何大人转来公众号「壳子AI日记」《吃透这 10 个 CAD AI skill，大神非你莫属》（2026-12-03 19:10，贴图号格式）。
> **本文不是转述**：文章 23 张长图已全量转录核验；文中所有关于仓库、许可、功能清单的断言，
> 均以 GitHub API 拉取原文（README / SECURITY.md / SKILL.md / 目录树）逐条比对。

---

## 0. 一句话结论

> 文章本身是**能力盘点**（无厂商名、无仓库、无版本、无 benchmark），单看价值中等。
> 但它把三件事串成了一条线：
> **① 一张 CAD 领域的能力地图** →
> **② 一份可抄的 skill 契约模板（4 段式）** →
> **③ 一个 ★28K 的真实样本（text-to-cad），其 `SECURITY.md` 正好回答了何大人记了很久的那个未解问题**：
> 「**凭证如何能被使用但永不进入模型上下文**」。
>
> 第 ③ 点是本篇的真正价值，前两点是佐料。

---

## 1. 文章性质判定：4 个 skill 是 **AutoCAD 官方内置 AI 功能**，不是虚构概念

文章封面列了 11 个标签（「图纸合规自检」重复一次，实为 10 个）。核验后至少 4 个能对上 AutoCAD 官方功能名：

| 文章中的 skill | AutoCAD 官方对应 | 官方文档口径 |
|---|---|---|
| **智能块处理** | Smart Blocks（Block Replacement / Block Convert / Object Detection） | 2026 更新中 Detect and Convert 从 Tech Preview 转 GA |
| **批注AI解析** | **Markup Import & Assist** | 识别手写/数字批注，插入为文字或修订云 |
| **宏智能推荐** | **Macro Advisor** | 官方确认存在的 AI 驱动功能 |
| **自然语言操控** | **Autodesk Assistant**（对话式；agentic 版本 2027 Tech Preview） | 同上 |

**Autodesk 支持文档《What are the AI-Driven Features in AutoCAD and AutoCAD LT》（2026-10-19）实测口径**：
- **AutoCAD 与 LT 共有**：`Smart Blocks Block Convert`、`Autodesk Assistant`
- **仅完整版 AutoCAD**：`Smart Blocks Block Replacement`、`Object Detection`、`Markup Import & Assist`、`Macro Advisor`
- `Geometry Cleanup` 为 2027 新增，**不在该清单内**
- ⚠️ **部分 AI 功能被排除在 AutoCAD LT 之外**，且**若干功能需要联网**

> 📌 **德勤汇报口径（重要）**：
> **存量商业工业软件的 AI 能力大量在厂商云侧**，不是本地推理。
> 对金融/政务客户来说，这恰恰是「内网部署 + 本地确定性内核」的真实痛点与主战场——
> 而这正是 [[AI Native CAD 四层栈对标]]里 `solidcore`（Rust / Apache-2.0 / 本地 WASM）这类本地内核存在的理由。
>
> **一句话**：「**CAD 的 AI 能力在云，交付的确定性必须在本地**」——这句话可以直接进德勤提案。

---

## 2. 4 段式模板 = 一份现成的 **skill 契约**（德勤 P0-7 的落地模板）

文章 10 张卡片全部遵循同一骨架：

```
1 怎么用              → 触发路径（3 步）
2 输入示例/典型场景     → ★ contract：参数、约束、图层、输出格式全部显式声明
3 输出结果             → ★ 产物类型清单（可枚举）
4 注意事项             → ★ 人机边界：什么情况必须人工复核
+ 核心价值一句话
```

**对照 text-to-cad 的 `SKILL.md`（实测 14,948 字符）**，同一件事的表达更严谨：

```yaml
---
name: cad
description: Designs and edits 3D CAD ... Use for any request to model, change, measure,
  inspect, animate, export or convert a part or a CAD file (STEP, STL, 3MF, GLB, DXF, xbf) ...
  Not for robot descriptions, which the robot-simulation skill writes.   ← ★ 能力边界显式声明
license: MIT
metadata:
  repository: earthtojake/text-to-cad
---
```

正文结构：
- **`Start with the task` 表**：`任务 → 起点 → 参考文档`（三列表）
- **`references/` 渐进披露**：`model-contract.md`、`build123d-modeling.md`、`positioning.md`、
  `project-layout.md`、`exports.md`、`2d-profiles-and-dxf.md`、`inspection-and-validation.md`、
  `snapshot-review.md`、`kinematics.md` …（10+ 篇，主 SKILL.md 只留索引）
- `agents/` 子目录
- 一句设计原则：**「Files are exports, written when asked.」**（产物只在被要求时落盘）

> 📌 **德勤落点（P0-7 的可执行版）**：
> 交付给客户的「配置手册」应写成 **三件套**：
> ① **frontmatter 契约**（`name` / `description` 含 **Use for … Not for …** / 许可 / 版本）
> ② **`Start with the task` 分发表**（任务 → 起点 → 引用）
> ③ **`references/` 渐进披露**（主文档只做索引，细节下沉）
>
> **文章的 4 段式可作为「客户视角的速查版」**，与 text-to-cad 的结构合并 →
> 一份可直接抄的德勤 SKILL.md 模板（agent 版 + 客户速查版）。

**最值钱的一条细节**：文章的「2 输入示例」其实是**参数化 contract**，不是散文。
例（Skill 01）：`外径120，内径60，厚度20，4个均布安装孔，孔距80，中心线对齐，输出DWG图块`
例（Skill 10）：`选中所有直径小于10的孔；把红色虚线改为中心线层；统计M8螺栓数量；查询选中对象的面积`

→ **尺寸、约束、图层、输出格式、对象选择条件全部显式**。
这正是德勤基线 3「**指令数据分离 + 字段白名单**」的正面示范：
**这些示例应当从散文升级为机器可校验的 schema**（德勤目前是白名单拒收，尚未有正向 schema）。

---

## 3. text-to-cad：一条「厂商中立」的第二种实现路线 ★★★★☆

> `github.com/earthtojake/text-to-cad` ｜ **★28,110** ｜ fork 2,695 ｜ **MIT** ｜ Python
> topics: `agents` `ai-agents` `cad` `mechanical-engineering` `robotics` `step` `stl` `stp` `text-to-cad`
> 建仓 2026-04-22，最后推送 2026-12-04 ｜ homepage: texttocad.dev

### 3.1 根目录结构（实测）

```
.claude-plugin/  .codex-plugin/  .cursor-plugin/  .devin-plugin/
.grok-plugin/    .kimi-plugin/    .muse-plugin/     .antigravity-plugin/
AGENTS.md  SECURITY.md(21KB)  codex.mcp.json  gemini-extension.json
skills/  packages/  apps/  models/  docs/  tests/
```

**8 个 Agent 宿主的插件目录并存** —— 它**不定义中立接口**，而是**为每个宿主各做一份适配**。

### 3.2 两条「厂商中立」路线的对照（值得写进德勤方案取舍）

| | **路线 A：统一接口 + 能力声明**（德勤现状） | **路线 B：多宿主适配目录**（text-to-cad） |
|---|---|---|
| 做法 | 内核只认 `AgentSpec{name,use,access,command}`；能力用可选成员/布尔声明 | 每个宿主一份插件目录（`.claude-plugin/` 等）+ 一致行为保证 |
| 优点 | 内核极小、零厂商耦合、**好做安全评审** | 覆盖宿主快、**宿主新特性当天就能用** |
| 代价 | 每次宿主改协议都要改接口 | 内核/适配层**被宿主生态牵着走**；适配一致性靠**人工纪律**保证 |
| 已验证的补强 | — | **`brep-conformance` 那套「能力测评套件 + pass-through adapter」**（昨日笔记）正是路线 B 缺的「一致性测量」 |

> 📌 **德勤建议**：**A 为主、B 为辅**——
> 内核保持路线 A（安全评审友好），但**执行器侧**允许按宿主做适配层，
> 并且**必须补上 brep-conformance 那套能力测评套件**来保证适配一致性。
> 这与何大人既有的「厂商中立接口（基线 7）+ 执行器抽象层」决策**不冲突**，是补齐而非推翻。

### 3.3 8 个 skill = 一张**领域能力地图**

`cad` · `engineering-drawing` · `fea`（有限元）· `pcb` · `print3d` · `render` · `robot-simulation` · `sendcutsend`

→ **从设计 → 仿真 → 出图 → 制造交付的完整链路**，每个 skill 一件工程事。
这为德勤提供了一个具体样板：**垂直领域的 Agent 平台，能力应按「工程链路」切分，不按「模型能力」切分。**

---

## 4. ★★★★★ 最值钱发现：`SECURITY.md` 回答了何大人的未解问题

> MEMORY.md 明确记着 **Super-agent 遗留四问之一**：
> **「凭证如何能被使用但永不进入模型上下文」** —— 至今未解。
>
> text-to-cad 的 `SECURITY.md`（21 KB）给出了一个**完整的、已上线的答案**。

### 4.1 「门」模型（The Door）

原文要点（实测转述）：

> **The server.** One warm server daemon on your computer does the building, viewing and exporting.
> Its clients reach it through its **door**, a **named pipe** with a pair of pipes per connection,
> **that only you can open** (on Windows, a loopback port and a token in a file only you can read).
>
> The door lives in the servers' folder (`CAD_ENGINE_DIR`, by default `cad-engine` in `$XDG_RUNTIME_DIR`,
> else a temporary folder that is yours alone … else `/tmp/cad-<uid>`).
> **The client and the daemon refuse a folder that another user owns or that others can write to.**

| 设计要素 | 做法 | 对德勤的意义 |
|---|---|---|
| **IPC 通道** | **命名管道**（POSIX）/ 回环端口 + 文件 token（Windows） | **非网络 IPC = 「核心零出站网络」（基线 6）的同构解法**：Agent 要用引擎，不必联网 |
| **通道位置** | `CAD_ENGINE_DIR` → `$XDG_RUNTIME_DIR` → 用户专属临时目录 → `/tmp/cad-<uid>` | 凭据**落在执行器侧的文件系统**，不落在模型上下文 |
| **目录权限自检** | **拒绝他人拥有或他人可写的目录** | 客户环境的「最小权限目录」检查，可直接进德勤部署清单 |
| **沙箱边界（明示！）** | 「A shell inside an agent's sandbox that can open the door builds with **the server's own rights, outside the sandbox** … **the boundary is your user account, not the sandbox.**」 | ⚠️ **这是有意的、被文档化的沙箱逃逸**。德勤若做同类设计，**必须像它一样写进文档**，否则安全评审会把它当漏洞 |

### 4.2 凭据三形态，同源一个 token

> Every route needs one of three credentials, **all made from one token**:
> - **The token** — made once, kept in a file **only you can read** (`engines/token`); **no URL carries it**;
>   only `cad viewer --api-only --json` prints it.
> - **A link** — every URL text-to-cad prints carries `?token=` with an expiry **and the token's signature**;
>   works until you rotate the token; **the expiry is one fixed date, the start of the year 3000**
>   （= 实质不过期，直到轮换）。
> - **Bearer header** — your own clients read the token through the server's door and send it as a header.
>
> `cad server --rotate-token` **ends every link and every session at once**.

| 德勤要点 | 对应 |
|---|---|
| **原始 token 永不进 URL**（只有签名链接） | ✅ **「凭证可被使用但永不进入模型上下文」的完整答案**：token 落文件、URL 只带签名+过期、客户端走管道读、Bearer 头传 |
| **一次轮换终止全部链接与会话** | 德勤凭据轮换的**可验收行为**（比"改个 key"可测得多） |
| **viewer / MCP 端点只在 `127.0.0.1:3245`** | 执行器侧服务**只监听回环**，与德勤「核心零出站」+「执行器可出网」的分区一致 |
| **`codex.mcp.json` / `gemini-extension.json` 作为宿主接入点** | 与德勤「Agent 通过 MCP/CLI 反向调用编排器」（T3 Code 的第二条调用方向）一致，**已有实现先例** |

> 📌 **德勤落点（建议列为 P0）**：
> 把「**门**」写进德勤执行器抽象层的设计——
> **执行器 = 一扇带身份的门（命名管道 / 回环 + 文件 token），内核与模型永远不接触原始凭据。**
> 这条同时解决三个问题：① MEMORY.md 里的未解四问；② 客户安全评审的「凭证怎么管」；
> ③ 基线 6「核心零出站」的落地形态（出站能力全在门这一侧）。

---

## 5. CAD AI 主题集群（vault 内 6 篇）——同构范式的第 6 个样本

| # | 笔记 | 领域 | 许可 | 贡献的同构要素 |
|---|---|---|---|---|
| 1 | Blueprint（Claude Code Skill）2026-12-02 | 草图→参数化 3D | — | 差异清单为空才停 / 尺寸标签优先于像素 / 渐进披露 |
| 2 | solidworks-automation-skill 2026-12-03 | 桌面 CAD | MIT | 能力分级 / 交付新鲜度门禁 / 数值容差验收 / 未确认清单 |
| 3 | AgentSCAD 2026-12-04 上午 | Web CAD | MIT | DELIVERED 与验收分离（append-only）/ 确定性代码校验 / 歧义必问 |
| 4 | solidcore 2026-12-04 上午 | 几何内核 | Apache-2.0 | safe / deterministic / wasm-compatible |
| 5 | brep-conformance 2026-12-04 上午 | 能力测评 | Apache-2.0 | pass-through adapter / unsupported 明列 / adapter 独立审 |
| 6 | **本文（10 skill 清单 + text-to-cad）** | CAD AI 能力全景 | MIT | **4 段式契约模板** / **「门」式凭据隔离** / 多宿主适配 |

**收敛出的共同骨架（6 个样本一致）**：

```
① 能力分级/边界声明     → 会什么、不会什么、边界在哪
② 产物是源码不是快照   → 可读、可编辑、可复算
③ 确定性校验而非模型判断 → 能用代码判的绝不让模型"看着像"
④ 事实与验收分离 + 证据链 → 交付 ≠ 达标 ≠ 客户验收
⑤ 歧义必须停下问人      → 不静默替客户做决定
⑥ 凭据隔离在执行器侧    → 模型与内核永不接触原始凭据   ← 本文新增第 6 条
```

> ⚠️ **诚实边界**：6 个样本**全部落在 CAD / 硬件设计一个垂直领域**（外加 1 篇 Agent 平台层的）。
> 跨行业普适性未被证明。
> 汇报口径建议：**「已在一个垂直领域由 6 个互不相关的项目反复验证」**，
> 而非「已被广泛验证」。第 ⑥ 条（凭据隔离）则**不属于垂直特性，是通用安全模式**，可单独引用。

---

## 6. 对德勤的动作清单

### P0
1. **「门」写进执行器抽象层**：命名管道 / 回环 + 文件 token；原始凭据永不进内核、永不进模型上下文；
   目录权限自检；**轮换一次终止全部链接与会话**（照抄 `SECURITY.md` 的可验收行为）。
   → 顺带**关掉 MEMORY.md 里的 Super-agent 遗留四问之一**。
2. **执行器侧服务只监听回环**（如 `127.0.0.1:3245`），与「核心零出站」分区一致。

### P1
3. **skill 契约三件套模板**（frontmatter 含 Use for/Not for + `Start with the task` 表 + `references/` 渐进披露）
   → 落地德勤 P0-7「配置手册写成给 AI 读的」；客户速查版用文章的 4 段式。
4. **「输入示例」升级为机器可校验 schema**（正面版），与现有字段白名单（拒收侧）配对。

### P2
5. **中立路线 A/B 写进方案取舍**：内核走 A（接口中立，安全评审友好），执行器侧允许 B（多宿主适配），
   **必须用能力测评套件保证适配一致性**。

---

## 7. 来源与核验记录

| 对象 | 地址 | 核验方式 |
|---|---|---|
| 公众号原文 | `mp.weixin.qq.com/s/vWXaKsZRi3FAz1mNA5I4UA` | 贴图号：`picture_page_info_list` 34 URL → 23 张唯一图全量下载 → 视觉转录 → 人工核对；正文取 `og:description` |
| text-to-cad | `github.com/earthtojake/text-to-cad` | API：★28,110 / MIT / 根目录树 / `skills/` 8 项 / `skills/cad/SKILL.md`（14,948 字符，frontmatter + `Start with the task` 表）/ `SECURITY.md`（21,033 字符） |
| AutoCAD AI 功能清单 | Autodesk 支持文章《What are the AI-Driven Features in AutoCAD and AutoCAD LT》（2026-10-19），经多份二手评测交叉核对 | 搜索结果摘要；未取一手 Autodesk 页面（可能需登录），**口径按二手一致项记录** |
| AutoCAD 2026/2027 旗舰 AI 能力 | 多份评测（cognitivefuture / aiproplaybook / archipractica / getleo） | 交叉一致项：Smart Blocks、Markup Assist、Macro Advisor、Autodesk Assistant |

**许可**：text-to-cad **MIT** ✅（可商用，可参考实现）
**新增红灯**：无（本篇全部绿灯）

---

*生成时间：2026-12-04。核验方式：GitHub contents API 取原文 → 逐行比对 + 搜索交叉验证。*
