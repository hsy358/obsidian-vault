---
title: Visualize —— 把一句话变成「3D 剖切 / 2D 触觉 + 离线语音」的原理可视化课件，与德勤「双盲独立审查 + SHA-256 锁」验收范式
date: 2026-12-10
type: research-note
subject: github.com/Aaryan1524/Visualize（MIT / HTML / ⭐1,542 / 2026-11-11 建仓 / v3.2.0 / 2026-12-10 仍推送）+ 公众号《Codex + Visualize，画3D原理图真的猛》(开源日记·熊叔, 2026-12-10)
tags:
  - 德勤项目
  - AI-Agent
  - AgentSkill
  - 可视化
  - 独立验收
  - SHA-256取证
  - 事实grounding
  - 交付物形态
  - 开源许可
status: 已核验（GitHub API + SKILL.md v3.2 + references/studio-qa.md v3.1 + scripts/studio-voice.mjs + README + examples 目录树 + npm registry）
related_notes:
  - 2026-12-06 - Pascal Editor - AI 原生建筑设计软件与德勤执行器契约落点.md
  - 2026-12-06 - Forma - Rust 无头 3D 引擎（1.7MB）与德勤执行器契约 能力声明 产物 receipt 的落点.md
  - 2026-12-03 - solidworks-automation-skill - Agent 驱动桌面 CAD 自动化与「工具成功≠任务成功」验收范式.md
  - 2026-11-30 - Apple HALO - 感知式人形机器人全身动作（纯仿真数据 + 零样本 sim2real 91%）与德勤 Physical AI 借鉴点.md
source_article: /root/vault/1-Projects/德勤/物理AI实验室/公众号文章/2026-12-10 - Codex + Visualize，画3D原理图真的猛.md
---

# Visualize —— 一句话生成可交互、可离线播放的 3D/2D 原理课件

> ⚠️ **这不是 CAD 工具，也不是"AI 画图"。它的真正价值在流水线设计**：把「事实 grounding → 数学模型 → 无头浏览器门禁 → **两个互不串通的独立审查员** → 哈希锁封版 → 离线配音」做成了**代码强制**的固定流程。这是我们「验收范式」的**第五例**，且是第一次出现「**双盲 + 哈希绑定**」。

---

## 0. TL;DR

1. **它是什么**：一个**跨 harness 的 Agent Skill**（Claude Code / Codex / Antigravity 都吃），输入一句话 → 输出**一个单文件离线 HTML**：3D 物理剖切 或 2D 触觉面板 + **离线 TTS 语音** + 实时遥测 + What-If 变体 + Tune 滑块 + 互动测验。MIT / ⭐1,542 / 建仓 2026-11-11 / v3.2.0。
2. **⭐ 最值得抄的是第 4 步**：`NEVER Self-Review!` → **2 个并行、只读、fresh-context（零构建上下文）、优先跨模型家族**的对抗验证员；一个审「概念与物理 + 真实世界布局保真」，一个**只看 4 张截图**（零代码偏见）；结论用 **SHA-256（html / model / shots）绑定**到被审对象，防止"审的不是这一版"；`blockers[]` 与 `nits[]` 分级，最多 2 轮修复循环。
3. **⭐ 第二值得抄的是 Step 1.25**：写任何代码前**强制核实真实世界事实**（部件布局与不对称、真实流动/受力路径、**3–5 个关键运行参数**），并写进 `scene.mjs` 顶部的 `VERIFIED_ARCHITECTURE` 块——**事实是产物的一部分，可被后续验证员逐条证伪**，不是口头承诺。
4. **⭐ 第三是「单一真源」**：纯函数 `simModel(params, variant, t?)` 同时驱动动画、遥测数字、互动测验 → **零算术漂移**。这是一条我们能直接抄的「交付物数字一致性」不变式。
5. **产物形态对我们特别合**：**单文件离线 HTML + 离线语音** → 政务/金融内网「双击即用、断网可播」；可作为 **Physical AI 提案里的"可解释性层"**。
6. ⚠️ **本机当前跑不了**：它要求 **Node ≥ 24**（本机 v22.22.2）+ Chrome；首次配音还要下 **Kokoro-82M ONNX**（文章说约 90MB）。**慢、贵、token 消耗大**（作者实测口径）→ 只适合重要交付物，不适合高频小任务。

---

## 1. 事实卡（2026-12-10 实测）

| 项 | 值 |
|---|---|
| 仓库 | `github.com/Aaryan1524/Visualize` |
| 定位 | **Agent Skill**（Claude Code / Codex / Antigravity）· 自述 "Turn a one-line prompt into an interactive, voice-guided 3D cutaway or tactile explainer you can actually trust" |
| 许可 | **MIT** ✅ 绿灯 |
| 语言 / Star / Fork | HTML / **1,542** / 169（open issues 20） |
| 建仓 / 推送 | **2026-11-11** / 2026-12-10 |
| 版本 | **v3.2.0**（SKILL.md metadata） |
| 硬依赖 | **Node ≥ 24**（直接跑 TypeScript）+ Google Chrome / Chromium；TTS 用 `kokoro-js` |
| 公共课件库 | https://aaryan1524.github.io/Visualize/（"Commons"，通过 `/visualize publish` 提 PR 入库） |
| 样例 | turbofan、venturi-atomizer、lru / lru-3d / lru-studio、attention、retries、multi-agent、differential、raptor-engine、helion-polaris、perfume-atomizer、escalator、lock、bloom、automatic-watch、watch-everyday、mechazilla-catch… **每个目录带 `review.json` + `voice.json`（验收记录与产物同库存档）** |

---

## 2. ⭐ 6 步流水线（附我们能抄的东西）

```
① Route & Scaffold ── ② 真实世界 Grounding(1.25) + 黄金参考(1.5) ── ③ 数学模型 + 场景 + 构建
   ── ④ 无头 Chrome 门禁 ── ⑤ 两个 fresh-context 对抗审查员 ── ⑥ 哈希封版 + 离线配音 + 快检
```

### Step 1 — 路由与脚手架
`node scripts/new-studio.mjs <slug> --topic "<用户原话>" --dir <folder> [--engine A|C]`
自动分流：**Engine A（3D 物理 CAD）** vs **Engine C（2D 触觉概念）**；歧义时显式 `--engine`。

### ⭐ Step 1.25（强制，真实世界 grounding）
> **写第一行 `model.mjs` / `scene.mjs` 之前**，必须先核实真实部件布局与不对称、真实流动 / 受力 / 控制路径（含交叉泄漏、减震、回流、间隙）、以及 **3–5 个关键运行参数**（压力、质量、推力、速度、尺寸），并把结论写进 `scene.mjs` 顶部的 **`VERIFIED_ARCHITECTURE`** 头注释。
> 原文禁令：**"never invent a symmetric textbook diagram from memory!"**

**→ 德勤落点**：这就是我们「**模型自述不算证据**」在**生成侧**的落地形态——事实必须先查证、且**落到产物里**，才能被第 4 步逐条证伪。**我们执行器的产物协议应加一条 `VERIFIED_FACTS` 块**（事实 + 来源 + 数值）。

### Step 1.5 — 先读黄金参考再写场景
写 `scene.mjs` 前必须打开最接近的范例（`examples/turbofan-studio/`、`examples/venturi-atomizer/`、`examples/lru-studio/`），保证几何、相机取景、部件注册、`removeMissing` 用法与已验证基线一致 → **避免每个新任务从零发明表达方式**。

### Step 2 — 单焦点 Builder（不许拆）
一个 Builder 写四个文件：`model.mjs`（**纯函数** `simModel(params, variant, t = 0)`）+ `model.test.mjs`（`node --test` 单测）+ `scene.mjs`（**60–140 行**，只用锁定过的原语）+ `build.mjs`（**5–7 步**分镜）。
⚠️ 官方 QA 文档明写：**不要把一个 ~250 行的场景拆给多个 Builder**（会导致 part-ID 错位、锚点漂移、`simModel` 与分镜不一致）。
⚠️ 禁止在 `step.sim` 里覆盖变体控制的键——**变体自己拥有区分参数**。

### ⭐ Step 3 — 无头 Chrome 门禁
`node scripts/check-studio.mjs dist/<slug>.html --shots <folder>/shots`
检查：离线加载、**零运行时 / WebGL 错误**、telemetry 有效、**标注预算与越界**、变体、Light/Dark 主题，并截 **4 张新图**（`step0-light` / `step0-dark` / `mid-focus` / `final-step`）。

### ⭐⭐ Step 4 — 两个并行只读 fresh-context 对抗验证员（**NEVER Self-Review!**）
`node scripts/studio-review.mjs brief dist/<slug>.html --shots ... --model ... --out review.json` → 产出两份**可整段发送**的验证 prompt + `htmlSha256` / `modelSha256` / `shotSha256s`。

| 验证员 | 看什么 | 判定方式 |
|---|---|---|
| **V1 · 概念与物理审计** | `model.mjs` + `STUDIO_CONFIG` + `step0-light.png` + `mid-focus.png` | **Facts-First 协议**：先列 **3–5 条不可辩驳的真实世界事实**（`verifiedFacts[]`），**再主动证伪**数学、旁白、`tryOut`、**真实 3D 部件布局**（把"风格化/编造几何"直接标 `blocker`） |
| **V2 · 视觉设计总监** | **只看 4 张 PNG**，零代码偏见 | 轮廓、接地连接、比例、标注避让、明暗对比 |

- 上下文隔离：Codex 用 `spawn_agent` + **`fork_turns="none"`**；Claude Code 用两次并行只读 `Agent` 调用；Antigravity 用 `invoke_subagent`（`research` + `Model: "pro"`）。
- **优先跨模型家族或更强推理档**，避免"同模型盲区"。
- **Fix Loop**：`blockers[]` 任一存在 → 修 → 重建 → 重截图 → **重算哈希并重新派发**（`round` 上限 `max_rounds = 2`）；`nits[]` 记录但不阻塞。

### Step 5 — 封版与门禁
合并两份 verdict → `review.json`（标记 `"reviewer": "independent"`）→ `studio-review.mjs verify` 强制校验 **SHA-256 锁 + Chrome 检查戳**。

### Step 6 — 离线配音与终检
`studio-voice.mjs` 用 `kokoro-js` + **`onnx-community/Kokoro-82M-v1.0-ONNX`** 合成，并**归一化技术符号**（`O(1)`、`8:1`、`µm`、`kPa`、`×`）→ 断网也能播。

---

## 3. ⭐ 七条「Anti-Slop」硬护栏（**代码强制**，不是文档建议）

1. **Color Lock**：结构几何只用 **4 个单色 token**（clayLight/clayMid/clayDark/graphite）；饱和色（orange/cobalt/ember/teal/gold）**只**给 `focus[]` 高亮与**不可见力场**（气流、火焰、压力、电流、活跃数据包）。
2. **体积 WebGL 优先于硬管**（Engine A）：气流/尾焰/喷雾一律走**程序化 GLSL 着色器**（`airVolume` / `jetPlume` / `combustorRing` / `mistCone` / `flowRibbon`），**不许用不透明硬杆画空气或火**；明暗主题都要自适应。
3. **触觉仪器优于裸流程图**（Engine C）：有队列/流水/令牌/池的题目不许退化成方框箭头树——映射为 `strip` / `track` / `flowPipe` / `arcLink`。
4. **忠实的暗色模式**：暖画廊纸 `#f6f5f0` ↔ 黑曜石 `#111317`。
5. ⭐ **单一真源 `simModel`**：动画、遥测、测验三者共用一个纯函数 → **零算术漂移、零占位符**。
6. **硬标注预算**：每步 ≤ 2 个标注（Engine C 外边距 ≤ 1），带 2D AABB 排斥与视口钳制。
7. **影院极简外壳**：≥85% 无遮挡无边框画布 + Dim & Illuminate + Progressive Reveal + 字幕条 + 底部胶囊坞。

---

## 4. 公众号文章逐条核对

| 文章说法 | 核对结论 |
|---|---|
| 「一句话 → 3D 物理模型 或 2D 算法图，还带离线语音交互课件」 | ✅ 准确，且引擎分流是**硬规则**（物理对象**不许**用扁平 2D） |
| 「内置两套渲染引擎，自动分流」 | ✅ = Engine A / Engine C，`router.mjs` 严格分流；歧义需 `--engine` 显式指定 |
| 「3D 底层是 3D CAD 引擎 + Three.js + GLSL，气流火焰实时算」 | ✅ 准确（正交黏土风 + EdgesGeometry + RoomEnvironment + 体积 GLSL） |
| 「2D 是博朗式简洁工业风」 | ✅ 准确（Braun/Rams 触觉仪器） |
| 「后台强制跑 6 步流水线」 | ✅ 准确（6 个主步骤，另有 1.25 / 1.5 两个强制子步骤） |
| 「先建数学模型并验证，再用模型生成画面、计算数据、设计互动题」 | ✅ = 单一真源 `simModel` |
| 「无头 Chrome 验收，出错 / NaN / 文字重叠就打回」 | ✅ 准确（截图门禁 + 标注越界检查） |
| 「另开两个互不串通的独立审查员，一个审代码逻辑，一个看截图，两边点头才配音」 | ✅ 准确，且**比文章说得更强**：fresh-context 零上下文、优先跨模型家族、哈希绑定、最多 2 轮返工、blockers/nits 分级 |
| 「TCP 案例：纯握手 ACK 错扣序列号、卡片切边、标注压标题 → 第二轮才过」 | ⚠️ 属作者本机实例，无法从仓库复核，但**与仓库 `examples/` 目录里带 `review.json` 的留痕机制一致** |
| 「首次配音下载 90MB Kokoro 离线语音模型」 | ⚠️ 仓库侧可核：模型为 **`onnx-community/Kokoro-82M-v1.0-ONNX`**（82M 参数 ONNX），量级与 90MB 相符；**权重许可待单独核**（本机连不上 HF） |
| 「最终 177KB 离线 HTML」 | ⚠️ 作者实测口径 |
| 「推荐 1280×800 以上，手机上看要另想办法」 | ⚠️ 作者实测口径 |
| 「安装 https://github.com/Aaryan1524/Visualize.git 后用 /visualize explain ...」 | ✅ 与 SKILL.md 用法一致（仓库即 skill 目录，`npm install` 一次即可） |
| 「慢、Token 消耗大」 | ⚠️ 作者实测口径，但与仓库自述的 Step 1.25 + 两轮对抗审查流程**结构上吻合** |

---

## 5. ⭐ 对德勤的落点（4 条）

1. **验收范式第五例：双盲独立审查 + 哈希绑定。**
   前四例：solidworks-automation-skill 五件套（能力分级 / 新鲜度门禁 / 数值容差 / 静默失败 / 工具成本）· CadAgent 快照回滚 · Forma 三件套（revision / 原子丢弃 / receipt）· Pascal 独立校验器 + `VALIDATION.md`。
   **本例新增两点**：
   - **被审对象用 SHA-256 绑定**（html / model / shots 三份哈希一起封）→ **杜绝"审的不是这一版"**；
   - **两个审查员 fresh-context 且零代码偏见分工**（一个查事实与数学、一个只查截图）→ 打破"自审自过"，并**主动跨模型家族**避免同模型盲区。
   → **抄进我们的交付物验收链**：产物交付时附 `review.json`（含哈希与两方 verdict），客户可自行复算。
2. **Step 1.25 事实 grounding 块进执行器产物协议。**
   我们已有一堆"诚实报数"文档，但**事实层**一直靠模型自觉 → 借鉴 `VERIFIED_ARCHITECTURE`：**事实 + 来源 + 3–5 个关键数值**写进产物头部，由独立审查员逐条证伪。
3. **「单一真源」不变式。**
   我们的交付物里 KPI / 图表 / 结论文字**必须来自同一计算函数** → 杜绝"图是一回事、数据又是另一回事"（原文原话）。这条**极便宜、极通用**。
4. **产物形态：单文件离线 HTML + 离线语音 → 物理智能的"可解释性层"。**
   政务/金融客户看不动 ROS 话题、仿真数据、训练日志时，一个**能双击打开、断网可播、带交互测验**的讲解件，是"讲清楚我们交付了什么"的最短路径 → 可直接进 **NemoClaw Physical AI 提案的可解释性章节**；公共库 + PR 机制可作内部**解释件资产库**雏形。

---

## 6. ⚠️ 边界、风险与红线

- **本机当前跑不了**：要求 **Node ≥ 24**（本机 `v22.22.2`）+ Chrome/Chromium；需升级 Node 才能实测（**待何大人拍板**，升级有风险，不擅自升）。
- **成本高、偏慢**：Step 1.25 强制查证 + 最多两轮对抗返工 + 无头浏览器多轮截图 → **不适合高频小任务**，只用于重要交付物/提案级材料。
- **v2 → v3 有断裂**：`references/legacy-v2-drawing.md` 明确老页面是 legacy 2.5D SVG，**新项目必须用 v3 目录结构**，照抄旧范例会走偏。
- ⚠️ **文档小不一致（已核）**：README 第 166 行仍写"一个审查员**不看截图**、只看代码"，而 SKILL.md v3.2 与 `references/studio-qa.md` v3.1+ 写的是 **V1 同时看 `model.mjs` + `step0-light.png` + `mid-focus.png`** → **以 SKILL.md / studio-qa.md 为准**。
- **许可分层**：仓库本体 **MIT ✅**；依赖 `kokoro-js` = **Apache-2.0 ✅**（npm registry 实测）；但 **Kokoro-82M ONNX 模型权重许可本机未能核实（HF 不可达）**，且 **Three.js / 其他依赖需逐一确认** → 按我们的规矩「**模型权重单独确认**」，**未核前不得内嵌进客户交付物**。
- **供应链**：`npm install` / `pnpm install` 会拉模型与依赖 → **进客户环境前必须过供应链评审**（同 JevAgentHarness「代码 MIT 但权重非商用」的教训）。
- **它不是 CAD 工具**：不能替代 solidcore / Forma / Pascal 的几何内核路线；它的定位是**解释层**。

---

## 7. 待办（3 条，等何大人拍板）

1. **是否升级本机 Node 到 24 以实测 Visualize**？（当前 v22.22.2；升级会影响现有 OpenClaw/工具链，先问再动）
2. **核 `onnx-community/Kokoro-82M-v1.0-ONNX` 权重许可**（HF 当前不可达，可换镜像/代理再核）→ 结论追加进 `6-System/standards/2026-12-04 - 开源许可红线查表`。
3. **把「双盲独立审查 + SHA-256 绑定 + blockers/nits 分级」写成我们交付物验收链的第 N 条**，并同步进 `1-Projects/德勤/` 的交付模板。

---

## 附：一手链接

- 仓库：https://github.com/Aaryan1524/Visualize
- 公共课件库：https://aaryan1524.github.io/Visualize/
- SKILL.md（v3.2 全流程）：https://github.com/Aaryan1524/Visualize/blob/main/SKILL.md
- QA 手册（验证员协议 / 修复循环 / 哈希锁）：https://github.com/Aaryan1524/Visualize/blob/main/references/studio-qa.md
- 引擎与导演契约：https://github.com/Aaryan1524/Visualize/blob/main/references/studio-engines.md 、 `studio-director.md`
- 公众号存档（本地）：`/root/vault/1-Projects/德勤/物理AI实验室/公众号文章/2026-12-10 - Codex + Visualize，画3D原理图真的猛.md`
