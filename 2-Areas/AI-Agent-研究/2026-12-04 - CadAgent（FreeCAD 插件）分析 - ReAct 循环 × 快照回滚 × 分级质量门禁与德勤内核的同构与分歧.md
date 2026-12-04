---
title: CadAgent（FreeCAD 插件）分析 —— ReAct 循环 × 快照回滚 × 分级质量门禁，与德勤内核的同构与分歧
date: 2026-12-04
type: research-note
subject: github.com/SSSSSia/CadAgent（MIT / Python / ★10 / 2026-05-21 建仓）+ 公众号《AI Agent 开始画机械零件》(2026-09-26)
tags: [德勤项目, CAD, FreeCAD, CadAgent, ReAct-Agent, ADR, 架构决策记录, 确定性校验, 快照回滚, attempt-fencing, 集群]
related_notes:
  - 2026-12-04 - 10 个 CAD AI Skill 清单 + text-to-cad 多宿主中立路线与「门」式凭据隔离 - 德勤落点.md
  - 2026-12-04 - 跨 Harness 编排器设计对标（T3 Code × Orca）- 德勤内核 v0.1 缺口清单.md
  - 2026-11-05 - 德勤 Agent 调度内核原型 v0.1 - 实现与验收.md
  - 2026-11-05 - 德勤 Agent 平台借鉴清单 v1（Autoloop×Super-agent×DSH）.md
---

# CadAgent 分析 —— 与德勤内核的同构与分歧

> **一句话**：这是一个**个位数 Star 的实验项目**（★10 / forks 1 / MIT），
> 但它的 `adr/0001` 和 `core/quality.py` **与德勤内核 v0.1 高度同构**，
> 而它的 **ReAct 循环恰好从"看起来只是个功能"变成了德勤内核必须做 attempt 级 fencing 的现实证据**。
> 同时它在一个关键问题上**与 AgentSCAD 路线分岔**——这个分岔必须写进德勤方案。

---

## 0. 事实核实（2026-12-04 GitHub API 实测）

| 项 | 文章口径 | 仓库实况 | 结论 |
|---|---|---|---|
| 项目地址 | `github.com/SSSSSia/CadAgent` | ✅ 存在 | 一致 |
| Star | 「GitHub 只有个位数 Star」 | **★10 / forks 1** | ✅ 一致 |
| 许可 | 未提 | **MIT**（LICENSE 1078 B） | ✅ 可商用 |
| 语言 | FreeCAD Python 插件 | **Python**；`Init.py` / `InitGui.py` / `package.xml` | ✅ 是标准 FreeCAD addon 结构 |
| 活跃度 | 未提 | 建仓 **2026-05-21**，最后推送 **2026-11-14** | 约半年，已近 1 个月未更新 |
| 工具数 | 「5 类核心工具」 | `agent/tool_defs.py` 实测**正好 5 个** | ✅ 逐条对得上 |
| 导出格式 | STEP / IGES / STL / OBJ | `export_step` 描述一致 | ✅ |
| 导出前质量检查 | 「执行质量检查」 | `core/quality.py` 15 KB 存在 | ✅ |
| ReAct 循环 | 「理解→生成→执行→分析→修正→再执行」 | `agent/loop.py` 26 KB + `react_parser.py` 5.7 KB | ✅ |
| 链式代码 → FreeCAD Part API | 「类似 CadQuery 的链式代码」 | `agent/cq.py` **47 KB**（CadQuery 风格 Workplane 链式 API） | ✅ |

**根目录结构（实测）**：
```
adr/ (1 篇 ADR)  agent/ (13 文件)  core/ (14 文件)  ui/  sessions/  snapshots/  tests/  scripts/  resources/
CHANGELOG.md(10KB)  README.md(13.6KB)  README_EN.md(14.6KB)  CONTRIBUTING.md  pyproject.toml  .env.example
```

---

## 1. ★ 与德勤内核**同构**的三处结构决策

### 1.1 ADR 0001：标准库、循环与界面文案是分开的

> `adr/0001-stdlib-loop-and-translations.md`（850 字节，原文实测）
> 标题即结论：**「CadAgent 跑在 FreeCAD 自带的 Python 里。这个决定约束了下面三件事。」**

| ADR 里的三件事 | 做法 |
|---|---|
| HTTP 用 urllib | 「FreeCAD 不保证能装 `requests`。LLM 和视觉请求都走 `urllib`。**停止按钮关掉套接字**，而不是依赖第三方的取消令牌。」 |
| **AgentLoop 不碰界面** | 「`agent/loop.py` 返回 `CallLlmAction`、`ExecuteToolsAction` 或 `FinishAction`。面板只按种类读自己的字段。**这样循环可以在没有 Qt 的 pytest 里跑完**，几何调用留在主线程。」 |
| 文案用字符串表 + TS 文件 | 「运行时不能假设装了 Qt Linguist。`QTranslator` 只在有人用 `lrelease` 生成 `.qm` 时安装，**不是启动的前提**。」 |

> 📌 **与德勤内核 v0.1 几乎逐条对应**：
> | CadAgent ADR 0001 | 德勤内核 v0.1 |
> |---|---|
> | 跑在 FreeCAD 自带 Python → HTTP 用 `urllib`，零第三方依赖 | 「Python 3.12，**仅标准库，零第三方依赖**」 |
> | AgentLoop 不碰界面 → 无 Qt 也能跑 pytest | 「内核**不感知具体执行器**」+「24 个用例可无 GUI 跑完」 |
> | 停止按钮关套接字，不依赖第三方取消令牌 | 德勤「**确定性匹配，内核不调 LLM**」的同源约束 |
>
> **德勤可直接抄的交付规范**：
> **交付物带 `adr/000N-*.md`，每条写「一个决定 → 它约束了什么」**。
> 这是 MEMORY.md 里 P2 借鉴点「文档渐进式编号 000→008」的**更严格版本**：
> **渐进编号 + 明确写出这个决定约束了哪几件事**。
> ⚠️ CadAgent 只有 1 篇 ADR，编号体系刚起步——**抄它的形式，不要抄它的数量**。

### 1.2 `core/quality.py`：分级确定性校验器的现成结构（★ 补德勤空白）

```python
"""CAD quality judgment -- structured pass/fail analysis for geometry.
Two-layer design (same pattern as doc_analyzer + geometry_analyzer):
- Pure analysis: takes ShapeInfo dataclasses, returns QualityReport
- FreeCAD integration: takes FreeCAD Document, delegates to pure analysis
"""

@dataclass
class QualityIssue:
    code: str        # "NO_SOLID", "MULTI_SOLID", etc.
    severity: str    # "fail" | "warn"
    message: str
    suggestion: str = ""

@dataclass
class QualityReport:
    passed: bool
    severity: str    # "ok" | "warn" | "fail"
    issues: list[QualityIssue]
    summary: str = ""
```

> 📌 **德勤落点（三条）**：
> ① **补上缺口 F（验收未绑定具体提交）**：德勤的 `artifacts` 表应带
>    `severity`（ok/warn/fail）+ `issues[]`（`code` 机器可读 + `message` + `suggestion`），
>    而不是只有一个布尔通过。
> ② **两级严重度**（warn/fail）正好对应德勤 **observe/dry/execute 三档灰度**：
>    `warn` → 记事实不动手；`fail` → 拒收并要求人工。**分级不是文案，是调度策略的输入**。
> ③ **「纯分析层不需要宿主就能测」** = 与 ADR 0001 同一原则（循环无 Qt 可测）。
>    德勤的校验器若绑死在执行器里，就**无法单测**——必须做成纯函数层 + 宿主适配层。
>
> 另：`severity` 分级与 10-skill 清单里 Skill 06「图纸合规自检」的输出「**问题分级**」完全同构——
> **两个独立项目给出同一套分级结构**，可以放心引用。

### 1.3 `agent/tool_defs.py`：工具用 JSON Schema 声明

5 个工具（OpenAI-compatible `tools` 参数），实测描述节选：

| 工具 | 实测描述要点 | 对德勤 |
|---|---|---|
| `execute_code` | 「The 'cq' module is **pre-injected** — use `cq.Workplane` chain API … **Variables persist between calls — reuse them directly**」 | 「**中立 IR + adapter 翻译**」范式：模型说 CadQuery 风格链式代码，运行层转 FreeCAD Part API |
| **`undo_last`** | 「Undo the last `execute_code` operation by **restoring the document snapshot**. Use when code produces incorrect geometry or causes errors.」 | ★ 见下 |
| `capture_view` | 「Capture the current FreeCAD 3D viewport as a screenshot and **analyze it using a vision AI model**」 | ⚠️ 见 §2 分歧点 |
| `analyze_image` | 分析用户上传的参考图（草图/照片） | 输入侧多模态 |
| `export_step` | 导出 STEP / IGES / STL / OBJ | 产物落地 |

> 📌 **`undo_last` 是本篇最值钱的一个设计**：
> **回滚被做成 Agent 可调用的「工具」，而不是内核的异常处理路径。**
> 它的描述明说「Use when code produces incorrect geometry or causes errors」——
> **错误恢复是一条一等的能力路径**。
>
> 这正好接上：
> - T3 Code 的 `rollbackThread`（我昨晚笔记的**缺口 E 能力声明**里的一个真实条目）
> - 德勤内核 v0.1 的空白：`_finish` 只写终态，**失败没有回滚路径**
> - `core/snapshot.py`（16.6 KB）+ 仓库根的 `snapshots/` 目录 = 快照是**执行环境的资源**，不是内核的状态
>
> **德勤落点**：`AgentCapabilities` 里加一条 `supports_rollback`，并把回滚做成**执行器契约的一部分**——
> 声明「支持快照式回滚」的执行器，才能被编排器安排「生成→校验→回滚→重试」这类工作流。

---

## 2. ⚠️ 一个必须诚实指出的**路线分歧**

同一件事，两条路线：

| | **CadAgent** | **AgentSCAD** |
|---|---|---|
| 几何是否正确，谁说了算 | `capture_view` = **截图 + 视觉模型分析** | README 原文：「checked by **deterministic code instead of by asking a model whether it looks right**」 |
| 模型参与判断 | ✅ 模型看截图 | ❌ 模型不参与判定 |
| 配套 | `core/quality.py` 确定性检查（NO_SOLID 等） | `manifoldness / wall thickness / bounds / hole connectivity` 实测 |

> 📌 **德勤的立场必须是「以确定性校验为主」**（这已是既定架构定调「内核不调 LLM」）。
> CadAgent 的 `capture_view` 可以作为**执行器侧的补充信号**（覆盖确定性检查判不了的视觉问题），
> 但**绝不能进内核**。
>
> **这个区分必须写进德勤方案**，否则客户评审会问：
> 「凭什么 AI 说通过就算通过？」——我们需要能回答：
> **「内核不做任何模型判断；确定性校验器分级（ok/warn/fail）出具；模型只能提供输入，不能出具结论。」**

---

## 3. ★★ ReAct 循环 = attempt 级 fencing 的**现实证据**

CadAgent 的核心流程（信息图原文）：

```
输入需求 → 任务规划 → 生成 CAD 代码 → 在 FreeCAD 中渲染 → 自我检查 → 迭代修改
                                              ↑                          │
                                              └──────────────────────────┘
```

代码侧对应 `agent/loop.py`（26 KB）+ `agent/react_parser.py`（5.7 KB），
产出三种动作：`CallLlmAction` / `ExecuteToolsAction` / `FinishAction`。

> **德勤内核 v0.1 是单次派发**：`queued → running → finished`，**没有 ReAct 循环**。
> 这**不是缺陷，是分工**——内核保持确定性，修正循环放在执行器侧（`agent/loop.py`）。
>
> **但由此产生一个硬需求**：
> **ReAct 循环 = 同一任务的第 1 次、第 2 次、第 N 次尝试。**
> 这正是我昨晚《跨 Harness 编排器设计对标》定位的**缺口 A（写回没有 attempt 级 fencing）**——
> CadAgent 的 `code_fixes.py`（**23.7 KB**，「修正」逻辑的主要实现）让这一点从"理论上该有"变成
> **"每个真实项目都会遇到"**。
>
> **如果不做 attempt 级 fencing，ReAct 循环必然出错**：
> 第 1 轮的错误修正结果迟到，覆盖第 2 轮的进展 → 模型收到矛盾的反馈 → 循环发散。
>
> 📌 **德勤落点（建议写进汇报）**：
> > 「**执行器侧的自动修正循环（ReAct），要求内核提供 attempt 级执行权 fencing。**
> > 这是我们在对标 CAD Agent 项目时发现的一条硬需求：不是我们想象的复杂度，是这类系统的共性。」
>
> 补上缺口 A（`active_attempt_id` + CAS 写回）后，德勤内核就能安全地托管
> 「生成→校验→回滚→重试」这类多轮工作流——而这正是 CAD/EDA/CAE 类 Agent 平台的通用工作流。

---

## 4. 集群第 7 个样本 + 新收敛一条

vault 内 CAD/Agent 内核主题已 **7 篇**：

| # | 笔记 | 领域 | 许可 | 贡献的同构要素 |
|---|---|---|---|---|
| 1 | Blueprint（Claude Code Skill）12-02 | 草图→参数化 3D | — | 差异清单为空才停 / 尺寸标签优先于像素 / 渐进披露 |
| 2 | solidworks-automation-skill 12-03 | 桌面 CAD | MIT | 能力分级 / 交付新鲜度门禁 / 数值容差验收 |
| 3 | AgentSCAD 12-04 上午 | Web CAD | MIT | DELIVERED 与验收分离 / 确定性代码校验 / 歧义必问 |
| 4 | solidcore 12-04 上午 | 几何内核 | Apache-2.0 | safe / deterministic / wasm-compatible |
| 5 | brep-conformance 12-04 上午 | 能力测评 | Apache-2.0 | pass-through adapter / unsupported 明列 / adapter 独立审 |
| 6 | 10-skill 清单 + text-to-cad 12-04 晚 | CAD AI 能力全景 | MIT | 4 段式契约模板 / 「门」式凭据隔离 / 多宿主适配 |
| 7 | **CadAgent 12-04 晚** | FreeCAD 插件 | MIT | **ADR 架构决策记录** / **分级质量门禁（ok/warn/fail）** / **快照回滚作为工具** / **ReAct 循环 → attempt fencing 需求** |

**收敛出的共同骨架（7 个样本一致）**：
```
① 能力分级/边界声明          → 会什么、不会什么、边界在哪
② 产物是源码不是快照/图片     → 可读、可编辑、可复算
③ 确定性校验而非模型判断      → 能用代码判的绝不让模型判
④ 事实与验收分离 + 证据链     → 交付 ≠ 达标 ≠ 客户验收
⑤ 歧义必须停下问人           → 不静默替客户做决定
⑥ 凭据隔离在执行器侧         → 模型与内核永不接触原始凭据
⑦ ★ 架构取舍要写成 ADR        → 交付物里记录「一个决定约束了哪几件事」
⑧ ★ 执行器侧承担修正循环      → 内核只记录，attempt 级 fencing 保障正确性
```

> ⚠️ **诚实边界（不变）**：7 个样本仍**全部落在 CAD / 硬件设计一个垂直领域**。
> 跨行业普适性未证明。汇报口径：**「已在一个垂直领域由 7 个独立项目反复验证」**。
> 唯一可跨行业单引的是 **⑥ 凭据隔离**（通用安全模式）与 **⑦ ADR 交付规范**（通用工程实践）。

---

## 5. 建议动作（并入德勤 v0.2）

| 优先级 | 动作 | 来源 |
|---|---|---|
| **P0** | **attempt 级 fencing**（`active_attempt_id` + CAS 写回 + `late_result_discarded` 事实）——**现在有了第二个独立证据**（ReAct 循环） | 本文 §3 + T3 Code |
| **P0** | `AgentCapabilities` 加 `supports_rollback`；回滚做成**执行器契约**而非内核异常处理 | 本文 §1.3 |
| **P1** | `artifacts` 表加 `severity`（ok/warn/fail）+ `issues[]`（code/message/suggestion）——**分级要能驱动调度，不只是展示** | 本文 §1.2 |
| **P1** | 校验器做成**纯分析层 + 宿主适配层**两层，保证可单测 | 本文 §1.2 |
| **P1** | 交付物加 `adr/000N-*.md`：**一个决定 → 约束了哪几件事** | 本文 §1.1 |
| **P1** | 方案里写明「**内核不做任何模型判断；模型只能提供输入，不能出具结论**」——正面回应客户质疑 | 本文 §2 |

---

## 6. 来源与核验记录

| 对象 | 地址 | 核验方式 |
|---|---|---|
| 公众号原文 | `mp.weixin.qq.com/s/zWLb6hDfm31b_9I8Omkk9w` | 贴图号：`og:description` 取全文（1087 字）+ 3 张图下载转录（人工核对信息图与界面截图） |
| CadAgent | `github.com/SSSSSia/CadAgent` | API：★10/forks1/MIT/Python、根目录树、`adr/` `agent/` `core/` 目录、`adr/0001` 全文、`tool_defs.py` 工具全表、`quality.py` 数据结构、`token_budget.py` 开头（GLM-5.1 ~32K 上下文、预留 8K、中英混合 token 估算 1.5/4 字每 token） |

**许可**：CadAgent **MIT** ✅（依赖 FreeCAD，FreeCAD 自身为 GPL 系，二次分发时需注意）

---

*生成时间：2026-12-04。核验方式：GitHub contents API 取原文 → 逐条比对文章口径。*
