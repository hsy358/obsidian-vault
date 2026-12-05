---
title: Cua + ego-lite —— 桌面与浏览器双执行器，以及德勤执行器抽象层的落点
date: 2026-12-05
source: 何大人转发的组合推荐摘要（原始文章未给链接，疑为 AI 助手二次整理）+ GitHub 实测核验
tags:
  - AI-Agent
  - computer-use
  - 执行器抽象层
  - 德勤
  - 安全评审
  - 开源许可
status: 已核验
---

# Cua + ego-lite：桌面与浏览器双执行器

> **核验时间**：2026-12-05（GitHub API 实测 + README 原文）
> **原文摘要**：何大人转发（"AI 自动化搭档 Cua + ego lite 配置推荐"）
> **结论先行**：方向对、组合逻辑成立，但**原文链接有错**、**平台假设有坑**、**性能数字是厂商自测**。这两个项目恰好是德勤"执行器抽象层"的两种典型形态，值得抄架构、但**不宜直接进客户交付物**。

---

## 一、原文摘要的三点纠正（重要）

| # | 原文说法 | 实测事实 | 处置 |
|---|---|---|---|
| 1 | ego-lite 仓库 = `github.com/EgoAlpha/ego-lite` | **404，仓库不存在**。真实仓库是 **`citrolabs/ego-lite`** | 分享链接要改；`EgoAlpha` 是另一个账号（做 in-context-learning 教程等，无 ego-lite） |
| 2 | Cua 33.7k star / ego-lite 25.7k star | Cua **34,301**（2026-12-05）；ego-lite **26,367** | 数字对得上"文章写于几周前"，无矛盾 |
| 3 | ego-lite "专注浏览器场景自动化"（未提平台） | **只支持 macOS + Windows；Linux 在 roadmap，未交付** | ⚠️ **本机（Ubuntu 24.04）跑不了 ego-lite** |

另外两条补充：
- Cua 的 **Cua Driver 支持 Mac/Windows/Linux**（准确），但 **Cua Spaces（桌面 App 形态）要求 macOS 26+**；Linux 上只能单独装 Cua Driver。
- Cua README 明确点名 **OpenClaw** 可直接接入（"Using Claude Code, Codex, Cursor, **OpenClaw**, or another agent?"）→ 不用改 OpenClaw 配置就能试。

---

## 二、两个项目的事实卡

### ① trycua/cua —— 通用 computer-use 执行器

| 项 | 事实 |
|---|---|
| 仓库 | `trycua/cua` · Rust · **MIT**（仓库整体） |
| 规模 | ★34,301 · fork 2,586 · open issues 1,659 · 建仓 2025-01-31，**2026-12-05 仍在推送** |
| 组成 | ① **Cua Driver**（后台 computer-use 驱动，MCP over stdio）② **Cua Spaces**（给 Agent 完整桌面）③ **Lume**（本地 macOS/Linux VM）④ **CUA-S1**（小型专用决策模型）⑤ **Cua Bench**（建任务、评测、导出轨迹） |
| 平台 | Driver：macOS / Windows / **Linux**；Spaces：macOS 26+（Linux/Omarchy 镜像可跑在 Mac 上） |
| 关键机制 | **后台投递，不抢指针与焦点**（平台支持时）；CLI / MCP / typed SDK 三种接入面；应用内嵌用 Python `cua_driver`、TS `@trycua/cua-driver`（UniFFI → 版本化 C ABI） |
| 权限模型 | **`standard`（默认免提示）/ `bounded`（只允许 reviewed manifest 里的工具与资源）/ `unrestricted`（`--dangerously-bypass-approvals`）**；模式由宿主进程**启动时固定**，运行中不可改 |
| 登录态 | `cua-driver mcp --grant existing-profile` —— **显式授权**接管已登录的 Chromium profile |
| 许可 | Driver MIT ✅；**Spaces App 是 FSL-1.1-MIT（source-available，非 MIT）**；可选 `cua-perception` 扩展含 **OmniParser（AGPL-3.0）** 图标检测 |

### ② citrolabs/ego-lite —— "人和 AI 共用一个浏览器"

| 项 | 事实 |
|---|---|
| 仓库 | `citrolabs/ego-lite` · JavaScript · **MIT**（含 skills/ 与 plugins/） |
| 规模 | ★26,367 · fork 1,483 · 建仓 2026-04-16（**7 个月冲到 2.6 万星**）· 最新 release v2.2.1（2026-11-16） |
| 平台 | **macOS（Apple Silicon + Intel）+ Windows x64**；**Linux 未支持（roadmap）** |
| 核心概念 | **Space**：每个 Agent 一个隔离空间；人机共用同一浏览器、**共享登录态**；多个 Space 可并行（10 个 Space 并行跑 10 个 lead） |
| 接入方式 | `ego-browser` skill（`npx skills add citrolabs/ego-lite`）；暴露 **in-page JavaScript 函数**（snapshot / fill / click / wait / navigate / capture），Agent 写一段 JS 一次执行 → **不是 CLI 往返，是 code-based** |
| 差异化 | **Snapshot 质量**（嵌套 iframe 场景强）、**代码化工具调用**（少 tool call、少 token）、**Chrome 数据迁移**（首次启动问一次，继承登录态/cookie/扩展/书签） |
| 多宿主分发 | 仓库自带 `.claude-plugin` / `.codex` / `.cursor-plugin` / `plugins/` / `skills/` |
| 未交付项 | "经验沉淀"（把成功动作固化成可复用工作流，宣称最高 5x 加速）**标注 coming soon** |

---

## 三、组合价值成立吗？—— 成立，但**分工要重画**

原文说"上层 Agent 思考规划，Cua 控本地软件，ego lite 管网页"——**这个分工基本正确**，但两点要修正：

1. **功能有重叠，不要让两者都管网页**。Cua Driver 也能控浏览器，但 ego-lite 在"网页 + 继承登录态 + Space 并行 + code-based 省 token"上是专门打磨过的。正确分工：
   - **网页任务**（登录态敏感、要并行、要省 token）→ **ego-lite**
   - **桌面原生应用**（Excel/LibreOffice/ERP 客户端/工业软件）→ **Cua Driver**
   - **需要权限白名单 + 审计** → **Cua**（`bounded` 模式）
2. **Cua 才是"执行器抽象层"的完整样板**，ego-lite 是"浏览器执行器"的垂直实现。前者有权限档位、能力清单、CLI/MCP/SDK 三面接入面 —— 这套结构才值得德勤抄。

---

## 四、⭐ 最值得抄的一条：Cua 的 permission mode + capability manifest

这是本次核验对德勤最有价值的发现，直接命中客户安全评审的「Agent 到底能干什么」：

```
standard      → 正常自动化，默认免提示
bounded       → 只允许 reviewed manifest 中列出的工具与资源（manifest 文件 + 审批标志）
unrestricted  → --dangerously-bypass-approvals
```

三条设计要点：
1. **模式由进程启动时固定**（`cua-driver serve` 取参数，`mcp` / 嵌入宿主用 `CUA_DRIVER_PERMISSION_MODE` / `CUA_DRIVER_CAPABILITY_MANIFEST_FILE` / `..._APPROVED` 环境变量），**运行中的 daemon 必须重启才能改** → 杜绝"中途放宽"。
2. **授权在执行器侧显式化**（`--grant existing-profile`），Driver **不自己弹授权框、不画横幅**（`DriverAuthorizationHost` 由宿主提供）→ 授权 UI 归宿主，责任边界清楚。
3. **MCP 内嵌 skill 包**（8 个文件，每个带 `sha256` 摘要），`skills/get` + `resources/read` 读取；**客户端校验字节哈希**；目录列举/归档/任意本地文件/脚本执行**一律不支持** → 资源面收得很紧。

> **德勤落点 B1**：执行器契约里必须有 `permission_mode` + `capability_manifest`，且**启动时固定、运行中不可变**。内核不允许在会话中途放宽执行器权限。
>
> **德勤落点 B2**：授权由**宿主**授予、执行器只执行，Driver 不自绘授权 UI —— 这与德勤"执行器 = 一扇带身份的门"（凭据永不进内核、永不进模型上下文）是同构的。

---

## 五、证据链：Snapshot 优于"截图 + 视觉模型判断"

- ego-lite 的 **Snapshot 是结构化语义快照**（页面转文本），强调"文字模型赖以'看见'网页的视图"，并称嵌套 iframe 是其他方案的集体失败区。
- 这与 vault 里 CAD 集群的结论一致：**内核不做模型判断，模型只提供输入**。CadAgent 用 `capture_view` + 视觉模型判断几何对不对（分歧点），AgentSCAD 坚持"由确定性代码校验"。ego-lite 选的是第三条路：**执行器给结构化观察，模型只消费**。
- 另外 ego-lite 的 **code-based 工具调用**（写一段 JS 在页面里一次执行）天然减少"调一条命令→看结果→再调一条"的往返 → **tool call 次数下降 = 模型上下文污染下降**，对德勤长周期交付任务有直接价值。

> **德勤落点 C**：执行器返回**结构化观察**（snapshot / 结构化 DOM / 动作结果），不做像素截图给模型猜；模型不产出结论，只消费输入。

---

## 六、⚠️ 许可与合规红线（三个坑，性质不同）

| 对象 | 许可 | 能不能进德勤交付物 |
|---|---|---|
| Cua Driver（Rust 主体） | MIT | ✅ 可以 |
| **Cua Spaces App** | **FSL-1.1-MIT（source-available）** | ⚠️ 允许商用，但**禁止把产品做成"托管服务"对外提供**（competing service 条款），两年后转 MIT。**当开发/试点工具用，不要嵌进交付物** |
| **cua-perception 扩展** | OmniParser 图标检测 **AGPL-3.0** | ❌ 组织不接受 AGPL 就**别装**（不装 Driver 照常工作，Driver 本身仍是 MIT） |
| ego-lite 仓库（含 skills/plugins） | MIT | ✅ 可以；但内置 Chromium → **需跟进上游 Chromium 更新节奏** |

> 与 HALO（Apple 专有）、Datawhale（CC BY-NC-SA）同类坑不同：这次**不是"不能商用"，而是"能商用但不能当竞品服务卖"**。汇报口径要精确，否则安全评审会误解。

---

## 七、本机现实：ego-lite 落不了地，Cua 可以

何大人这台机器（`VM-0-10-ubuntu`，Ubuntu 24.04 x86_64）：

| 方案 | 结论 |
|---|---|
| ego-lite | ❌ **不支持 Linux**。要用必须有 Mac/Windows 机器（何大人在南京的办公机如果能装，就能用） |
| Cua Driver + X11 | ✅ 仓库自带 Linux E2E（`scripts/ci/linux/run-rust-e2e.sh`，覆盖 X11 / Sway / niri）；本机已有 **Xvfb :1 + x11vnc**（见 TOOLS.md），理论上可直接跑 GUI E2E |
| Cua SDK 沙箱 | ✅ `cua` CLI / Docker 沙箱是 headless 路径，**最适合放进 CI 做回归**（配合 Cua Bench 导出轨迹） |
| Cua Spaces | ❌ 要求 macOS 26+，本机不行 |

> **行动指南第 2 步（确认系统兼容性）的结论**：
> - ego-lite → **等 Linux 版 / 找 Windows 机器**；本机不要抱期望。
> - Cua → **本机可跑**，且 **OpenClaw 可直连**（MCP over stdio，`{"command":"cua-driver","args":["mcp"]}`）。

---

## 八、性能数字的可信度（别当硬指标引用）

- "提速 47%–63%" 来自 ego-lite **自建 Real-World Bench**：31 个真实网站复杂任务，对手是 Browser Harness / playwright-cli / chrome-devtools-cli / agent-browser；同一 agent（pi）、同一模型（gpt-5.6-sol, thinking=max）、自家 judge + per-task rubric 评分。
- → **厂商自测自评**，不是第三方基准；且"最快"只在这 4 个对手 + 这 31 个任务的口径内成立。
- ⚠️ **两篇口径不一致**：vault 里 2026-08-08 那篇写的是"比 Agent-Browser 快 **2.5 倍**"（速度/token 口径不同）→ 说明宣传数字随 benchmark 变动。
- ✅ **汇报口径**："厂商自测，同口径下比四款主流工具快 47%–63%"。❌ 不要说"业界最快"。

---

## 九、安全提醒（客户评审必写）

1. **ego-lite 的设计前提就是"AI 继承你的全部登录态"** → Agent 拥有你的**全量账号权限**。金融/政务场景必须在评审里写清：**哪些账号可以交给 Agent**。
2. **登录态授权粒度**：ego-lite 是"首次启动一次性全局迁移 Chrome 数据"（粒度粗）；Cua 是 **per-call 显式 `--grant existing-profile`**（粒度细）→ **德勤参考 Cua 的粒度**。
3. **"Fewer CAPTCHAs"是官方对比表里 ego-lite 的卖点** → 说明它靠真人登录态过验证码 → **批量抓取场景需评估目标站 AUP**，别在客户项目里无意踩线。
4. ego-lite 对比表里"数据本地存储 ✓"是加分项，配合"不劫持你的浏览器 ✓"是它相对 browser-use / agent-browser 的真实优势。

---

## 十、德勤落点汇总（6 条）

| # | 落点 | 来源 | 动作 |
|---|---|---|---|
| B1 | 执行器契约必须有 `permission_mode` + `capability_manifest`，**启动时固定、运行中不可变** | Cua Driver 权限三档 | 写进内核 v0.2 执行器契约 |
| B2 | 授权由宿主授予、执行器只执行；执行器**不弹授权 UI** | Driver `DriverAuthorizationHost` / `--grant` | 与"门"式凭据隔离合并设计 |
| B3 | 执行器返回**结构化观察**，模型只消费不判定 | ego-lite Snapshot + CAD 集群共识 | 定为观察层接口标准 |
| B4 | 工具调用**代码化**（一次执行多步）而非 CLI 往返 | ego-lite in-page JS 工具 | 降低 tool call 次数与上下文污染 |
| B5 | **许可分级清单**（MIT ✅ / FSL source-available ⚠️ 仅试点 / AGPL ❌ 不装） | 本次核验 | 进德勤选型红线表，同 HALO、Datawhale 一档 |
| B6 | **桌面执行器 ≠ 浏览器执行器**，两者共用同一 Executor 契约但能力面不同 | 组合分工 | 契约里用 `capabilities[]` 声明，不用 if-else 分支 |

**再叠加已有结论**：这批样本让"内核不感知具体执行器"这条从口号变成可验收项 —— Cua 的 `cua-driver mcp` / `cua-driver call` / SDK 三接入面，正是"同一个内核、换执行器不改内核"的现成参照。

---

## 十一、行动清单（给何大人，可直接执行）

1. **本机装 Cua Driver 试跑**（Linux + Xvfb 可行，OpenClaw 可直连）→ 验证第 4 条"native 应用可控"；
2. **ego-lite 改在 Windows/Mac 机器上试**（本机不用等）→ 验证"登录态继承 + Space 并行"；
3. **按原文第 1 步列可自动化清单**时，**按"网页任务 / 桌面原生任务"两栏分开列**——两者的执行器、授权模型、平台要求完全不同；
4. 若要试点，**先定 3–5 个流程**，每个流程标注：涉及哪些账号（授权边界）、哪些应用、执行器选谁、失败怎么回滚（对应内核缺口 A：attempt 级 fencing）；
5. **汇报时带上两份许可口径**（Cua Spaces = source-available、perception = AGPL 可选），别让安全评审误判。

---

## 附：相关链接与本文引用的实测数据

- Cua：https://github.com/trycua/cua · https://cua.ai/docs
- ego-lite：https://github.com/citrolabs/ego-lite · https://lite.ego.app/document/
- 原文给的 ego-lite 链接 `EgoAlpha/ego-lite` → **404，勿用**
- 本地已有 ego-browser skill（v2.1.0，2026-10-08）位于 `~/.openclaw/workspace/.agents/skills/ego-browser/`（含 github / google / x-com 三个 learnings manifest）
- vault 旧文：[[2026-08-08 - 同一个浏览器，人和 AI 各干各的：这个开源项目 7 天涨了 5 千星]]（ego-lite 单项目视角，无 Cua 对照）
