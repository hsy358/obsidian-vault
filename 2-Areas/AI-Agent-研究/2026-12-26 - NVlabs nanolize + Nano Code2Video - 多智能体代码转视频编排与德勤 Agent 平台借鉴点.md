---
title: NVlabs nanolize + Nano Code2Video —— 多智能体「代码转视频」编排框架与德勤 Agent 平台借鉴点
date: 2026-12-26
type: research-note
subject: github.com/NVlabs/nanolize（Apache-2.0 / Python / NVIDIA NVlabs / 2026-12-04 建仓）· 含 nano-code2video skill 与 harness
tags: [多智能体, 编排, 调度器, 盲评, 评测方法论, 对照组, code2video, Blender, Cycles, Agent平台, 德勤项目, Hermes, 证据链, 沙箱, 成本治理]
related_notes:
  - 2026-10-28 - DeepSeek Harness + DS Bot - 架构分析与德勤项目借鉴点.md
  - 2026-11-30 - Datawhale Dive into Embodied AI 开源教程 - 具身智能中文工程教程体系与德勤 Physical AI 借鉴点.md
  - 2026-11-17 - Apple HALO - 感知式人形机器人全身动作（纯仿真数据 + 零样本 sim2real 91%）与德勤 Physical AI 借鉴点.md
---

# NVlabs nanolize / Nano Code2Video 分析（2026-12-26）

> **一句话**：NVIDIA 开源了一个**「让 agent 写极简代码」的三层工具栈**（skill / CLI+MCP / 多智能体编排），
> 其中的 **Nano Code2Video harness** 是目前公开可见的、把「一句话 brief → 3D 动画成片」做成**多智能体分布式流水线**的最完整实现。
> 它真正稀缺的价值不在画面，而在 **`docs/RESULTS.md` 那一整套「诚实评测方法论」** ——
> **它自己证明「单次 A/B 对比什么都不证明」**，这条结论可以直接改写德勤选型报告的证据规范。
>
> ⚠️ **口径纪律**：本文所有性能/成本数字均为 **NVIDIA 自报值**（README 表格 + `docs/RESULTS.md`），
> **无第三方复测**；引用时必须标注「自报值 + 口径条件」。画面质量官方自述**未达照片级**（详见 §5.3）。
> **本篇属执行器/编排线，不参与 Agent 框架选型** —— Hermes Agent v0.14 仍是德勤项目唯一框架（2026-06-29 决策不变）。

---

## 0. 事实核实（2026-12-26 抓取）

| 项 | 核实结果 |
|---|---|
| 仓库 | `github.com/NVlabs/nanolize` ✅ 真实存在（owner = NVlabs，org id 2695301） |
| 许可 | **Apache-2.0**（标准 LICENSE 文件，11.4 KB）→ ✅ **可商用、可进客户交付物** |
| 版权 | Copyright (c) 2026 **NVIDIA CORPORATION & AFFILIATES** |
| 热度 | ⭐ **3,032 stars** / 221 forks / 14 open issues（建仓仅 3 周） |
| 建仓 / 最后推送 | `created_at` = 2026-12-04 / `pushed_at` = 2026-12-25（**到昨天还在更新**） |
| 语言 / 体积 | Python 主；API 报 `size` = 132,487 KB（约 129 MB，**含 assets 与测试夹具**） |
| topics | `ai-agents` `claude-code` `codex` `coding-agents` `llm` `mcp` `token-efficiency` |
| 官网 / 论文 | https://nvlabs.github.io/nanolize/ · 技术报告 **arXiv:2612.10354** · 教程视频 YouTube |
| 仓库结构 | `nano-code2video/`(1159 文件) `nanolize/`(342) `docs/`(163) `tests/`(561) `nano-skill/`(3) `scripts/`(20) |
| 发行版 | PyPI/uv/pipx：`uv tool install git+https://github.com/NVlabs/nanolize.git` → CLI 版本 **1.2** |
| 运行时依赖 | 仅 **`mcp>=2.3,<3` + `tiktoken==0.12.0`**（Python ≥3.11）—— **极轻** |

> ⚠️ **网络环境提示**：本机 `github.com:443` **直接超时**（`api.github.com` 与 `codeload.github.com` 正常）。
> → 拉代码走 `https://codeload.github.com/NVlabs/nanolize/tar.gz/refs/heads/main`，**不要用 `git clone`**（会卡死）。

---

## 1. 三层产品结构（先分清，避免混谈）

| 层 | 位置 | 作用 | 本机可跑？ |
|---|---|---|---|
| ① **nano-skill** | `nano-skill/SKILL.md` | 通用「极简代码」写作规范（约束 agent 从第一遍就写小） | ✅ 纯文本，秒装 |
| ② **nanolize** | `nanolize/` + `cli.py` + `mcp_server.py` | **把已有仓库改写成 nano 版**，并用**冻结行为检查**证明行为未变 | ✅ 已装已跑（见 §6） |
| ③ **nano-code2video** | `nano-code2video/skill/` + `nano-code2video/harness/` | **代码 → 视频** | ⚠️ skill 模式 ✅；harness 模式需 Slurm+GPU ❌ |

② 的价值主张（README 自报）：23 个仓库重写，覆盖 Python/C++/C/Rust/Go/JS/TS，
Python 9 个全仓基准平均 **token −45.3%**，14 个多语言仓 **源码 token −58.8%**，
**1,318 / 1,318** 冻结行为检查全部通过。

③ 的 A/B（README 自报，23 组 side-by-side）：**代码 −51.4% / session token −68.7% / 成本 −53.2%**。

---

## 2. Nano Code2Video skill（单智能体模式）—— 本机已跑通

`nano-code2video/skill/SKILL.md` 的目标很极端：**用最少 `cl100k_base` token 写出「渲染结果与声明规格完全一致」的视频代码**，
且**不得以降低画质/砍规格/行数高尔夫为代价**。

**6 个技术栈**，每次只读对应那一份 reference（明确禁止加载无关栈）：

| 栈 | reference | 最小交付物 |
|---|---|---|
| Python 2D（numpy/PIL/cairo）、Matplotlib/Manim | `references/python2d.md` | 单脚本 + `render.sh` |
| moderngl / OpenGL + GLSL | `references/moderngl.md` | 同上 |
| **Blender（bpy）** | `references/blender.md` | `scene.py` + `render.sh` (+ `audio.py`) |
| Browser/JS（Three.js / Canvas） | `references/threejs.md` | 同上 |
| C++17 + ffmpeg | `references/cpp.md` | 同上 |
| 程序化音频（numpy/scipy） | `references/audio.md` | `audio.py` → `build/audio.wav` |

**它的「工程约束」才是真干货**（可直接抄成我们的代码规范）：

1. **规格硬编码**：`W,H,FPS,DUR` 字面量 → `N_FRAMES = round(DUR*FPS)`、`N_SAMPLES = round(DUR*SR)`，**禁止** `-shortest` 之类的裁流参数去掩盖 A/V 长度漂移。
2. **默认禁用外层臃肿**：不要 `argparse` / `sys.argv` / `${W:-960}` / `FULL|DRAFT|--preview` 开关 / JSON 配置合并 / checkpoint 日志；
   不要 `README` / `.gitignore` / `requirements.txt` / `package-lock.json` / `docs/` / 联系表脚本 / 预览 UI；
   **环境装什么就直接 import 什么，零 vendoring**（不提交 `node_modules/`、`vendor/`、锁文件）。
3. **零临时残留**：预览帧、调试脚本只准留在 `/tmp`；删掉所有未用 import、死函数、未引用常量。
4. **密集但安全的代码风格**：模块级执行 + 扁平函数（不要单调用者的 `main()`/`Renderer`/`Scene` 类）；省略 docstring、分节横幅、注释掉的代码；
   破坏式导入别名；结构化数组字段循环（`L('x y vx vy')`）；GLSL 用 `#define SCENE` 变体共享 header。
5. **混合防御底线（只保留两类）**：
   - **音频边界 + A/V 精确对齐**：`put()` 写入必须落在 `[0, N_SAMPLES)`；`N_FRAMES`/`N_SAMPLES` 与 `DUR` 严格一致；送 mux 前必须 finite / 不削顶 / 不静音。
   - **响亮的编译与工具错误**：`render.sh` 里保留 `set -euo pipefail`；shader 编译、子进程、渲染失败必须立刻抛出，**不许静默吞异常**。
6. **视觉打磨底线（不许因为省 token 而变平）**：720p 下标题/字幕 ≥ 40px 且高对比；有标题卡与尾卡；持续的节拍/段落提示；平滑运镜、调色、AA、辉光。
7. **软尺寸校准**：典型 24–60 秒单栈作品（含音频）落在 **150–600 行**，第 2 次重复出现才抽 helper。

> 💡 **对我们最有用的一条**：这套规范本质是「**让 agent 在第一遍就写对，而不是写完再让另一个 agent 改小**」。
> 与我们已有的「录制-对拍-闸门」思路互补：那是**事后**收敛，这是**事前**约束。

---

## 3. harness 架构（多智能体分布式编排）—— 本项目的真正价值

> `nano-code2video/harness/` 是 **v0.1.0 research preview**，**独立可拆出**（`git subtree split`），Apache-2.0 + 自带 NOTICE。

### 3.1 三条设计原则（`docs/ARCHITECTURE.md` 原文口径）

1. **调度器是程序，不是 agent。** 它拥有一次运行的任务图、传递阶段间的文件、掌管时钟、数票；
   **它对画面内容不做任何判断**。
2. **run 文件夹就是全部状态。** 运行期间知道的一切，都是共享文件系统上一个文件夹里的文件：
   任务日志、队列、交接、投票、帧。**任何进程都可以死掉并在任何节点上被重新拉起。**
3. **会话隔离且短命。** 一个模型会话只看到沙箱里的一个工作目录，对着时钟做一个任务，交文件。
   **会话之间从不互相通信**；多版本竞争时，由**新开的、只看得见图片**的会话盲选。

### 3.2 阶段 DAG（一次场景）

```
0-ref ──► 1-lead ──► 2-build ──► 3-look ──► 4-shots ──► 4-owner ──► 5-fix ──► 6-farm ──► 6b-qc ──► 7-film
(可选)   故事/分镜   每工作包1人   整合+     每包第二轮   发现回流   每镜头1人   每帧渲染   读帧质检  混音+双母版
         契约/布局     +灯光/相机  盲投灯光   多候选+盲投   到作者     修评审问题
```

多场景电影再包四层：`0-ref(全片)` → `1-show(showrunner)` → `2-scenes(每场景独立 sched)` → `3-edit` → `3-cut(接缝 judges)`。

**每个阶段的耗时（自报，clock `c` 场景，10 秒单镜头 960×540）**：
lead 11.7′ → build 22.9′ → look 0.7′ → shots 27.4′ → fix 18.5′ → farm 7.5′ → qc 0.7′ → film 5.8′ = **95.8′**。

### 3.3 值得抄的 10 个机制

| # | 机制 | 做法 | 德勤价值 |
|---|---|---|---|
| 1 | **盲投（blind vote）** | 版本竞争处，渲染**同一视角**让新会话选；judge **只看图 + 固定答案 schema**，**看不到代码、也不知道哪边是谁做的** | ⭐⭐⭐ |
| 2 | **收据（receipt）** | Claude judge 的图内嵌在唯一一条消息里、无工具；节点存**收据**，票只有在收据恰好点名本问题的图时才计数 | ⭐⭐ 防串票 |
| 3 | **对照组量化评审偏置** | 一部分席位拿到**孪生对（两边是同一张图）**，答案只进 `controls.jsonl`、**不参与任何决策** —— 用来量「明眼无差别时评审会不会瞎选一边」 | ⭐⭐⭐ |
| 4 | **identical 记平票** | 两边图片无差别的对**不发给任何人**，该席位记为平票并标 `identical` | ⭐⭐ |
| 5 | **gate ≠ fail** | 检查不过 → 写 `blocked.json`（含原因与继续方式）+ `alarm.log` 一行 → **等人 `resume`**，**不是崩掉** | ⭐⭐⭐ |
| 6 | **hold（账户级熔断）** | 模型账户拒付/登录失效/会话空转 → 对**该类会话开全池 hold**：不启动、不作废、等待中的任务**时钟停摆**、supply 不下单；探针复问，账户恢复才解除。**绝不绕过（不换账号、不换 key）** | ⭐⭐⭐ |
| 7 | **lock（渲染前锁定）** | 独占一张 GPU 的代码任务：强制契约值（帧范围/帧率/分辨率）、定运动模糊、计时一帧、设采样与时限、**渲出评审与 judge 看的 proof 图**、跑契约检查（`not_black` / `resolution_ok` / `time_ok` / `must_see_ok`） | ⭐⭐ |
| 8 | **证据绑版本** | 每次 lock 产出报告 + 散列；**证据丢失或与收据对不上 = gate，不是猜** | ⭐⭐⭐ |
| 9 | **farm 帧队列** | 帧切成 chunk，worker 用**原子 rename** 领取，**逐帧发布、记录最后写**；**没有记录的帧不算完成**；失败 chunk 只赔未完成部分；帧价按已回帧重估 | ⭐⭐ |
| 10 | **install 冻结 + 摘要 pin** | `git archive HEAD` 冻结一份安装并记每个程序摘要；run pin 到这些摘要；**代码不一致的节点拒绝运行并 exit 78** | ⭐⭐ |

### 3.4 沙箱与凭据（`node/box.sh`）

- 每个会话与每个 Blender 任务都在 **bubblewrap** 沙箱里；
- 真实 home 被隐藏（`/home` 全隐 + 别处 home 替换为空目录）；`box.hide` 列出的共享路径额外隐藏；
- 可见的只有：任务工作目录（读写）、**本次会话专属 home**、Blender、两个模型 CLI、ffmpeg、只读 `kit/`、可选只读素材库；
- **沙箱内 home 永远是 `/home/c2v`**；会话 home 里放的登录副本 **refresh token 被抹空** → **会话绝不可能轮换真实登录**；
- **只有标记为 `web` 的任务（研究会话）能上网**。

> ⭐⭐⭐ **德勤金融/政务场景直接可抄的一条**：「**凭据副本抹掉 refresh token**」比任何提示词约束都硬。

### 3.5 记录体系（可审计）

任务 journal（`RUN/tasks/`）· 事件流（`events.jsonl`，每次事件追加一行）· 调度日志（`sched.log`）·
阶段记录（`RUN/stage/*.json`，**每个阶段决定了什么、为什么**）· 投票（`RUN/reports/`，含席位、identical 对、controls）·
交付说明（`RUN/film/delivery.json`，**写了交付了什么、还缺什么**）· 池报告（节点/GPU 小时/模型用量）·
`usage.py`（**保留的工作与作废的工作分开算**）· `alarm.log` / `supply.out`（**什么需要人**）。

> 💡 人工介入必须留痕：`records.py RUN note "做了什么、为什么"` —— **手工做的事也要留在记录里**。

---

## 4. 成本与规模（README 自报）

| 片子 | 时长 | Agents | Tokens (M) | 模型成本 | GPU 小时 |
|---|---|---:|---:|---:|---:|
| Apollo 11 | 232 s | **14,271** | **23,381** | **$14,660.39** | 500.43 |
| Rally in the Rain | 40 s | 515 | 6,281 | $4,518.60 | 731.30 |
| Space Elevator | 28 s | 1,103 | 1,833 | $1,211.43 | 39.44 |
| Nano Interstellar | 30 s | 761 | 1,039 | $703.72 | 25.40 |
| The Last Bowl | 30 s | 364 | 1,088 | $691.30 | 41.18 |
| Relay Station | 15 s | 172 | 598 | $376.60 | 22.81 |
| The Watchmaker | 15 s | 181 | 548 | $358.44 | 25.08 |

> 「Agents」= 该次制作中**有记录用量**的会话数；成本按历史费率、**不含 GPU 费用**；GPU 小时含渲染间隙。
> ⚠️ **一张 15 秒片子的量级 = $358–376 + 22–25 GPU 小时** → 这不是「随手玩一下」的量级，
> **但 skill 单智能体模式可以把单镜头成本压到近乎为零**（本机实测已跑通，见 §6）。

---

## 5. `docs/RESULTS.md` —— 本项目最值钱的部分（17 次实测运行）

### 5.1 实验条件（自报）

单镜头、240 帧、10 秒、960×540、带声音、`mode: team`；配方 75 个配置键固定；
作者 = Codex CLI `gpt-6.3-astra`（effort `ultra`）；judge = Codex 席位 + Claude 席位（`claude-fable-5-2`）混合；
渲染 = Blender 4.5 LTS / Cycles / H100 / 单个 Slurm 集群。
17 次运行共约 **2.9 B Codex input tokens（其中约 98% 是缓存命中）+ $134.3 Claude 席位成本**。

### 5.2 ⭐⭐⭐ 方法论结论（**直接改写我们的证据规范**）

> **结论 1：两次相同配置的运行，差异比不同配置之间的差异还大。**
> 字节级相同的配置，两次互相盲投结果是 **85:15 / 5:95 / 78:22**。
> → **「单次开/关 A/B 对比，既不能证明画质有提升，也不能证明有害」。**

> **结论 2：差异在上游。**
> 两个 arm 对照组有同样的工作包、同样的镜头类型，却来自**两份不同的 lead 计划**（相机差 26cm、机械臂位置不同、
> 计划事件数 11 vs 19）；**之后每一步都把这个差异放大**。
> **lead 是「只做一次、不被拿来比较」的那一步。**

> **结论 3：时间稳定，画质不稳定。**
> 同配置重复运行总时长只差 1–8 分钟，每个阶段差 <3 分钟。
> → **关于「多快」的结论可信，关于「好不好」的结论不可信。**

> **结论 4：只有「run 内可对比」的机制才能证明自己有效。**
> 因为候选方案**共享全部上游**，盲投才选得出差别。
> （`hard_versions` 是唯一在单次运行内部显示效果的机制。）

### 5.3 诚实到近乎自虐的「逐机制结账」

| 机制 | 结论 | 证据 |
|---|---|---|
| `hard_versions`（难件多版本 + 盲选） | ✅ **有效** | 6 个包里 **4 个当选版本不是默认可用的那个**；12 张 identical 控制票全判平；成本 +10~20% Codex 输入 |
| `lock_queue`（lock 的图借给空闲 farm GPU） | ✅ **有效** | lock 从 3.9–4.0′ → **1.4–2.9′**（clock）、8–11′ → 4.8–5.7′（arm）；`6-farm` 降到 0.1′（在修复还在跑时就把 240 帧渲完） |
| `medium_repairs` | ✅ **救活了一个失败运行** | 原本 32.1′ 失败的 run，用它后交付；代价：11 分钟的一次作者会话 + 33 秒重烘焙 |
| `owner_rounds`（发现回流到作者） | ⚠️ **做了但被丢弃** | 收 14 条发现、重开 2 个包、治好 3 条、2 条没好、**3 条无法确认** → 「有一条无法确认」导致**整轮作废**，白花 15.9′ |
| `compose` | ✅ 无可见副作用 | 声明 10 种关系、5 次测量零失败；但 `2-build` 45.0′ vs 25.8′ —— 是它的分片跑在了小 CPU 节点上 |
| `outcome_notes` | ❌ **反而有害** | 用 7 问清单替换了原本能提 **9 条 / 8 条**发现的 14 问清单 → **两次都一条都没提** |
| `asset_scout` | ❌ 无效 | 提出 51 个素材候选，**最终只用了 1 个** |
| `texture_check` / `texel_check` | ⚌ 无效 | 960×540 分辨率下要么无发现、要么把所有表面一视同仁地标出来 |
| `figure_kit` | ❌ **反效果** | 两组对照里**没加它的片子都被偏好**；加了它的作者**反而把人物建得更少**（没耳朵、没头发、没第二层表演）—— 原因未查明 |
| `medium`（蒸汽/烟的烘焙介质） | ❌ 盲投输掉 | 19:81；评审形容烘焙蒸汽是「一个实心锥体、一根白管子」；lead 阶段从 12′ 涨到 55′ |
| `sim_cands` 2 + `motion_review` | ⚠️ 无效果 | 两次都选了「本来就会用的那个」模拟；多花的 13–14 分钟 + $5–6 是净损 |

### 5.4 盲投实验设计（可直接搬走）

- **图片取样**：每片按固定比例取 4 张整帧静帧、同样帧的 2×2 平铺、3 张连续帧横排（strip）、8 帧拼一张 contact sheet；
  **全部中性命名、无元数据**。
- **配对**：每片与同 brief 的其他每片互比，每种图片各一轮，**外加 1 个 identical 对照**。
- **席位**：每对读 **3 个 Codex 席位 + 2 个 Claude 席位，每席左右顺序都读一遍 = 10 张票**；
  一席 = 一个全新会话，只看到两张图 + 该镜头的原始文字 + 固定 schema，**别的都没有**。
- **问题**：哪个更像真实镜头画面 / 形体与建造 / 材质与表面 / 光影 / 镜头与焦点 / 运动（仅 strip）/ 哪个有更明显的破绽；**允许平票**。
- **计分**：平票各得一半。
- **总票数**：clock 880、arm 3,680、operator 880、steam 200，**无一票无回答**。
- **对照结果**：identical 对上，**Claude 席位 288 票里 0 次选边**；**Codex 席位 432 票里 28 次选边**（clock 那组占 19 次）。
  → **Codex 席位存在可测量的位置偏置，Claude 席位几乎没有。**

---

## 6. 本机实测（2026-12-26，我实际跑过的）

### 6.1 环境适配（这台机器的坑）

| 项 | 结果 |
|---|---|
| 拉代码 | ❌ `github.com:443` 超时 → ✅ 走 `codeload.github.com` 的 tarball（37 MB，2340 文件） |
| 装 CLI | ✅ `uv tool install`（走阿里云 PyPI 镜像）→ `nanolize` v1.2，依赖只有 mcp + tiktoken |
| `nanolize doctor` | ⚠️ **无输出、不返回**（120 s 超时未结束）—— 未查明原因（可能是默认要扫当前目录或等待某项探测） |
| Blender | ✅ 手动装 **4.5.9 LTS**（正是 harness 要求的版本；apt 里的 4.0.2 太老） |
| Slurm / GPU | ❌ 无 → **harness 模式不可跑**；但 **skill 单智能体模式完全可跑** |

> 💾 **磁盘是这个机器的真约束**：装完 Blender 后根分区只剩 ~650 MB（99%）。
> 清理手法：`journalctl --vacuum-size=100M` + `npm cache clean --force`（两者都安全，可回收约 0.6 GB）。

### 6.2 ✅ 跑通：按 skill 规范写一个「代码转视频」并渲染成片

严格照 `skill/references/blender.md` + `references/audio.md` 的规范手写三个文件：

- `scene.py` —— 单文件 Blender 场景：木桌 / 背景墙 / **玻璃弹珠（Principled，Transmission=1, IOR 1.48）** / 红书 / 陶瓷杯 / 铅笔；
  暖色 key（面积光，左）+ 冷色 fill（右）；相机 31mm、**DOF 焦平面锁在弹珠上**；弹珠沿 X 轴 ease-out 滚动并同步自转；
  规格硬编码 `W,H,FPS,DUR` → `N_FRAMES = round(DUR*FPS)`。
- `audio.py` —— numpy/scipy 程序化音频：房间底噪（低通）+ 玻璃滚木声（**带通 1200–3600 Hz** + 速度包络）+ 撞书的瞬态；
  `put()` 写入严格落在 `[0, N_SAMPLES)`；`assert` 校验 finite / 非静音 / 长度 = `N_SAMPLES`。
- `render.sh` —— `set -euo pipefail`；`blender -b --python-exit-code 1 -P scene.py -a`；ffmpeg 混流。

**结果**：Cycles CPU（2 核，**无 GPU**）640×360 / 24fps / 6 帧 + 音频 → `final.mp4`（h264 + aac），
**实测 5 分 03 秒**。→ **证明「代码 → 视频」这条链路在无 GPU 机器上成立。**

### 6.3 🩸 踩坑记录：默认启动场景的立方体挡在镜头前

**症状**：渲染出来是**一片均匀浅桃色**（左暖右冷的渐变），没有任何物体、没有地平线。
**排查路径（三步定位，值得复用）**：
1. **极简场景验证管线** —— 一个立方体 + 一个球 + 一盏灯 + 相机欧拉角 → **渲染正常**（有几何、有阴影）→ 排除 Cycles/环境问题。
2. **`bpy.context.view_layer.update()` 之后再做投影诊断** —— headless 下 `matrix_world` 是**陈旧的**，
   第一版诊断打印出「所有物体 world 位置都是 (0,0,0)、相机前向 (0,0,-1)」，差点误判成相机没转向；
   **加了 update 之后**投影数据才可信（marble ndc.x=0.891，确实在画面内）。
3. **正交俯视图看全局** —— 直接把每个物体的 `location` 和 `dimensions` 打出来，**一眼看到 `Cube loc=(0,0,0) dims=(2,2,2)`**：
   那是 **Blender 默认启动场景自带的立方体**，正好在原点、挡在相机前 0.45 m，材质是默认灰白 →
   被 key/fill 一照就是那一片「浅桃色」。

**修法**：`for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)` —— 场景脚本第一行先清场。
**教训**：headless 批渲染场景，**默认场景的残留物是最隐蔽的坑**；正交俯视图 + 打印 dimensions 是最快的全局体检手段。

### 6.4 nanolize 自身测试：199 通过 / 3 失败，**根因是容器内的 bwrap**

跑了 7 个测试文件（`test_cli` / `test_mcp` / `test_prompts` / `test_token_count` / `test_verification` / `test_workflow_definition` / `test_understanding`）：

```
199 passed, 3 failed, 218 subtests passed in 838.45s (0:13:58)
```

3 个失败：
- `test_descendants_holding_output_are_killed_once_the_parent_passes` → `'timed_out' != 'passed'`
- `test_launcher_configuration_cannot_change_added_or_removed` → `'unverified' != 'ready'`（基线检查 `make test` 未过）
- `test_probe_retries_once_and_accepts_large_environments` → `'unavailable' != 'recorded'`

**官方 CI 跑的是 `python -m unittest discover -s tests`（不是 pytest）**，本机用 unittest 复跑：**同样 3 个失败** → **不是跑法差异**。

**根因定位（手工复现 `_python_environment` 的探测路径拿到）**：

```
stderr = bwrap: execvp /tmp/tmp62_9qpfc/bin/python: No such file or directory
```

nanolize 的 `runtime_guard` 用 **bubblewrap 沙箱**跑检查，并把解释器路径挂进沙箱。
本机在**容器内**（内核 6.8，bwrap 为 Ubuntu noble 版本），沙箱里**看不到 `/tmp/tmpXXXX/bin/` 这个临时目录**
→ 解释器无法启动 → 检查失败 → 三个测试分别以 `failed` / `timed_out` / `preexisting_failure` 浮现。

**结论：3 个失败是同一个环境根因（容器内 bwrap 路径暴露），不是 nanolize 的逻辑缺陷。**
**对我们的直接启示**：⚠️ **客户若把验收/检查流程跑在容器里，bubblewrap 类沙箱的路径暴露会失效**
→ 金融/政务本地化交付前，**必须单独验证沙箱在目标容器里的挂载行为**，否则「证据齐备」的结论会在客户现场翻车。

---

## 7. `docs/LIMITATIONS.md` —— 别照搬的部分（**官方自己承认的**）

| 限制 | 细节 |
|---|---|
| **画面还没到照片级** | 六部早期片子共 126 帧，**评审没有一帧第一眼认作照片**。目标「看起来像被拍的」，但**不可靠达到** |
| **run 间方差 > 任何开关的效应** | 见 §5.2 —— **单次 A/B 什么都证明不了** |
| **只在一个集群测过** | 全部真实运行都在**同一个 Slurm 集群的 H100** 上；别的集群 / GPU 型号 / 队列策略未测 |
| **Scope** | Slurm only · Blender 4.5 LTS only · **CUDA only**（CPU 只在测试副本里兜底）· **两个商业模型 CLI**（Codex + Claude，无开权重模型试过）· Linux only（bubblewrap）· **共享文件系统**（状态即文件，慢/最终一致的文件系统会拖慢并搞乱运行） |
| **成本** | 10 秒单镜头 960×540 = **1.5–2.1 亿输入 token（约 98% 缓存命中）+ 第二模型族 $4–17 + 96–171 分钟**；4K 分钟级电影 = 数千会话 + 数百 GPU 小时 |
| **五个会话串行** | lead → 包作者 → 镜头作者 → 修复 → 声音 = **75–80 分钟**；**并行只发生在阶段内部，不跨阶段** |
| **lock 独占一张 GPU** | 重场景两次 lock 占 36–39 分钟（占全程 1/4）；且「第一采样前就花了 16.53/16.67 秒」，**降采样救不了** |
| **声音会拖住最后阶段** | 声音会话在 farm 开启后才开始，12–15 分钟，**farm 几秒就完也要等它** |
| **lead 是单点** | 一次 lead 会话（约 8 分钟、约 2% token）**定死了相机、主体尺寸姿态与布局，之后没有任何阶段能改**；两个 lead 给同一 brief 会规划出两个不同车间 |
| **手抓握测不准** | 四次运行里接触检查都报「手套与把手间隙 0.00 mm」，而评审描述的是「没有指缝的连指手套」「悬在杆子上方空握的拳头」；**量的东西（掌垫到表面的距离）≠ 看的人看的东西（手指是否包住）**；四次运行没有任何修复会话修好手 |
| **运动类发现无处可去** | 评审在阶段 4 才第一次看到运动，而数据驱动的运动在阶段 2 就被锁死；arm 场景 3/3/5 条、steam 场景 5/7 条运动发现**全部留到交付仍未解决**；修复会话只能标 `DATA FIXED`，**这个标签让发现悬空** |
| **无打包、无 CI** | 不用 pip 安装；测试跑在 Slurm job 里；477 个测试要 7 小时+、需多个 job 并行，**仓库不提供拆分启动器** |

---

## 8. 对德勤项目的落点（借鉴，不是替换）

> **口径**：Hermes Agent v0.14 仍是德勤项目唯一 Agent 框架（2026-06-29 决策）。
> 本篇属**执行器 / 编排 / 评测方法论**线，不参与框架选型。

### ⭐⭐⭐ 一级（建议直接写进对外材料规范）

- **C1 证据规范改写：单次 A/B 不构成结论。**
  任何「我们对比了方案 A 与 B」的说法，必须补：**① 重复运行 ≥N 次并报告方差**；
  **② 候选方案共享上游的可比设计**；**③ 若能复测，配第三方复测值**。
  （来源：RESULTS.md §"What the data shows" 结论 1）
- **C2 对照组是评审机制的一部分，不是可选项。**
  德勤多方案盲评**必须**带 identical 对照组，量化评审者自身偏置；并按席位族分别报偏置率
  （自报：Claude 288 票 0 选边，Codex 432 票 28 次选边 → **不同模型族的评审者偏置差异要单列**）。
- **C3 「不可对比的决策点」必须显式管理。**
  lead 阶段证明了：**只做一次、后续不可回滚的决策，其误差会被全链路放大**。
  德勤项目里对应的是「总体架构 / 交付范围 / 合同边界」这类决策 → 要么给它们**多方案盲选**机制，要么在文档里标注**单点风险与回滚代价**。
- **C4 「自建基准的第一名」标注「自家考场」。**
  承接既有口径纪律；本项目 README 的 −45.3% / −58.8% / −51.4% / −68.7% / −53.2% **全是自报值，无第三方复测**，
  对外引用必须写「自报值 + 口径条件」。

### ⭐⭐ 二级（架构与机制）

- **C5 调度器与决策层分离。**「调度器是程序，不是 agent」+「状态是文件」两条可直接落我们平台的状态层设计：
  **任一进程可死可重启、无中心 DB → 天然水平扩展 + 抢占恢复**。
- **C6 盲投 + 收据。** judge 只看图不看代码、不知道谁做的；票必须绑定「这张票发的是哪几张图」的收据。
- **C7 gate ≠ fail。** 检查不过 → 写阻塞原因 + 告警 + 等人 resume，**不是崩掉**。交付流程要明确区分「阻塞」与「失败」。
- **C8 凭据降权是硬约束。**「**给会话的登录副本抹掉 refresh token**」「**只有标记 web 的任务能联网**」
  —— 比任何提示词约束都硬，**金融/政务安全评审的基线要求**（与 DSH 的 Secret 遮蔽同向）。
- **C9 hold 熔断。** 账户拒付 / 登录失效 / 会话空转 → 该类会话**全池暂停、时钟停摆、探针复问再恢复**，
  **绝不绕过（不换账号、不换 key）**。
- **C10 证据绑版本。** 证据散列对不上 = gate，不是猜。德勤的验收证据必须与代码版本强绑定。
- **C11 帧级/任务级原子领取 + 记录最后写。**「**没有记录的交付物不算完成**」—— 直接可用作验收口径。
- **C12 预算闸门是缺口。** harness 的 supply 有硬并发上限（`--max-sess/--max-farm/--farm-gpus/--max-gpus`），
  但**官方明说「没有美元或 token 预算」** → 德勤**必须有预算闸门**，别抄这个缺口。

### ⭐ 三级（方法与警示）

- **C13 度量口径 ≠ 感知口径。** 手抓握案例：**物理量算对了，人的感知还是错的**。
  德勤验收指标要明确区分「可计算的物理量」与「人的感知」，后者只能靠盲评。
- **C14 默认关闭 + 回归测试。** 官方贡献指南明写：**新行为必须由一个默认关闭的开关守护，并加一条验证「关闭时旧行为不变」的回归测试**。
- **C15 审计记录体系。** 事件流 / 阶段决策记录 / 投票记录 / 交付说明（**含「还缺什么」**）/ 用量（**保留工作与作废工作分开算**）/ 人工介入留痕。
- **C16 交付物要写「缺什么」。** `delivery.json` 明写「交付了什么 + 还缺什么」—— 比「完成/未完成」二元状态有用得多。
- **C17 可复用的代码规范。** skill 的 7 条（硬编码规格 / 禁外层臃肿 / 零 vendoring / 零残留 / 密集但安全 / 视觉打磨底线 / 软尺寸校准）
  可以直接改写成我们交付代码的自检清单；与既有「录制-对拍-闸门」是**事前约束 + 事后收敛**的互补。

### ❌ 不照搬

- Slurm + CUDA + Blender 4.5 + 共享文件系统的强耦合（我们面向政务/金融本地化部署）。
- **两个商业模型 CLI 的双供应商绑定**（Codex + Claude）；且 **作者与 judge 混用同一族会继承其偏置**（对照数据已量化）。
- 阶段串行带来的 75–80 分钟固定开销（**对我们 24–72 小时交付窗口反而不是瓶颈**，可按场景裁剪阶段数）。
- harness 的「文件即状态」若建立在慢/最终一致文件系统上会失灵（官方自述）。

---

## 9. 复现路径（本机可直接重跑）

```bash
# 1) 拉代码（本机 github.com 不通，走 codeload）
mkdir -p /root/openclaw-repos && cd /root/openclaw-repos
curl -sL -o n.tar.gz https://codeload.github.com/NVlabs/nanolize/tar.gz/refs/heads/main
tar xzf n.tar.gz && mv nanolize-main nanolize

# 2) 装 CLI
UV_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/ uv tool install --python 3.12 /root/openclaw-repos/nanolize
nanolize --version        # → 1.2

# 3) 装 Blender 4.5 LTS（apt 只有 4.0.2，不够新）
curl -sL -o /tmp/b.tar.xz https://download.blender.org/release/Blender4.5/blender-4.5.9-linux-x64.tar.xz
tar xf /tmp/b.tar.xz -C /opt && mv /opt/blender-4.5.9-linux-x64 /opt/blender && rm /tmp/b.tar.xz

# 4) 跑最小 code2video（scene.py / audio.py / render.sh 见 §6.2）
cd /tmp/c2v && bash render.sh
```

**装 harness 独立副本**（官方推荐，Slurm 前提）：
```bash
git subtree split --prefix=nano-code2video/harness -b c2v-standalone
git clone --no-local --single-branch --branch c2v-standalone . "$ROOT/exp/c2v"
cp site/site.example.json site.json   # 按 docs/SITE.md 填集群配置（注意 box.hide）
python3 siteconf.py && examples/smoke/start.sh   # CPU smoke test，无需模型登录
```

---

## 10. 待续（下次跟进）

- [ ] 读 **arXiv:2612.10354 技术报告**：重点看 **lead 阶段为何是单点**、**盲投的统计口径**、**锁/证据与版本绑定的实现细节**。
- [ ] 读 `docs/LIMITATIONS.md` 剩余小节（Judging 之后）：judge 自身的失败模式、`PROOF.md` 的运动证据协议、`OWNER.md` 的回流规则。
- [ ] 跑 harness 的 **CPU smoke test**（需 Slurm；可评估用 `tools/drystart_job.sh` 在本机伪集群跑）。
- [ ] 抄 **skill 的 7 条代码规范**进我们的交付自检清单（与既有「录制-对拍-闸门」并列）。
- [ ] 把 **C1 / C2 / C4** 写进对外材料规范（选型报告、方案对比 PPT 的证据口径）。
- [ ] 评估 **C3（不可对比决策点）** 在德勤 MVP 里的具体落点（架构 / 范围 / 边界三类决策分别怎么处理）。
- [ ] 核 `nanolize doctor` 卡死的原因（可能是环境探测在等网络/Slurm），以便在客户环境部署时给出可靠的前置检查。

---

## 相关

- 论文：<https://arxiv.org/abs/2612.10354> · 官网：<https://nvlabs.github.io/nanolize/>
- 仓库：<https://github.com/NVlabs/nanolize>（Apache-2.0，NVIDIA）
- 教程视频：<https://www.youtube.com/watch?v=M8on5zC0rvE> · 概览：<https://youtu.be/xcmsp6PqqwI>
- 相关笔记：[[2026-10-28 - DeepSeek Harness + DS Bot - 架构分析与德勤项目借鉴点]]（Capability Seam / 配置行打包 / secret 遮蔽）
- 相关笔记：[[2026-11-30 - Datawhale Dive into Embodied AI 开源教程 - 具身智能中文工程教程体系与德勤 Physical AI 借鉴点]]（Sim2Sim 数值门禁 / Sim2Real 上机 SOP）
- 相关笔记：[[2026-11-17 - Apple HALO - 感知式人形机器人全身动作（纯仿真数据 + 零样本 sim2real 91%）与德勤 Physical AI 借鉴点]]（许可红线对照：本篇 Apache-2.0 可商用，宽松得多）
