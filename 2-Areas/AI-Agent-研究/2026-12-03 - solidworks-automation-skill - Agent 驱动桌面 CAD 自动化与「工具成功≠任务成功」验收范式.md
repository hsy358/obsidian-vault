---
title: solidworks-automation-skill —— Agent 驱动桌面 CAD 自动化，与「工具成功 ≠ 任务成功」的验收范式
date: 2026-12-03
type: research-note
subject: github.com/wzyn20051216/solidworks-automation-skill（MIT / Python 84,845 行 / 2026-03-17 建仓 / 2,945★）
tags: [Agent工具化, MCP, CAD自动化, 桌面自动化, 验收闸门, 能力分级, 证据链, 静默失败, 工具schema成本, 德勤项目, 许可红线, SolidWorks]
related_notes:
  - ../公众号文章/2026-11-25 - 2.7K Star！solidworks-automation-skill：机械工程师说句人话，SolidWorks 自己建模出工程图，做完还自己量尺寸挑错.md
  - ../../1-Projects/德勤/AI-Native/2026-11-05 - 德勤 Agent 调度内核原型 v0.1 - 实现与验收.md
  - 2026-11-19 - rust-anything - AI Agent 驱动的渐进式 Rust 重写（录制-对拍-闸门）与德勤执行器验收借鉴.md
---

# solidworks-automation-skill 分析（2026-12-03）

> **一句话**：一个 2,945★ 的开源项目，让 Claude / Codex / Cursor 通过 **COM 接口**直接操作本机 SolidWorks —— 草图、拉伸、打孔、装配、出 GB/T 工程图、导 PDF 全流程；
> 它真正的价值不在 CAD，而在**把「Agent 声称做完」变成「可举证做完」的工程范式**：能力分级 + 交付新鲜度门禁 + 结果回读 + 未确认清单。
> ⚠️ **许可：MIT**（商用友好，与 HALO / Datawhale 的非商业红线不同类）；**仅支持 Windows + 已授权 SolidWorks**，macOS / Linux 直接拒绝安装。

---

## 0. 事实核实（2026-12-03 抓取，仓库实况 vs 文章口径）

| 项 | 文章口径（2026-11-25） | 仓库实况（2026-12-03） | 结论 |
|---|---|---|---|
| Star | 2,674 | **2,945**（fork 257，11 open issues） | 一致，曲线正常 |
| License | 未提 | **MIT** | ✅ 可商用，与 HALO(Apple 专有)/Datawhale(CC BY-NC-SA) **不同类** |
| 语言 / 规模 | 84,845 行 Python、1,287 测试 | Python 主，仓库树 733 项 | 一致 |
| 能力等级 | verified 8 / pilot 28 / 未实现 1（共 37） | `capabilities.yaml` 实测 **verified 8 / pilot 28 / not_implemented 1** | ✅ 逐条数对得上 |
| `verified_versions` | solidworks ["2024","2026"] | 同；autocad ["2024"] | ✅ 2027 至今**仍未验证** |
| 交付门禁 | README + `references/delivery-freshness.md` | 存在，内容与文章描述一致 | ✅ |
| `golden-workflows.yaml` | 双指夹爪公差例 | `guide_hole_diameter_mm: 8.0075` / `shaft 7.9905` / `ISO 286-2 H7/g6` / `[7.986,7.995]` vs `[8,8.015]` / `unconfirmed` 5 条 | ✅ 一字不差 |
| issue #15（31 文档 / 2.1GB / sldappu） | 引用 | 真实存在，已 closed，作者提 `DocGuard(max_docs=8)` | ✅ |
| issue #13（`extrude_cut()` 返回 None 静默失效） | 引用 | 真实存在，已 closed；**包围盒自检会误判成功** | ✅ |
| issue #93（SolidWorks 2027 孔特征恒失败） | 「两天前刚提、还没人接」 | **已于 2026-12-02 由作者回复并 closed** | ⚠️ 需更新口径 |
| issue #40（66 工具 = 23,404 token） | 引用 | 真实存在，已 closed，催生「发现模式」 | ✅ |
| 签名 | `.sig` ≠ 代码签名 | `SECURITY.md` 明写「官方开源构建目前未提供商业代码签名」，`.sig` 是 Tauri minisign 更新包签名 | ✅ |

**仓库自划的三条边界**（写在 README 顶部，主动交代）：远端**不存在** CAD 真机证据（无自托管 Runner，Windows 回归工作流为手动触发）；本机通过 ≠ 跨机器通过；CI 通过 ≠ 治理闭环。
→ 这是我在这个品类里第一次见到把「我的 CI 没覆盖什么」写进主 README 的项目。

---

## 1. 三个入口，一份能力清单

| 入口 | 形态 | 适用 |
|---|---|---|
| Skill | Root Skill + Subskills，按需加载 | 支持 skill 的客户端 |
| MCP | 标准协议，`tools/list` 全量暴露（66 工具） | 通用 MCP 客户端 |
| CAD Studio | Tauri 桌面端，有界面 | 人工介入 / 队列调度 |

三个入口**共用同一份 `capabilities.yaml`** —— 这一点比任何单个功能都重要：能力清单是唯一事实源，入口只是分发形态。

### 能力清单结构（可直接抄）

```jsonc
{
  "verified_versions": { "solidworks": ["2024","2026"], "autocad": ["2024"] },
  "backend_catalog": {                      // 5 类后端，各自标注 suitable_for / limitations
    "solidworks-com-pywin32":  { "runtime": "out_of_process_automation", ... },
    "solidworks-com-comtypes": { "runtime": "out_of_process_automation", ... },
    "solidworks-csharp-pia":  { "runtime": "out_of_process_managed_addin", ... },
    "solidworks-csharp-addin": { "runtime": "in_process_managed_addin", ... },
    "solidworks-native-cpp":   { "runtime": "in_process_unmanaged", ... }
  },
  "capabilities": [ { "level": "verified|pilot|not_implemented", "verified_versions": [...], ... } ]
}
```

**关键设计：找不到能力时返回结构化 `CAPABILITY_GAP`**，交还 Agent 去查证，**而不是**「做不了」也不是硬编一段跑过去。这是把「能力缺口」显式建模成协议的一部分。

---

## 2. 最值得抄的四条工程方法

### 2.1 「Tool success is not treated as task success」（README 第一行）

对应三层机制：

**① 能力路由**：AI 要做的事没有 `verified` 能力 → 返回 `CAPABILITY_GAP`，交还 Agent 查 API 文档。

**② 交付新鲜度门禁**（`references/delivery-freshness.md`，写得极细）：

| 账本 `producedThisRun` | 证据 | 交付判断 |
|---|---|---|
| `true` | 旧文件 SHA-256 已变化，或完整基线证明其为新文件 | 可进入后续检查 |
| `false` | 文件内容与执行前相同 | **拒绝**作为本轮交付 |
| `null` / 缺失 | 无基线、基线不完整、范围外路径、格式未覆盖 | **待复核**，不自动交付 |

- 基线由 **worker 在调执行器前**生成 SHA-256，**执行器自报的基线不能覆盖 worker 的取证结果** → 「不可信自证」原则的教科书实现。
- 只改时间戳**不通过**；新旧文件混在一个交付列表时，旧文件**不能被新文件的通过结果掩盖**；改 `kind` 字段也不能豁免。
- 旧版纯字典基线只能比较已记录文件的 SHA-256，**不能证明未记录文件为新增** → 缺证据即降级待复核。
- **诚实声明**：新鲜度只证明文件新增/变化，**不证明**模型尺寸正确、STEP 能打开、工程图满足制造要求。

**③ 结果回读**：建完读体积、质量、包围盒、孔位，跟要求对公差。

### 2.2 验收量化到数值容差（`golden-workflows.yaml`）

不是「看着差不多」，而是：
```jsonc
"real_acceptance_2026": {
  "length_tolerance_mm": 0.02, "volume_tolerance_mm3": 0.1,
  "guide_hole_diameter_mm": 8.0075, "shaft": 7.9905,
  "fit": { "basis": "ISO 286-2 H7/g6; primary manufacturer tables, engineering release pending",
           "shaft_limits_mm": [7.986, 7.995], "hole_limits_mm": [8, 8.015],
           "clearance_limits_mm": [0.005, 0.029],
           "shaft_source": "https://sg.misumi-ec.com/pdf/fa/2013/p226.pdf",
           "unconfirmed": ["dual-guide position and parallelism tolerance", "axial stack length tolerance",
                           "rivet head forming and clamp preload", "mount and rivet hole tolerances",
                           "wear lubrication surface finish and heat treatment"] }
}
```
→ **公差有依据（标准号 + 厂商具体型号页 URL）、上下限成对给、没确认的单独列 `unconfirmed`。**

### 2.3 静默失败的唯一可靠判据

issue #13：`extrude_cut()` 参数位次写错 → **返回 None，不抛异常、不打日志** → 草图悬空、模型没变化、流程继续往下走。
更坑的是：**包围盒自检会把未消耗的草图算进包围盒 → 误判成成功**。

可靠判据只有一个：**特征树里存在「未被特征消耗的草图」**。这是 SolidWorks API 的固有性质，不是项目 bug，但选它的人必须知道。

### 2.4 工具 schema 成本治理（issue #40）

MCP 一连上就把 66 个工具全塞进上下文：`tools/list` 响应 104,516 字符 ≈ **23,404 token**，用户还没开口就先付掉了。
→ 催生「发现模式」：默认只暴露 3 个检索入口（`search_tools` / `call_tool`），其余按需检索。issue 里作者的垫片实测：2 个工具 256 token（对比 8 万多 token 降到 356）。
→ **装之前必须先确认自己在哪种模式**，否则每轮对话都在为几十个工具的 schema 付钱。

---

## 3. 三个真实坑（作者主动交代，非被挖）

| 坑 | 现象 | 作者的处置 |
|---|---|---|
| **文档堆积搞崩宿主** | 一次批量会话堆到 **31 个打开文档**，`SLDWORKS.exe` 吃到 **2.1 GB**，崩在 `sldappu:00474a7c`；崩溃残留 `~$` 锁文件导致后续保存报「错误码 1」，必须先删 | 立规矩：**一个零件一个文档、保存后立刻关闭、单次会话文档数 ≤ 8**；新增 `DocGuard(max_docs=8)` 只关「未保存的 零件N」和指定工作目录文档，**绝不碰用户自己的文件** |
| **静默失败** | `extrude_cut()` 返回 None 不报错 | 以「悬空草图」为判据；批量建模后遍历特征树自检 |
| **2027 版暂不可用** | SolidWorks 2027 SP0 孔特征 `FeatureCut4` 恒失败、`cut=true` 生成凸台、PDF 导出与 `inspect_native_geometry` 报错 | issue #93 已于 2026-12-02 closed（作者已回复），但 `verified_versions` **仍只有 2024/2026** → **升级宿主软件前先看清单** |

**另有两条容易误读的**：
- `.sig` ≠ 代码签名 → 那是 Tauri 更新器的 minisign 签名（防更新包被替换），`SECURITY.md` 明写无商业代码签名；首次被 SmartScreen 拦是**预期行为**，不是中毒。
- `SECURITY.md` 信任边界写得很清楚：CAD / 跨目录 / 网络 / 删除 / Git 推送属于**危险能力，必须过策略门禁**；**AI 输出不能替代机械工程师的尺寸、材料、载荷、安全和制造复核**。

---

## 4. 对德勤项目的落点

> 前提不变：**Hermes Agent v0.14 仍是德勤项目 Agent 框架的唯一选择**（6-29 决策）。本项目是**方法论借鉴**，不是框架选型。

| # | 借鉴点 | 落到哪里 |
|---|---|---|
| **B1** | **能力目录三件套**：等级（verified/pilot）+ 版本范围 + 缺口结构化返回（`CAPABILITY_GAP`） | 我们 MVP 的**执行器能力注册表**：每个执行器能力登记 `level` / `verified_env` / `limitations`；派活前查表，缺能力**显式交还 Agent**而非降级瞎做 |
| **B2** | **交付证据三态**（`true` / `false` / `null`→待复核）+ worker 取证优先于执行器自报 | 我们治理层的**证据链交付闸门**照抄三态；铁律：**执行器自报不能覆盖 worker 侧取证** |
| **B3** | **工具 schema 分层暴露**（全量 vs discovery 按需） | 我们 MCP/工具注册**不要把全量 schema 常驻上下文**；何大人 66 工具 ≈ 23K token 的教训直接适用于德勤 MVP 的工具集设计 |
| **B4** | **会话资源预算硬上限**（文档 ≤ 8，一个零件一个文档，保存即关） | 与我们内核 `MAX_HOPS=8` 同构 → 可加**「会话资源预算」**维度（并发数/驻留句柄/上下文占用），预算超限即熔断 |
| **B5** | **未确认清单进交付物**（`unconfirmed` 列表 + 公差来源 URL + `engineering release pending`） | 我们评审报告模板加 **`unconfirmed` / `open_questions` 段**：宁可显式写「还没确认」，也不让 Agent 编一个看起来完整的结论 |
| **B6** | **静默失败探针选型准则** | 验收探针必须选**能区分「真做了」与「静默失败」**的量；且要防「自检指标被失败态污染」（包围盒算进悬空草图 = 假阳性） |
| **B7** | **能力等级 `pilot` ≈ 我方「首投 observe 灰度」** | 内核下限第 8 条「首投 observe 灰度」正好可以借鉴这个**分级 + 比例披露**的表达方式：verified 8 / pilot 28 / 未实现 1，把「未实现」也公开 |

**最有价值的一句**（可作为德勤交付纪律的 slogan 候选）：
> **Tool success is not treated as task success.** —— 工具调用成功，不代表任务完成。

**次有价值的一句**（来自作者对 CI 边界的自曝）：
> 本机通过 ≠ 跨机器通过；CI 通过 ≠ 治理闭环。

### 一句话总结（给汇报用）
这个项目对德勤的直接价值**不在 CAD，在「如何证明 Agent 真做完了」**：能力分级 + 缺口交还 + 三态证据闸门 + 未确认清单 + 静默失败判据，五件套可以直接映射到我们执行器验收与交付证据链的设计上；而 MIT 许可意味着**读方法、自研实现、合法商用**，没有 HALO / Datawhale 那种许可红线。

---

## 5. 风险与边界

- ❌ **不能进我们的交付物做依赖**：它绑定 SolidWorks COM + Windows + 正版授权；原生 `SLDPRT` 只能靠本机 COM 生成，零成本路线只能是 FreeCAD + 开源 CAD，但工厂收不了原生文件。
- ⚠️ **远端无 CAD 真机证据**：Windows 回归工作流是手动触发、当前跑不了 → 任何「验证通过」的口径必须带环境限定。
- ⚠️ **2027 版能力清单未更新**，升级宿主前需重新验证。
- ℹ️ 本仓库主语言 Python、测试 1,287 个、7 位贡献者但 **96% 提交来自同一人** → 单点依赖，作者自己公开了这一点。

---

## 附：原始资料

- 公众号原文（已存档）：`../公众号文章/2026-11-25 - 2.7K Star！solidworks-automation-skill：...md`
- 项目地址：https://github.com/wzyn20051216/solidworks-automation-skill
- 关键文件：`capabilities.yaml`（能力清单）、`golden-workflows.yaml`（验收容差）、`references/delivery-freshness.md`（交付门禁）、`SECURITY.md`（信任边界）、`README.md` 第 7 行（tool success ≠ task success）
- 核实方式：GitHub REST API（repo 元数据 / issue #13 #15 #40 #93 + comments）+ raw 文件直取（README.md / capabilities.yaml / golden-workflows.yaml / references/delivery-freshness.md / SECURITY.md）
