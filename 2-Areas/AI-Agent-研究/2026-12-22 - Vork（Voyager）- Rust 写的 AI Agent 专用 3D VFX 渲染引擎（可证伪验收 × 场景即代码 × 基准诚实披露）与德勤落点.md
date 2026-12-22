---
title: "Vork（Voyager）—— Rust 写的 AI Agent 专用 3D/VFX/动态图形渲染引擎（可证伪验收 × 场景即代码 × 基准诚实披露）与德勤落点"
type: research-note
created: 2026-12-22
repo: "https://github.com/voyager-so/vork"
official_site: "https://vork.world/"
company: "Voyager（voyager.so）/ 版权方 Nullframe, Inc."
license: "MIT OR Apache-2.0（0.9.3 起，2026-12-17）；此前 v0.1.0–v0.8.0 为 source-available 的 'vork Preview License'"
tags: [Vork, Voyager, Rust, Vulkan, Metal, Slang, wgpu, OIDN, 3D渲染, VFX, MotionGraphics, MCP, AgentSkill, 可证伪验收, 基准诚实披露, 德勤落点]
---

# Vork（Voyager）—— AI Agent 专用 3D / VFX / 动态图形渲染引擎

> **一句话**：Voyager（voyager.so / GitHub `voyager-so`）做的 **Rust 渲染引擎**，**只干一件事：让 AI Agent 用代码写场景、在本机 GPU 渲染出视频/动图** —— 不是 AI 生成视频，是 AI 写代码 → 引擎渲染。
> **⭐ 本篇最值钱的不是渲染器，是三样工程纪律**：
> ① **可证伪验收**（`vork check` CPU 校验 + `vork ask` 读值不渲染 + `.review.json` 帧检查 + **benchmark 用 `.review.json` 自证帧非均匀**）；
> ② **基准诚实披露**（每个数字都写清 build SHA、计时边界、画质差异，**主动写「vork 画质更软、defocus 更糊」**，并公开「EEVEE 是投影不是实测」）；
> ③ **退出码语义化 + 拒绝即指名修复**（`vork help` 为 Agent 而写，refusal 直接给出修法）。
> **⚠️ 重要更正**：公众号《Vork…》说「许可证采用 Source-available 模式」——**这在发表时（2026-12-04）是对的，但 v0.9.3（2026-12-17）已改成 MIT OR Apache-2.0 正式开源**。引用务必按版本分开写。

---

## 1. 事实卡（2026-12-22 GitHub API + 仓库实读 + 官网实读）

| 项 | 值 |
|---|---|
| 仓库 | `voyager-so/vork` / 官网 https://vork.world/ / 母公司 https://voyager.so/ |
| 版权方 | **Nullframe, Inc.**（LICENSE 署名）；组织 `voyager-so`（Voyager，美国） |
| 许可 | **MIT OR Apache-2.0**（**v0.9.3 / 2026-12-17 起**）；此前 v0.1.0–v0.8.0 为 **source-available 的 "vork Preview License"**（见 §3） |
| 语言 / 栈 | **Rust**（27 个 crate：moda-* 内核 + vork-* 应用层）；**wgpu / Vulkan + Metal**；**Slang** 着色器语言；**OIDN** 降噪；OpenVDB（烟雾/流体）；glTF / FBX / **USD** / SPZ 导入；glTF 导出 |
| 热度 | **★2,779 / fork 253 / issue 16** |
| 时间 | 建仓 **2026-11-05**；最新版本 **v0.9.5（2026-12-22）**，节奏 ~3–5 天一版（0.9.1/0.9.2/0.9.3/0.9.4/0.9.5 密集） |
| 分发 | npm `@voyager-so/vork`、PyPI `vork`、GitHub Releases（含 checksum）、`vork.world/install`（sh / ps1）、Homebrew tap；**Vork Cloud**（按秒租 GPU，voyager.so/cloud/vork） |
| 平台 | macOS（Apple Silicon + macOS 15+）、Linux（x64 / glibc 2.35+ / NVIDIA Vulkan 或 AMD Mesa RADV）、Windows 10-11 x64 + NVIDIA。**要求 ray query + storage buffer array；不支持的适配器直接报错而非降级** |
| 组织矩阵 | `vork`（★2779）/ **`physika`（★623，物理引擎）** / `vauss`（Gaussian splat 重建 ★54）/ `vork-examples`（★22，MIT）/ `voyager-3d-plugin`（Claude 插件）/ `voyager-releases`、`voyager-design-releases`（桌面端） |

### 1.1 官方自测性能（**每个数字都带 build SHA + 计时边界 + 画质差异**）

| 对比 | vork | 对手 | 倍数 | 口径 |
|---|---|---|---|---|
| 7 部 1080p 影片（240 帧/24fps）vs Blender 5.2.1 EEVEE | 35.1–92.2 s | 48.1–213.5 s | **1.14–2.32×** | NVIDIA L4；build `81ae2b075`；vork 用 **8 samples + OIDN**，EEVEE 用 **64 samples + 光追**；vork 时间 = 三次热跑中位数（从进程启动到 MP4 完成，含编码）；EEVEE 计时**不含启动与加载** |
| 百万只鸟 192 帧 1080p skim | **92 s**（含 flock 模拟 + 光追 + 降噪 + 编码） | EEVEE **投影 774–1,059 s** | **8.4–11.5×** | vork 三次完整导出中位数、4-sample `std/final`、build `87403377e5`；**EEVEE 是从 8 张热帧外推的投影，不是实测**，且不含模拟/启动/编码 |
| 2D MP4 导出（12 支片）vs Remotion / HyperFrames / fframes | — | — | **2.4–14.8×**（vs Remotion）/ **3.2–13.3×**（vs HyperFrames） | commit `df7c56f5f`；**对手各取其最快配置**；vork 在 **12 支中 L4 赢 9 支 / M4 赢 11 支**；两个最快引擎在每台设备各有 3 支热区间重叠 |

**⭐ 官方主动写下的诚实披露（这段是本篇最该抄的）**：
> "The two workflows use different timing boundaries and picture settings. **The vork movies show softer edges, grainier defocus and some changed highlights.**"
> 且明确：EEVEE 侧是 **extrapolate draw time**（外推），**exclude simulation, startup and encoding**；"Render settings, materials and motion differ between the two workflows."

—— 也就是说：**"快 1.87 倍"是在画质更低、计时边界不同、对照组为投影的前提下得出的**，官网自己把这句话写在基准文件开头。

---

## 2. ⭐ 四个 Agent-native 工程设计（最值得抄）

### 2.1 `vork check` —— CPU 侧可证伪校验（**不开 GPU 就能拒**）

```
vork check SCENE|- [--profile P] [--set KEY=VALUE ...] [--shaders]
```
- **CPU-only validation**，默认匹配 `std/final` profile。
- 覆盖阶段：**JSON/schema → expansion → resolution → bindings → feature/fog admission → assets → shutter sanity → animation/timeline → program reflection → effect proofs**；`--shaders` 还能**不开 GPU 驱动**编译该 profile 的可移植场景着色器。
- **成功输出 `Scene checked successfully` 并 exit 0**；失败**逐阶段收集独立错误**（不短路）；未类型化场景在 expansion 后停。
- 缺失的采样图**替换为洋红色**（不静默跳过）；文件资源必须是可读常规文件。

### 2.2 `vork ask` —— **读值不渲染**（把「看画面」变成「查数据」）

JSON in / JSON out，问答数组同序；**任一问答失败则整条命令报错且不写答案列表**（fail-closed）。可读的类型：
- `{"clip":"info"}` → 时长 / fps / 分辨率 / 帧数 / 首末帧 / **精确帧时长（秒）**
- `{"node":"x","read":"transform|bounds|screen|rig"}` → **屏幕空间包围盒 + 是否在画面内（含占比比例，忽略遮挡）**
- `{"node":"x","read":"rig"}` → **逐条 IK 记录**：名 / 关节选择器 / 权重 / `reached` / `miss_distance`（**世界米制**，`reached` 阈值 **≤ 0.001 m**）
- `{"material":"m","read":"inputs"}` → 求值后的材质输入（含默认值、逐时刻采样、per_shading_point 标记）
- `{"asset":"model.glb","read":"info"}` → glTF/FBX/USD/**SPZ**/Gaussian PLY 的 CPU 侧信息（材质槽、base_color_factor、纹理标记、bounds.vork / bounds.asset 两种包围盒）

### 2.3 `vork session` —— **给程序用的版本化协议**（不是给人看的 CLI）

```
vork session [--gpu N|cpu] [--gpu-memory-mib MIB]   # 保持 GPU / 管线 / 打开的场景常驻
```
- stdin 每行一个 JSON 请求，stdout 每请求回一行 JSON（**含 ok 字段，按请求顺序**）；`"progress":true` 可先发进度事件行再发回复行。
- **协议版本化**：`hello` 返回 `{"protocol":1,"vork":"0.8.0","features":[...]}`。
  - **明确要求「检查 protocol 和 features，不要检查 vork 版本号」**；
  - protocol **只在请求/回复语义变化或字段丢失时才变**；新增 op / 可选字段 / 回复字段 **只加 features 名，protocol 不变**；
  - 已列入 features 的能力**含义不变**；
  - **未知回复字段直接忽略；以 `_` 开头的字段是私有的**；
  - **早于 hello 的 vork 会以 usage 错误拒绝**。
- 能力位：`jpeg` / `rgba8` / `supersedes` / `progressive` / `view` / `ray` / `extras` / `object_index` / `clip` / `progress` / `camera_view` / `error_codes` / `request_warnings` / `frame_budget`。

### 2.4 退出码语义化 + 拒绝即指名修复

```
0 成功（含 stdout 管道被关闭）
2 用法错误
3 场景/程序无效
4 设备、显存、编码器、setup 或未分类失败
5 文件系统 I/O（含 stdout 写失败）
```
- **被拒绝的帧会中止 3D 世界序列或视频渲染**；2D canvas 序列可跳过被拒帧并写其余帧，然后 **exit 非零 + 列出被拒帧索引 + 省略完成元数据**（→ **不给「看似完整」的产物**）。
- `vork help` 明确写着「**为 Agent 写的**」，且 **refusal 直接说出怎么修**；字段名写错会报错并**指名最接近的合法名**。
- 另有 `vork help errors` / `diagnostics` / `limits` 三个排障主题。

### 2.5 Agent Skill 里的「验收纪律」（SKILL.md 原文可直译）

- 「**measure, do not trust your impression of your own picture**」→ 裁切主体并与它应承受的光比较颜色（人被红霓虹照到的那侧会读成红色），或先用自己的话描述画面再回读需求列缺项。
- 「**Require exit zero and fresh metadata. Read warnings; report every omission or substitution. Never silently drop a requested effect.**」
- 「**State what was checked, left unchecked, and whether playback was watched.**」→ **分「查过 / 没查 / 有没有真的看回放」三段汇报**。
- 「Anything that stands on, holds or touches something: **audit contact in code before rendering**」（脚要踩稳、手要贴住道具、不许穿模 → 逐帧在**接触物自身的坐标系**里算）。
- 「Real things from nature: use scanned or modelled assets with a clear licence」（自然物用扫描/建模资产，不用生成模型；生成模型只用于动物）。
- 「Primitive-only stills are technical renders: **do not open any reference**」（纯几何体的静帧是技术渲染，**不许开参考图** → 防止抄参考）。
- 「Budget from measured render time. Save each render for comparison.」
- **参考文件按「读之前」而非「设计之后」触发**：`shot` / `look` / `assets` / `rig` 四张参考表明确写「**Before designing any shot a person will watch**」。

### 2.6 附带的 `.review.json` 帧检查机制

`benchmarks/vs-2d/README.md` 提到：场景可在同名 `.review.json` 里**声明自己的帧检查**；没有该文件时，runner 期望「非均匀帧」（即画面必须真的在动，不能是静帧）。→ **把「画面到底变没变」变成机器可判定的断言**，而不是靠人眼看。

---

## 3. ⚠️ 许可变更史（**引用必须带版本**）

| 版本 | 许可 | 关键条款 |
|---|---|---|
| v0.1.0（2026-11-06）– **v0.8.0（2026-12-03）** | **"vork Preview License"** —— **source-available，明确「不是开源」** | 允许：任意用途含商用、公司内部使用、让 AI Agent 代操作、自行修改、**原样分享**（保留许可与声明）；**专利许可**（若使用会侵犯其专利则授权，但提出专利主张则终止）；**作品归你**（对场景/代码/媒体零主张）<br>**未经书面许可不得**：出售/出租/授权/再许可 vork 或其修改版、分发修改版、**把 vork 或修改版作为托管/管理式服务提供给他人渲染**、移除许可或版权声明<br>⚠️ 但明写：**「为自己组织渲染、把成品交付给客户」是允许的，且不算托管服务**；许可**只覆盖本版本**，后续版本可能改条款（含付费），但**不追溯剥夺你在旧版本上的权利**；贡献者条款：贡献即授予永久、不可撤销、全球、免版税、可用于商业用途的许可 |
| **v0.9.3（2026-12-17）起** | **MIT OR Apache-2.0**（正式开源，双许可自选） | GitHub API 的 `license` 字段仍报 `NOASSERTION`（双许可仓库的通病 → **必须读 LICENSE 正文**） |

**⇒ 对公众号文章的更正**：原文说「许可证采用 Source-available 模式，免费使用不代表可以不受限制地用于商业项目」——
- **前半句**：发表时（12-04）**正确**，现已**过期**；
- **后半句**：**不准确**。旧 Preview License 明写「free to use during the research preview, **including for commercial work**」，且**允许把成品交付给客户**；它限制的是**再分发 / 修改版分发 / 托管服务**，不是商业使用本身。
- 现行版本（0.9.3+）是 **MIT OR Apache-2.0 → 可商用、可闭源分发、可进客户交付物**，**旧版红线全部解除**。

---

## 4. 生态矩阵（同一团队的其它件）

| 仓库 | 许可 | 用途 |
|---|---|---|
| `physika`（★623） | **分部分许可**：引擎 + CLI **MIT OR Apache-2.0**；**Blender 插件 GPL-3.0-or-later**（Blender 要求插件必须 GPL）；示例脚本 MIT | AI Agent 物理引擎：刚体、**断裂与破坏**，号称比 Blender bake 快最多 15× 且更正确 |
| `vauss`（★54） | GitHub 报 NOASSERTION（需读正文） | 快速 Gaussian splat 重建（Blender / Agent / 可复用 3D 世界） |
| `vork-examples`（★22） | **MIT** | 可 fork 的 3D / 动漫 / VFX 场景（含百万只鸟、黑洞透镜、海洋、learning-to-walk） |
| `voyager-3d-plugin` | — | Claude 的 3D 插件（AI 3D 模型 / 游戏资产 / Blender 渲染） |
| `voyager-releases` / `voyager-design-releases` | — | Voyager 桌面端官方下载与更新源 |

---

## 5. 本机落地评估（**装不了**）

| 条件 | 本机实测 | 结论 |
|---|---|---|
| OS | Ubuntu 24.04.4、glibc **2.39** | ✅ Linux x64 满足（要求 ≥2.35） |
| GPU | **仅 Cirrus Logic GD5446 虚拟 VGA**；`/dev/dri/card0` 是 virtio；有 lavapipe 软件 Vulkan | ❌ **要求 ray query + storage buffer array**；官方明确「不支持的适配器直接报错，不做降级 fallback」→ **本机跑不了真实渲染** |
| 磁盘 / 内存 | `/` 已用 95%、仅剩 **3.1 GB**；内存 3.7 GB（已用 2.8） | ⚠️ 源码构建需要 Rust + C/C++ 工具链 + NASM + Slang + libclang + OIDN，**装不下** |
| 备选 | `vork check` / `vork ask` 走 CPU 校验路径 | ⚠️ 理论上 CPU 侧可跑，但**没有可用二进制**（Releases 是各平台包，仍需 GPU 才完整） |

→ **本机只能读源码与文档**；实机验证需 **NVIDIA GPU（L4 / RTX 系列）**机器。

---

## 6. 德勤落点（3D / VFX / 数字内容生产线）

- **B1 可证伪验收的完整链条（本篇最值钱）**：`check`（CPU 确定性校验，**不开 GPU 就拒**）→ `ask`（读值不渲染，把「看画面」降维成查数值）→ `.review.json`（帧检查断言）→ 退出码语义化（**被拒帧中止 + 列索引 + 不给完成元数据**）。→ **我们做仿真/视觉交付物时，「看起来对」不能算通过，必须有「可自动判定为不通过」的那一步**。
- **B2 基准诚实披露模板（可直接抄成我们的对外材料规范）**：每个数字写清 **build SHA + 计时边界（起止）+ 画质/参数差异 + 样本量 + 重复次数 + 取中位数方式**；**对照组若是外推/投影必须显式标注「投影 ≠ 实测」**；**主动写出对自己不利的画质差异**（vork 边缘更软、defocus 更糊）；**对手取其最快配置**（否则就是稻草人）；并给出**「最快者热区间重叠 N 支」**这种诚实披露。这套口径和我们既有笔记里的「诚实报数」「厂商自测必须标注」同族，是**可对外用的严谨写法**。
- **B3 协议版本化（而非版本号语义化）**：`protocol` 整数 + `features` 能力位；**「检查协议与能力，不检查产品版本号」**；新增能力只加 features 名、protocol 不变；未知字段忽略、`_` 前缀为私有；旧客户端以 usage 拒绝。→ **我们 MCP 工具面与内核接口的版本协商范式**（比「加个 version 字段」严谨一档）。
- **B4 拒绝即指名修复**：错误消息直接给出修法与最接近的合法名；`vork help` 为 Agent 而写。→ **拒绝语义一等公民**（与 Unitree RobotSkills、AGH 同族）的又一个工业级样本。
- **B5 退出码分级 + 失败不得留下看似完整的产物**：被拒帧 → 非零退出 + 列出索引 + **省略完成元数据**。→ 我们的交付流水线可抄：**「部分成功」必须可被机器识别为失败**。
- **B6 交付三段汇报纪律**：**「查过什么 / 没查什么 / 有没有真的看回放」** —— 直接落成我们报告模板的一节。
- **B7 「先看再参考」的资料纪律**：参考文件按「**读之前**」触发；**纯几何体静帧不许开参考图**（防抄）；自然物必须用有明确许可的扫描/建模资产（生成模型只用于动物）→ **素材来源合规纪律**。
- **B8 许可演进史值得作为「红线如何解除」的案例**：source-available → 开源只用了 **11 天**（v0.8.0 → v0.9.3）；**旧版仍有效、权利不追溯剥夺**。→ 我们在合同里写「源码许可按交付时版本锁定」时，可引这句做先例。
- ⚠️ **不能照搬 / 不能当事实引用**：① 基准**全部为项目自测**（官网自己写明对照组投影、画质不对等）→ 对外必须写「**厂商自测**」；② 本机无 GPU → **所有性能数字本机无法验证**；③ 第三方组件（OIDN / Slang / OpenVDB / 各格式库）**各自独立许可**，NOTICE 里逐个列（`scripts/generate-notice` 生成，含全平台锁定依赖图）→ **进客户交付物前必须逐条过 NOTICE**；④ `physika` 的 Blender 插件是 **GPL-3.0-or-later** → **插件那部分不可闭源分发**；⑤ 项目仅 7 周龄、~3–5 天一版、16 issue 未收 → **引用要锁 tag / commit SHA**。
- **口径纪律**：Hermes v0.14 仍是德勤唯一 Agent 框架（2026-06-29 决策）；本篇属 **3D / VFX / 渲染引擎**线，**不参与框架选型**。

---

## 7. 待续

- **实机验证**：需 NVIDIA GPU 机（L4/RTX）→ 才能验证 `check` / `ask` 的拒绝语义、session 协议、Slang 编译拒绝信息。
- **`vork-examples` 逐场景读**：百万只鸟（compute shader 群鸟）、黑洞透镜（自定义光传输程序）、learning-to-walk（物理驱动的角色）—— 尤其**「场景内自带程序」的写法**是 Agent 生成特效的范式。
- **`physika`**（物理引擎，★623）值得单独核：刚体 + 断裂破坏，宣称比 Blender bake 快 15×；**许可分部分（引擎 MIT/Apache，Blender 插件 GPL-3.0）**。
- **`vauss`**（Gaussian splat 重建）与 World Labs Atlas / Datawhale 教程的 3D 重建线可横向比。
- 跟 `vork.world/vs/*` 三个对比页（blender / remotion / hyperframes）—— 已实读 vs/blender，其中「**该用哪个**」段落写得比多数厂商诚实（明确承认 Blender 在建模、成熟物理、路径追踪追图质量、任意硬件、人在回路、开源上更强）。
- 跟进：0.9.5 破坏了 `std/path` 的 EXR 合成（漫反射/光泽/透射的直接+间接层不再含表面色，需改成 `(direct+indirect)×color`）→ **升级必读 breaking change**。
