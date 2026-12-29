---
title: "OmniCAD-Skill —— 证据驱动二维 CAD 制图与验收（OQA 三层证据 × 哈希绑定复核 × 交付物泄漏扫描）与德勤落点"
type: research-note
created: 2026-12-16
source_article: "https://mp.weixin.qq.com/s/iFQmSDJ_oAaA18ImbuTooQ"
source_article_file: "1-Projects/德勤/物理AI实验室/公众号文章/2026-11-29 - AI 画的 CAD 图纸，终于能拿进 AutoCAD 改了.md"
repo: "https://github.com/Haruhi764/OmniCAD-Skill"
license: "MIT"
tags: [CAD, Agent-Skills, 可证伪验收, OQA, 哈希锁, 交付物卫生, 德勤落点]
---

# OmniCAD-Skill —— 证据驱动的二维 CAD 制图与验收

> **一句话**：给 Codex 用的开源二维 CAD 绘图 Skill，输出**可编辑 DXF/DWG**（不是图片），并把「验收」做成**带证据的流程环节**——几何实测对标注、原生 DWG 重开可逆编辑、**独立双次打印逐页对照**、复核证据**绑 SHA-256**、交付物**内部备注泄漏扫描**。
> **⭐ 本篇是迄今为止 CAD 域最完整的一份「可证伪验收」公开样本**：验收引擎**零模型调用**（`model_calls: 0`），全部由确定性代码判定。
> **口径**：属 CAD/工程交付线，**不参与 Agent 框架选型**（Hermes v0.14 仍是德勤唯一框架，2026-06-29 决策不变）。

---

## 0. 核实基线（GitHub API + 仓库实读，2026-12-16）

| 项 | 值 | 备注 |
|---|---|---|
| 仓库 | `Haruhi764/OmniCAD-Skill` | API |
| 许可 | **MIT**（LICENSE 文件在仓，README 徽章一致） | ✅ 绿灯，可进商业交付物 |
| ⭐ / fork / issue | **500 / 67 / 7** | 文章发表日（11-29）为「★273 / fork 40」→ 两周多涨到 500 |
| 建仓 / 最后推送 | **2026-11-19** / 2026-12-07 | 已 9 天未推，issue 7 个未收 |
| 版本 | **V1.3.0**（有 Release + `SHA256SUMS.txt`） | tag `v1.3.0` |
| 体积 | 98 文件 / Python / repo 2440 KB | 全量 tree 实读 |
| CI | **有**：`ubuntu-latest × windows-latest` × **Python 3.10–3.14**（10 组） | build wheel → `verify_wheel_source.py` → `pip check` → unittest |
| 测试 | `tests/` **16 个测试文件**；官方记录 **43 项离线测试**（V1.1 为 27 项） | `references/validation.md` |
| 源码 | `src/omnicad/` 30 个模块（oqa / acceptance / formal / capabilities / supervisor / native_worker / draft_audit / pdfquality …） | — |
| 文档 | `references/` 18 篇（validation / acceptance-v12 / provenance / evidence-index / drafting-v13 / lt-compatibility …） | — |
| 姊妹项目 | 同作者 **OmniSolidWorks-Skill**（三维对应物）+ 规划 Revit | README 开发计划 |

⚠️ **文章口径 vs 仓库口径**：文章写「星数昨天是三百上下、建仓 2026-11-19、MIT、★273/fork 40」→ 属实（那是 11-29 的快照），现在已 **500 星**；引用时用当前值。

---

## 1. 交付物形态：DXF 图元，不是图片

- 输出 **DXF**（二维工程图通用交换格式）：轴、法兰、墙线、门窗、尺寸标注都是**有图层的真实图元**，在 AutoCAD 里逐根可选中、可改、可标。
- **纯 DXF 流程零 CAD 软件依赖**（Python 3.10+ 独立环境）；需要 Windows **完整版** AutoCAD 才出**原生 DWG + PDF**。
- 机械 / 土木 / 建筑 / 食品工艺 / 车间布置 **五类专业**各有对应验收规则。
- 仓库公开两个**可复现案例**（合成参数）：阶梯传动轴 `examples/shaft-c.json`（总长 240 mm、五段轴径、键槽与剖视）、带凸台法兰 `examples/flange-b.json`（外径 160 mm、孔径 50 mm、6 × Ø12 / PCD 120）；**客户图纸不公开**（样本全合成）。

**CLI 表面**（很克制）：`intake`（来源登记 + 本地哈希缓存）→ `build` → `audit` → `oqa` / `accept` → `publish` → `revise`（只支持 `move` 与 `set_text`）→ `doctor`（装环境/目录/版本绑定/中断排查）→ `capabilities --year` → `mechanical`（把轴/法兰参数表编译成 manifest）。

---

## 2. ⭐⭐ OQA：三层证据 + 「硬错误不可被高分抵消」

`src/omnicad/oqa.py` 实读（15.6 KB）——这是本篇核心。

**证据层（README 表述）**
| 层 | 验证内容 |
|---|---|
| 01 / 几何与尺寸 | 实体结构、坐标、长度、半径、闭合，及**尺寸实测值与标注显示值一致性** |
| 02 / 原生 CAD 与出图 | DWG 重开、可逆编辑、DXF 回读、PDF 结构、纸张、**独立双次打印对照** |
| 03 / 追溯与复核 | 成果哈希、视觉证据、**尚未解决的工程要求** |

**代码里的三档证据级别**：`automated`（纯代码）/ `AutoCAD`（原生实机证据）/ `manual`（人工，未核实）。
**状态机**：`passed` / `failed` / **`unverified`（待验收）**——**缺证据不是通过，是 pending**。

**验收合同（`accept --contract`，`references/acceptance-v12.md`）**
```json
{"model_units": 4, "dimension_display_tolerance": 0.001,
 "roles": {
   "geometry": [{"layer":"BOUNDARY","type":"LWPOLYLINE","count":1,"field":"closed","values":[true]}],
   "axes":     [{"layer":"GRID","type":"LINE","count":1,"field":"length","values":[6000],"tolerance":0.001}],
   "elevations":[{"layer":"LEVEL","type":"TEXT","count":1,"field":"text","values":["+0.000"]}]}}
```
- 支持字段：`length` / `radius` / `measurement` / `text` / `closed` / **`endpoints`**。
- `endpoints` 用**二分图匹配**做位置配对 → **不依赖顺序**；但**反向不通过**（起终点顺序必须一致）。
- 每个 numeric role **必须显式给正的有限容差**；且官方明写：「容差是数字比较阈值，**不代表加工或施工公差**」。
- **硬门槛 vs 质量分**：重复尺寸、视觉文字/字体、布局/比例、PDF 视觉检查各计 1 分，**显示「得分/可得分 + 未验证数」**；原文写明「**它不是跨专业百分制，没有用高分补偿关键失败的机制**」。

**⭐ 三个「防作弊」细节（最值得抄）**
1. **绑定实测而非标签文本**：`validation.md` 原话 —— 「Geometry checks need to bind expected coordinates and actual measurement, **not just label text**. Regression checks detect a changed native dimension **even if its text is overridden to the expected number**.」→ **标注数字改成对的、几何是错的，必须能被抓出来**。
2. **原生证据必须是原生证据**：「对交换包仅可报告返回文件审计，**不能制造 AutoCAD 实测记录**」；DWG 路径要 `editable_reopened` + `model_entities` + **实际编辑并还原的样本**（`dwg_edit_samples`）+ **重开同一 DWG 后的第二次独立打印**与 PDF 逐页对照（`verify_print(first, second, dpi=100)` → 像素级 `ImageChops.difference`）。
3. **复核文件只能凭 SHA-256 生效**：审查 JSON 里 `{"sha256":{"dxf":…,"dwg":…,"pdf":…}, "checks":{…}}`，**只有哈希与实际成果一致时才被采纳**；人工复核**只能解除被明确列为 unverified 的人工项，不能覆盖失败的几何、缺失的文件或实机证据**。

**⭐ 验收引擎自身零模型调用**：`oqa` 返回体里 `model_calls: 0, tokens: None` → **判定全部由确定性代码完成**。这是「内核不做模型判断」在 CAD 域的第三次印证（此前：Forma/Sculta 几何不变量、AGH 账本）。

---

## 3. ⭐⭐ 交付物卫生：正式图纸里的「内部备注泄漏扫描」

`src/omnicad/formal.py`（3.2 KB，实读）——**本篇最独特的一块**。

用正则扫描**所有 layout 的实体文本、属性、嵌套块、图层名 / 块名 / 图层名**，命中下列任一标记即列为待复核：
`待确认 / 待定位 / 待核实 / 待布置 / 待统一 / 待复核 / 待补充 / 待定`、`资料不足`、`设计(存在)冲突`、`AI检查记录`、`(内部|临时)(检查|审图|工作|说明|备注)`、`按老师意见`、`FORINTERNALUSE`、`INTERNALREVIEWONLY`、`TBD`、`Codex / ChatGPT / OpenAI / AI Generated`、以及**本地路径** `C:\...\.(py|lsp|scr)`；另外扫 `DEBUG*` / `AUTOMATION_TEST` / `TEMP_TEST` 命名的图层块；PDF 侧只扫 `/Title /Author /Subject /Keywords`（保留真实 producer/provenance）。

**设计姿态极对**：docstring 明写
> 「A match calls for review. **Never erase an entity based on a keyword alone.**」
> 「Unreferenced block definitions and CAD xrefs are outside this scan.」

→ **标记 ≠ 自动删除**，只升级为人工复核项；扫描边界也自我声明。
配套：`acceptance-v12.md` 写「**正式成果不写任何内部待确认文字**」。

> ⭐ **德勤对应**：金融 / 政务客户交付物最怕「内部备注、待确认标记、AI 痕迹、机器绝对路径」流到正式文件。这是可直接抄的**交付物卫生扫描器**，且与我们的「refusal 是一等返回」「缺口显式化」是同一族纪律。

---

## 4. 复杂度分级与边界：L1–L5 + 「不承诺」清单

`SKILL.md` 与 README 的任务复杂度分级（**描述任务规模，不是实测容量上限**）：

| 级 | 场景 | 定位 |
|---|---|---|
| L1 | 1 个简单零件 / 单视图 / 基础标注 | 🟢 重点保障 |
| L2 | 1–3 常规视图 / 明确尺寸复绘 / 图层整理 / 简单平面图 | 🟢 推荐 |
| L3 | 多视图、10–30 台设备布置、工艺流程图 | 🟡 有条件适用，必要时分段执行 |
| L4 | 多张互相关联施工图、大型场布、专业构件库匹配 | 🟠 探索阶段，**不承诺可靠交付** |
| L5 | 从零独立工程方案、结构计算、专业仿真、全面规范审查 | 🔴 **非当前适用范围** |

**边界写法（可直接抄的免责体例）**
- 「以上数字仅帮助理解任务规模，**不是实测容量上限、成功率或交付承诺**。」
- 「**不保证一次成功、固定耗时或 Token 消耗**。自动检查用于辅助发现错误，不替代专业工程审查；用于施工、生产或工程安全的图纸**应经专业人员审核**。」
- 「**缺失关键参数时，不应由 AI 擅自补造**」「never invent critical design parameters」。
- 「能力边界**不是回避已有缺陷的理由**」（范围内 bug 要算 bug）。
- SKILL.md：「Do not promise unsupported compatibility, fixed runtime, token cost or success rates.」
- SKILL.md：「**Preserve all required hard gates and professional review; lower complexity is not permission to bypass evidence requirements.**」（难度低 ≠ 可绕过证据要求）

**与 AutoCAD 版本的关系**：`capabilities.py` 用 **HKCR 注册表读取**（`CurVer` 仅作诊断，实际 COM 调用用基础 ProgID）、按 `RELEASE_PROGIDS` 逐版本定位可执行文件，多版本共存时要求显式 `--year`（否则抛 `VersionConflict`）；**注册目标不可信时明确报 `unverified`，绝不假装验证过**。

---

## 5. 工程完备度（对照此前几篇 CAD 笔记的差距）

| 维度 | solidworks-automation-skill（12-03） | Pascal Editor（12-06） | **OmniCAD-Skill（12-16）** |
|---|---|---|---|
| 许可 | MIT | MIT | **MIT** |
| CI | 无 | 无 | **有**（2 OS × 5 Python） |
| 测试 | 无 | 无 | **16 文件 / 43 项** |
| 原生软件真机证据 | 无（仅本机） | — | **AutoCAD 2023 实测**（重开 6 实体 / 5 类对象可逆编辑 / 独立二次打印） |
| 验收零模型调用 | 布尔能力分级 | 四段式架构 | **`model_calls: 0`** + 三档证据级别 + pending 态 |
| 复核证据绑定 | SHA-256 基线取证 | 精确哈希 | **审查文件 SHA-256 绑定，失效自动作废** |
| 交付物卫生 | — | 「这不能证明什么」段 | **正式图纸内部备注/AI 痕迹泄漏扫描** |
| 独立第三方复核 | 无 | 无 | 无（作者自测，**但证据链最完整**） |

**其他工程细节**
- `references/provenance.md`：**第三方 skill 文本与代码一律不 vendor**（逐项列出「用了什么方法、没抄什么」）→ **MIT 许可干净度是本批 CAD 项目里最高的**；依赖许可逐条交代（ezdxf MIT、pywin32 PSF、pypdf BSD-3、Pillow MIT-CMU、Poppler 独立可执行）。
- 发布流程：**Release 附 `SHA256SUMS.txt`** 供校验；「先保留旧 tag 或 tree 再改规则」；「单元检查规则只在复现失败或独立证明新不变量后才更新」。
- `records.trace()` 把 **需求账本**与图元、视觉证据、未决问题**分列**；教训写进代码：「一张图纸的未决项必须阻断发布」有单测守着。
- `supervisor.py` / `native_worker.py`：原生任务**超时 + 检查点 + 所有权安全锁**；**不发送通用命令文本**、**绝不关闭用户自己的图纸**；原生异常时**保留检查点、先查环境再重置保护**。
- 兼容表诚实：AutoCAD 2023 ✅ 实测；**2021 / 其他版本待验证**；**LT 为实验性**（LT 2027 实机验收待完成）；**macOS 不支持 COM 原生路径**。

---

## 6. 对德勤的落点

> 沿用既有笔记体例。编号 C-series（CAD/工程交付线）。

| # | 落点 | 依据 |
|---|---|---|
| **C1** | ⭐ **验收合同（role + field + tolerance）**：交付前把「已确认的工程要求」写成机器可判的合同（layer/type/count/field/values/tolerance），验收 = **实测 vs 合同**，不是「看起来对」→ 德勤 CAD/制图类交付物的**验收契约模板** | `acceptance-v12.md` + `oqa.py::_role_values` |
| **C2** | ⭐ **「工具成功 ≠ 任务成功」的第四例，且是最硬的一例**：尺寸**标注数字改成对的、几何是错的**必须被抓出（绑定坐标与实测，不绑标签文本） | `validation.md` |
| **C3** | ⭐ **证据三分类 + pending 态**：缺证据 = `unverified`（待验收）而不是 pass；证据级别 automated / native / manual 三档分开报 | `oqa.py` |
| **C4** | ⭐ **复核证据绑 SHA-256**：审查 JSON 只有哈希与成果一致才被采纳；**旧证据自动作废**；人工复核**只能解除 unverified 项，不能覆盖失败项** | `acceptance-v12.md` |
| **C5** | ⭐ **独立双次打印逐页对照**（重开同一 DWG → 第二次独立出图 → 像素级 diff）→ 「可重复性」作为交付证据，而非「一次跑通」 | `verify_print()` |
| **C6** | ⭐ **交付物卫生扫描器**：正式图纸里的「待确认 / AI 检查记录 / Codex / 本地 .py 路径 / DEBUG 图层」标记 → 升级为复核项（**只标记不自动删**） | `formal.py` |
| **C7** | ⭐ **硬错误不可被质量分抵消**：得分/可得分 + 未验证数并列；「没有用高分补偿关键失败的机制」 | `acceptance-v12.md` |
| **C8** | **验收引擎零模型调用**（`model_calls: 0`）→ 德勤执行器内核的**判定层必须确定性**（与 Forma/AGH 同族） | `oqa.py` 返回体 |
| **C9** | **复杂度分级 + 范围声明**：L1–L5 描述任务规模而非容量；每级写明「不承诺什么」；**L5 明令 out of scope**；「降低难度不构成绕过证据要求的许可」 | `SKILL.md` + README |
| **C10** | **原生软件证据的取证规程**：真实重开 + **实际编辑并还原**的样本 + 原生实体计数 + 独立二次出图；**纯交换包不得伪造原生实测记录** | `oqa.py` + `validation.md` |
| **C11** | **端点/角色匹配算法**：端点用二分图匹配（顺序无关但**反向不通过**）；角色字段限定 6 种 + 类型兼容矩阵 + 显式正容差；**容差≠施工公差**（必须显式声明） | `_role_values` |
| **C12** | **能力探测即注册表事实**：`capabilities --year` 读 HKCR 实际视图；多版本共存强制显式指定；**不可信就报 unverified**，不假装验证过 | `capabilities.py` |
| **C13** | **原生任务监督器**：超时 + 检查点 + 所有权安全锁；不发送通用命令文本；不关闭用户自有图纸；异常保留检查点再复位 | `supervisor.py` / `native_worker.py` |
| **C14** | **工程基线（非功能面）**：CI 矩阵（2 OS × 5 Python）+ wheel 源码校验 + `pip check` + 16 文件测试 + Release 附 `SHA256SUMS.txt` + 改规则前留旧 tag | `.github/workflows/ci.yml` / `references/provenance.md` |
| **C15** | **许可与来源干净**（MIT + 不 vendor 第三方代码 + 依赖许可逐条交代）→ 德勤客户交付物的**第三方来源声明模板** | `provenance.md` |
| **C16** | **职业边界写进产品**：施工/生产用图必须专业人员审核签章，AI 不替代签字 → 德勤对客户的**责任边界话术** | README 边界章节 |

---

## 7. ⚠️ 风险 / 不能照搬

- ✅ **MIT**，且第三方代码不 vendor → **方法与代码都可借鉴、可商用**（与 Sculta 的 GPL-3.0 红灯不同）。
- ⚠️ **原生路径强绑定 Windows + 完整版 AutoCAD + COM**；LT 仅实验性；macOS 不支持；其他版本未验证 → 德勤若做跨平台，只能抄**验收契约与证据模型**，不能抄实现。
- ⚠️ **无独立第三方复核**：全部证据为作者自测（但取证链完整、有 CI、有可复现样本、有 wheel 哈希）。
- ⚠️ **9 天未推送、7 个 issue 未收**（2026-12-07 至今）→ 项目处于**活跃早期**，接口可能变；引用要锁 commit/tag。
- ⚠️ **项目自陈的「专业正确性」缺口**：碰撞、卫生工艺合理性、标准件、公差语义、图签署名与施工安全**均须独立工程复核**；「程序能够验证被编码的输入，不能自动推定工程正确」。
- ⚠️ 食品工艺域自陈：「工序名称匹配**不是完整拓扑证明**」→ 官方主动标注自己证据类型的边界，非常难得。

---

## 8. 与既有研究的关系

- **solidworks-automation-skill（12-03）**：那篇的「交付新鲜度门禁 + 未确认清单 unconfirmed + 静默失败唯一判据」在本篇进化成**三档证据级别 + pending 态 + 合同化角色匹配**——本篇是它**更严格的实现**。
- **CadAgent / 10 个 CAD AI Skill（12-04）**、**Forma→Sculta（12-06/12-11）**：那几篇的共同结论是「CAD Agent 的瓶颈不在画，在**可证伪验收**」；本篇给出了**最完整的现成答案**，可直接作为德勤 CAD 交付线的参考实现（但**不是替代**，其能力边界 L5 明确 out of scope）。
- **Pascal Editor（12-06）**：「四段式架构不变量（决定·Why·Enforced·Revisit）」在本篇体现为 `accept --contract` 的**合同即 Enforced**——把「已确认的工程要求」变成机器强制的门槛，而非提示词里的「请仔细核对」。
- **Visualize（12-10）与 Unitree RobotSkills（12-16）**：三者的**哈希绑定证据**同族——OmniCAD 是「复核证据绑 SHA-256，旧的自动作废」，Unitree 是「经验绑四把 sha256 决定可复用性」，Visualize 是「被审对象绑三份哈希」→ **哈希锁范式第四次独立印证**（与 12-16 Unitree 笔记合计为第五、六例）。
- **Robot Harnesses 29 项（11-30）**：那篇的「文本拒绝率 73% → 动手 18–25%」说明**光靠提示词约束不住 Agent**；本篇把约束**编译成合同 + 代码门槛**，是同一条结论的工程解法。

---

## 9. 复现命令

```bash
curl -s https://api.github.com/repos/Haruhi764/OmniCAD-Skill \
 | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['stargazers_count'],d['forks_count'],d['open_issues_count'],(d.get('license') or {}).get('spdx_id'),d['created_at'],d['pushed_at'])"

# 关键文件（contents API）
#   SKILL.md · README.md
#   src/omnicad/{oqa,acceptance,formal,capabilities,supervisor}.py
#   references/{acceptance-v12,validation,provenance,evidence-index,drafting-v13}.md
#   .github/workflows/ci.yml · examples/{shaft-c,flange-b}.json
```

---

## 相关

- 公众号原文（已归档）：`1-Projects/德勤/物理AI实验室/公众号文章/2026-11-29 - AI 画的 CAD 图纸，终于能拿进 AutoCAD 改了.md`
- 姊妹篇：《2026-12-03 - solidworks-automation-skill》《2026-12-06 - Forma / Sculta》《2026-12-06 - Pascal Editor》《2026-12-10 - Visualize》《2026-12-16 - Unitree RobotSkills》
- 同作者姊妹项目：`Haruhi764/OmniSolidWorks-Skill`
