---
title: Gameable 动态高斯数字人浏览器端编辑 —— 真正值钱的是那五份 ADR：fork 治理 / 能力边界显式化 / 空间不混用 / 「模型 vs 算子」的决策纪律，与德勤落点
date: 2026-12-28
type: research-note
subject: getgameable/gameable-engine（MIT，★15，2026-10-05 建仓，v0.2.0）/ AvatarOS Inc. · Gameable（private beta SaaS）/ 视频作者 = 创始人 Isaac Bratzel 本人 / three.js r186 GaussianSplat fork / Google GNM 参数化头（Apache-2.0）/ Meta MHR 骨架 / Jolt 物理 / QuickJS+WIT WASM / Voxy 端侧语音（MIT）
tags:
  - 德勤项目
  - 3DGS
  - 数字人
  - 浏览器端渲染
  - WebGPU
  - ADR
  - fork 治理
  - 许可纪律
  - 命名空间隔离
status: 已核验（GitHub API 逐仓库读元数据 + **逐份读 4 篇 ADR 全文** + official site/pricing/developers 页 browser 取全文 + 创始人推文原文 + 第三方拆解 + 4 个 3DGS 仓库许可正文；**未注册试用 Gameable**）
related_notes:
  - 2026-12-28 - Meta ActionMeshV2 - 视频到 4D（身份-姿态因子分解 + 128 形变节点稀疏运动空间 + 结构性防漂移）与德勤 Physical AI 借鉴点.md
  - 2026-12-26 - 潜界 Versal 通用动作接口 - 跨本体预训练 + 异步双系统 + Learning from Agent Corrections 与德勤 Physical AI 借鉴点.md
  - 2026-12-15 - Google Antigravity Robotics Plugin - 具身 Agent 的技能化封装与德勤 Physical AI 落点.md
  - 2026-11-17 - Apple HALO - 感知式人形机器人全身动作（纯仿真数据 + 零样本 sim2real 91%）与德勤 Physical AI 借鉴点.md
source: 视频（Isaac Bratzel 2026-12-01 发布于 X，31,382 观看 / 514 like / 607 bookmark，何大人转述要点 + 附三个开源链接）→ 一手：https://gameable.com · https://gameable.com/developers · https://gameable.com/pricing · https://github.com/getgameable/gameable-engine · https://www.avataros.com/about
---

# Gameable —— 把 3DGS 数字人的"CG 工作流"搬进浏览器

> 何大人转的是一条视频。视频作者不是第三方评测者 —— **就是 Gameable 的创始人本人**（Isaac Bratzel，2022-11 创立 AvatarOS Inc.，也是 `MrNeRF/awesome-3D-gaussian-splatting`、`LichtFeld-Studio`、`GaussianSplats3D` 这套 3DGS 开源生态的作者）。所以这不是"第三方评测"，是**厂商创始人演示自家产品**。这个区别决定了我们该怎么引用。
>
> 但这一篇的真正价值不在产品，**在 `getgameable/gameable-engine` 仓库里那五份 ADR** —— 一个 29 个 package、4778 个文件的 MIT 开源引擎，把"怎么给上游打 patch 而不打烂""怎么让两个语义不同的空间不混用""什么时候该写 shader 而不是走推理运行时"这些我们反复踩的坑，全部写成了可执行的工程决策。

---

## 0. TL;DR（10 条）

1. **⭐ Gameable = AvatarOS Inc. 的产品**，把照片/插画/一句话变成 **dynamic gaussian avatar**（3DGS + 骨骼 + 面部 + 声音 + 动画 + 独立分享页），**浏览器内实时跑**，**private beta**。云端构建 **25–35 分钟**。
2. **⭐ 视频作者即创始人**（Isaac Bratzel，2026-12-01 发推，31,382 观看 / 607 bookmark）。何大人转的四个功能（骨骼绑定 / 权重绘制 / 高斯点删改+克隆修复 / 纹理绘制+图层）**在官方博客与创始人推文里都能对上**，属实。
3. **⭐⭐⭐ 真正的资产是 `getgameable/gameable-engine`（MIT，★15，v0.2.0）**：three.js **r186** 的 `GaussianSplat` + `WebGPURenderer`，游戏逻辑编译成 **QuickJS WebAssembly**（**WIT world** 契约，**含 Rust guest 示例**），内置 Jolt 物理 / 输入 / 音频 / animated splat characters / **authoritative multiplayer rooms**；29 个 package，用 changesets 管理版本。
4. **⭐⭐⭐ ADR 0005 是整套方法论的核心**：three.js r186 的 `GaussianSplat` **属性只拷一次**、**只在相机方向变化 > ~1.81° 时才重排**、**没有逐帧更新路径**、**拿不到底层 GPUBuffer** —— 而动态角色需要**每帧从 compute shader 重写每个高斯**。子类做不到（构造函数在 `super()` 返回前就做了 3/5 个决策），子类方案要分配再丢弃 `capacity*13` floats：**25 万高斯角色 = 13 MB + ~90 ms CPU**。他们的解法是 **fork + insertion-only patch**：每处改动包在 `// GAMEABLE EDIT <n> BEGIN/END` 之间，`diff-upstream.mjs` 剥掉这些块后**断言结果与 `three@0.186.0` 的 `GaussianSplat.js` 逐字节相同**（sha256 记进 `UPSTREAM.md`），**作为 pretest + 单元测试跑**。
5. **⭐⭐⭐ ADR 0007 的「两个空间必须分开」**：`rig` 说**用哪个绑定后端**（`orl` / `gnm` / `skinned`），`expression_space` 说**发什么数据**（`arkit52` / `gnm387` / `gnm68`）。原文理由：**"两个宽度相同但语义不同的空间否则无法区分"**。→ 这是我们执行器抽象层最该抄的一条（`joint` / `tcp` / `eef` 三种状态空间同名不同义）。
6. **⭐⭐ ADR 0007 的「模型 vs 算子」决策纪律**：Google GNM 是参数化头部（253 identity + 383 expression 参数，Apache-2.0），**只有 Python 和 `.npz`，没有 ONNX 导出、也不会有**。理由逐字：*"the model is a matrix multiply and an LBS, and pushing that through an inference runtime would be slower than running it as a shader, and would drag a second execution provider into the frame."* → **直接写成 WGSL shader（`gnm_blend.wgsl`），不引入推理运行时。**
7. **⭐⭐ ADR 0012 的「单一真源防静默漂移」**：`.aosrig` 转换脚本**直接读 npz keys，不 import aosrig**，这样只靠 numpy 就能复现 pack；但**只为一个目的**尝试 import —— 若能 import，参数布局与 region 名取自 `block.HeadLayout` 而非脚本常量 → **模型参数块变了不会静默烘焙出过期布局**。header 记录 sha256。→ 与 Antigravity 那条 "Never game thresholds to mask collider defects" 同族。
8. **⚠️ 何大人给的三个链接，两个不可商用、一个 404**：
   - `graphdeco-inria/gaussian-splatting` → API `NOASSERTION`，正文是 **Inria Gaussian-Splatting License**：*"may be used 'non-commercially', i.e., for research and/or evaluation purposes only"* → 🔴 **不可进德勤客户交付物**
   - `graphdeco-inria/diff-gaussian-rasterization` → 同一份许可，措辞更狠：*"THE USER CANNOT USE, EXPLOIT OR DISTRIBUTE THE SOFTWARE FOR COMMERCIAL PURPOSES OF ANY NATURE"* → 🔴
   - `MrNeRF/awesome-3d-gaussians-splatting` → **404**，真实仓库名是 **`MrNeRF/awesome-3D-gaussian-splatting`**（★9049，MIT，2026-12-21）
   - 三者**都不是本系统源码**，只是 3DGS 社区的通用参考。
9. **⚠️ 商用可行路径（三条，按许可友好度）**：**`getgameable/gameable-engine` MIT** ✅ ／ **`playcanvas/supersplat` ★10898 MIT**（浏览器端 3DGS 编辑器，PlayCanvas 官方）✅ ／ `mkkellogg/GaussianSplats3D` ★3009 MIT ✅ ／ ⚠️ **`MrNeRF/LichtFeld-Studio` ★4276 是 GPL-3.0**（copyleft，红线）→ 只作独立进程/只读参考，不链接进闭源交付物。
10. **⚠️ 商业条款有硬门槛**：**Creator（$99/月）起才能 "Publish without branding" + BYOK（自带 key）**；**Free / Starter 都带 Gameable branding 且 Free 无下载**；**只有 Enterprise 档才给 SSO + 角色权限 + 肖像权合同（Likeness contracts）** —— 数字人商用**必须有被摄者肖像授权**，这条是德勤给客户做数字人的前置合规项，不能等到交付才发现。

---

## 1. 事实卡（2026-12-28 实测）

| 项 | 值 |
|---|---|
| 产品 | **Gameable**（gameable.com），**private beta** |
| 公司 | **AvatarOS Inc.**（Avataros），创始人 **Isaac Bratzel**（2022-11 创立；也是 MrNeRF 系作者），总部美国 |
| 角色形态 | **dynamic gaussian avatar**：3DGS + 骨骼 + 面部 + 声音 + 动画 + 可分享独立页 |
| 构建 | 云端 **25–35 分钟**；从照片/插画/文字 prompt |
| 引擎 | **`getgameable/gameable-engine`**，**MIT**，★15 / fork 2，2026-10-05 建仓 → v0.1.0 → v0.1.1 → **v0.2.0（2026-12-16）**；4778 文件 / **29 个 package** |
| 渲染 | three.js **r186** 的 `GaussianSplat` + `WebGPURenderer`；静态 splat 有 **WebGL 回退** |
| 游戏逻辑 | TypeScript → **QuickJS WebAssembly**（**WIT world** 契约，**Rust guest 示例**）；TypeScript 写，WASM 跑 |
| 内置能力 | **Jolt physics**、输入、音频、assets、**animated splat characters**、**authoritative multiplayer rooms** |
| 脚手架 | `npm create gameable <dir> -- --template <name>`；`npm install gameable`；热重载、**零 Git LFS** |
| 语音 | **`getgameable/voxy`**（MIT）：always-on 麦克风 + **pre-roll 环形缓冲** + **Silero VAD（Web Worker + AudioWorklet）** + 可选 RNNoise WASM 降噪 + **barge-in** + 可观测状态机（`IDLE`/`LISTENING`/`USER_SPEAKING`/`AVATAR_SPEAKING`/`MUTED`） |
| MCP | `https://mcp.gameable.com/mcp`；11 个工具（`characters` / `character` / `character_picture` / `make_character` / `gizmo_ask` / `gizmo_answer` / `tell` / `gizmo_runs` / `gizmo_wait` / `gizmo_stop` / `stop`）；**Gizmo 花钱前必须问**（"nothing is charged without a yes"） |
| 下载物 | Starter 起三种：① 引擎可加载文件 ② 同文件 + 给 Claude Code 的 **`CLAUDE.md`** ③ 手机轻量版；**Free 无下载**；Unreal/Unity 插件**未出** |
| 定价 | Free $0（100 起 + 30/月）｜Starter $29（500/月）｜**Creator $99（1,500/月）**｜Pro $249（3,750/月）｜Scale $999（15,000/月）｜Enterprise 定制（SSO + 角色 + **肖像权合同** + 发票）；新角色 **120 credits**；**$1 = 5 credits**（$10/25/50/100 包，**永不过期**）；**每角色一次免费全量重做**；重试按成本收费（全身 120 / 头脸 40 / 身体 40 / 重新贴合 10） |
| 许可 | 引擎 **MIT** ✅；角色生成管线**闭源 SaaS**；⚠️ 角色资产的**肖像权归属公开条款未讲清**（Enterprise 才有 likeness contracts） |
| 第三方拆解 | **Daniel Farinax（2026-12-08）**："Gameable 把**静态** 3DGS 绑到 **Meta MHR 骨架 + Google GNM 面部**，静态近景很好，但**大角度关节旋转（如挥手）会把 splat 撕开**，尤其遮挡的腋下区域"；构建 25–35 min |

---

## 2. 视频四个功能逐条核实

| 视频说法 | 官方口径 | 判定 |
|---|---|---|
| 完整骨骼绑定 | 官方博客："**Fully rigged.** A body and a face that move, built for you. **No rigging by hand.**"；ADR 0007/0012/0014 显示骨骼来自 **Meta MHR**（`aosrig_v0`，114 joints / 30,031 verts）与 **Google GNM**（253 identity + 383 expression 参数，Apache-2.0） | ✅ 属实 |
| 骨骼权重绘制与调整 | 创始人推文："**you can paint weights as you would expect in a typical CG workflow**"；官方博客卖点行："**Paint weights**, clean up edges and paint texture in the app" | ✅ 属实 |
| 直接删除/恢复高斯点 + 克隆修复 | 创始人推文："**delete or restore Gaussians** to clean up any edges or artifacts... tools to **clone, heal**, and paint textures" | ✅ 属实 |
| 纹理绘制 + 图层 + 实时反馈 | 创始人推文："**work in layers** and add more adjustments as you go"；"feedback is built right into the app... add a snapshot and tell the team what isn't working well" | ✅ 属实 |
| **「把动态高斯数字人的制作流程从传统 CG 软件搬到浏览器端，降低编辑门槛」** | 官方定位一致："**Editable.** Paint weights, clean up edges and paint texture in the app"；引擎 MIT 开源，浏览器 + 手机可跑 | ✅ 属实，**且定位比"游戏 demo"更宽** —— 官方明说也可"take a character into your own game" |

---

## 3. ⭐⭐⭐ 五份 ADR：真正该抄的部分

### ADR 0005 · fork three.js 的 GaussianSplat（insertion-only patch）

**问题**（原文）：
- three r186 的 `GaussianSplat` 把属性**一次性**拷进 storage buffer，**只在相机方向移动超过约 1.81° 时才重排**；
- **没有逐帧更新路径**，**没有办法拿到底层 `GPUBuffer`**；
- 而 splat 角色需要**每帧从 compute shader 重写每一个高斯**。
- **子类做不到**：五个行为里有三个是基类构造函数在 `super()` 返回**之前**就决定的（跳过 O(N) repack、不保留 source geometry、不从零填充数据推导 bounds）→ 子类方案必须"分配再丢弃 `capacity * 13` floats"：**25 万高斯角色 = 13 MB + ~90 ms CPU**。

**解法**：
- fork `GaussianSplat.js` 到 `packages/splat/src/three-fork/`，**insertion-only patch**；
- 每处改动包在 `// GAMEABLE EDIT <n> BEGIN` / `END` 之间；
- `packages/splat/scripts/diff-upstream.mjs` 剥掉这些块、把重写的 import specifier 映射回去，**断言结果与 `three@0.186.0` 的 `examples/jsm/objects/GaussianSplat.js` 逐字节相同**（sha256 记在 `UPSTREAM.md`）；
- **该脚本作为包的 `pretest` 与单元测试运行**；
- 六个标记块：一个 import remap + **五处真实改动**。

> **这是"给上游打 patch 又不打烂"的最完整范式**：可 diff、可审计、可自动验证"我们没偷偷改上游语义"。

### ADR 0007 · 可插拔 RigBackend

**接口契约**：`kind` / `controlNames` / `vertexCount` / `init` / `setControls` / `setJointOverrides?` / `encode(encoder)` / `vertsBuffer` / `vertsAABB` / `dispose`。bundle 的 `scene.json` 用可选 `rig` 块声明后端，不声明默认 `orl`。

| 后端 | 实现 | 关键数字 |
|---|---|---|
| `orl` | vendored **OpenRigLogic wasm** + int8 blendshape deltas + GPU 上 LBS；**分支 < 4096 顶点**（头发、衣物）走更省的 **shell 路径** | 中性姿态以**厘米**为单位 |
| `gnm` | 烘焙 `.aosrig` 包，跑成 **WGSL**（`gnm_blend.wgsl`）：383 系数线性混合 + LBS；**明确不用 ONNX** | **17,821 顶点**、米制、383 表达系数 + 4 个 gaze 角度 |

**两个空间必须分开**（原文）：`rig` 说"哪个 rig 摆了脸"，`expression_space`（`arkit52` / `gnm387` / `gnm68`）说"动画层该发什么" —— 分离的理由是 **"two spaces that happen to share a width are otherwise indistinguishable"**（两个宽度恰好相同的空间，否则无法区分）。

### ADR 0012 · GNM 头 → `.aosrig` BakedHead

**契约 = `BakedHead` npz**，字段：`neutral (V,3)` / `basis (E,V,3)`（f16 或 f32）/ `faces` / `quads` / `uv` / `quad_uv` / `eye_positions (2,3)` / `eye_weights (2,V)` / `stitch_local` / `skin_index (V,4)` / `skin_weight (V,4)`。

**可复现性设计**：转换脚本**直接读 npz keys，不 import `aosrig`** → 只靠 numpy 就能在一台干净机器上复现 pack；但**只为一个目的**尝试 import —— 若能 import，参数布局与 region 名取自 `block.HeadLayout` 而非脚本里的常量 → **模型参数块变了，不会静默烘焙出过期布局**。header 记录 sha256。

### ADR 0014 · 第三条角色路径：skinned glTF

- manifest 里 `rig: { backend: 'skinned' }` → 自身 `src` 是带 `JOINTS_0` / `WEIGHTS_0` 的 **GLB**，动画作为 glTF animation 内嵌；
- 桥接层用 three 的 `GLTFLoader` 加载，`SkeletonUtils.clone` **每个 spawn 克隆一份**解析后的 scene，把 rig root 交给 `createAnimator` —— **同一个 animator** 同时驱动 splat 路径与真实 `SkinnedMesh`；
- **这条路径不需要 GPU 设备、不需要 compute pass、不需要 WebGPU** → 可跑 **WebGL 回退**；
- 骨架来自 `aosrig_v0`（`soma-x` fork）：原生 **MHR LOD1 身体 + GNM V3 头**缝成一个 **LBS mesh，114 joints / 30,031 vertices / authored UVs**；输出 numpy dict（rest vertices / quads / per-corner UVs / **dense weights** / joint names / parents / rest world matrices）；skinning 公式就是 glTF 的 **`world · inv(bind_world)`**；
- **MHR pose space 是约 110 个命名语义标量，不是逐关节旋转** → Mixamo retarget **不是**捷径。

---

## 4. ⚠️ 链接三连的许可核验（重点）

| 链接 | 状态 | 许可 | 判定 |
|---|---|---|---|
| `graphdeco-inria/gaussian-splatting` | ★24835 / fork 3536，2023-07 建仓，**2025-10-17 最后推送** | API `NOASSERTION`（key = `other`）；正文 = **Inria Gaussian-Splatting License**："*The Software may be used **'non-commercially'**, i.e., for research and/or evaluation purposes only*" | 🔴 **不可商用** → 不得进德勤客户交付物 |
| `graphdeco-inria/diff-gaussian-rasterization` | ★1517 / fork 500，最后推送 2024-10 | 同一份许可，措辞更狠："*THE USER CANNOT USE, EXPLOIT OR DISTRIBUTE THE SOFTWARE **FOR COMMERCIAL PURPOSES OF ANY NATURE** AND ANY EXPRESS OR IMPLIED WARRANTIES*" | 🔴 **不可商用** |
| `MrNeRF/awesome-3d-gaussians-splatting` | **404** | — | ⚠️ **链接名有误**，真实是 **`MrNeRF/awesome-3D-gaussian-splatting`**（★9049 / fork 573，**MIT**，2026-12-21 最后推送） |

> **三个都不是 Gameable 本系统的源码**，只是 3DGS 社区的通用参考索引 / 参考实现。何大人给的那句「开源链接（3DGS 相关，非本系统官方仓库）」判断是对的。

**商用友好替代栈（已逐个核许可）**：

| 仓库 | ★ | 许可 | 用途 |
|---|---:|---|---|
| `getgameable/gameable-engine` | 15 | **MIT** ✅ | 本系统引擎本体 |
| `getgameable/voxy` | 1 | **MIT** ✅ | 浏览器端语音采集 |
| `playcanvas/supersplat` | **10898** | **MIT** ✅ | 浏览器端 3DGS 编辑器（PlayCanvas 官方，2026-12-07 推送） |
| `playcanvas/supersplat-viewer` | 658 | **MIT** ✅ | 只读查看器（2026-12-26 推送） |
| `mkkellogg/GaussianSplats3D` | 3009 | **MIT** ✅ | Web 端 3DGS 查看库 |
| `MrNeRF/awesome-3D-gaussian-splatting` | 9049 | **MIT** ✅ | 社区索引 |
| `MrNeRF/LichtFeld-Studio` | 4276 | 🔴 **GPL-3.0** | 训练/检查/编辑/导出 —— **copyleft，只作独立进程或只读参考，不链接进闭源交付物** |
| `MrNeRF/gsplat` | 16 | Apache-2.0 ✅ | CUDA 加速 rasterization |

---

## 5. 德勤落点

> 口径纪律不变：**Hermes v0.14 仍是德勤项目 Agent 框架的唯一选择（2026-06-29 决策）**；本篇属**数字人 / 三维资产 / Web 交付**线，不参与框架选型。

### 5.1 值得整段搬走的（按优先级）

| # | 借鉴点 | 落点 | 为什么值钱 |
|---|---|---|---|
| **E1** | **fork + insertion-only patch + 逐字节一致性断言**（`diff-upstream.mjs` 剥 `GAMEABLE EDIT` 块 → 断言与 `three@0.186.0` byte-identical，sha256 记 `UPSTREAM.md`，**pretest + 单测双跑**） | **我们的第三方 fork 治理模板**（我们 fork 过 `rust-anything` 等） | 这是"改上游但不打烂上游语义"的**可执行**范式 —— 每次 CI 自动回答"我们还差上游多远" |
| **E2** | **单一真源防静默漂移**（pack 脚本只 import `block.HeadLayout` 取参数布局 → 模型参数块变了不会烘焙出过期布局） | **我们 3D/AI 资产的构建链** | 与 Antigravity 的 "Never game thresholds to mask collider defects" 同族 → **静默漂移是交付事故里最难查的一种** |
| **E3** | **能力边界显式化 + 空间不混用**（`rig` vs `expression_space` 分离，理由：*"two spaces that happen to share a width are otherwise indistinguishable"*） | **我们执行器抽象层的坐标空间声明**（`joint` / `tcp` / `eef` / `canonical_contact_in_each_arm_base` 必须显式且不可混用） | 与 DSH Capability Seam、DM1-Flash 的 `state_space` 字段**完全同构** → 三篇研究指向同一条设计纪律 |
| **E4** | **「模型 vs 算子」的决策纪律**（GNM 只是矩阵乘 + LBS → 走推理运行时更慢，还会拖进第二个执行提供方 → 直接写 WGSL） | **我们选型报告的新增一栏：「这是模型还是算子？」** | 避免"万物皆 ONNX/TensorRT"；执行路径数量直接影响交付现场的运维复杂度 |
| **E5** | **Artifact 契约即交付物**（`BakedHead` npz 是契约；只靠 numpy 即可复现；header 记 sha256） | **我们 3D 资产交付包格式**（配合已有的 `points.xlsx`/`layout.dxf`/`models/*.glb` 标准交付包） | "可复现"要落到**只有 numpy 的干净机器也能跑**这个级别 |
| **E6** | **下载物自带给 agent 的说明书**（角色包附 `CLAUDE.md`，教 agent 怎么用它做游戏） | **我们给客户交付工具包时附 `CLAUDE.md`/`AGENTS.md`** | 把"怎么用"随资产一起走，比写在 PPT 里有用 |
| **E7** | **MCP 工具面 + 花钱前必须确认**（`gizmo_ask` → `gizmo_answer` 两步问答；*"nothing is charged without a yes"*） | **我们 Agent 的预算确认纪律** | 与 MEMORY.md 里 Antigravity 的「破坏性动作前必须显式确认」同族 → **计费/高耗能动作前必须显式 ask** |
| **E8** | **VOXY 的语音采集工程细节**（always-on + **pre-roll 环形缓冲**保证首音节不切 + Silero VAD 跑在 Web Worker + AudioWorklet + 可选 RNNoise WASM + **barge-in** + **可观测状态机**而非可驱动） | **我们的语音交互层**（与 MiniSkydive 的端侧 ASR + Silero VAD 同族） | **"状态机你只能观察、不能驱动"** 这个设计比"暴露一堆控制接口"安全得多 |
| **E9** | **每帧从 compute shader 重写每个高斯**（three r186 不支持逐帧更新 → 必须 fork） | **我们若要动 3DGS 渲染器的技术预研项** | 提前知道这个坑，避免选型期被"官方不支持逐帧更新"卡住 |
| **E10** | **商业门槛前置**（Creator $99 起才免 branding + BYOK；**Enterprise 才有肖像权合同**） | **我们数字人项目的商务与合规清单** | 数字人商用**必须**有被摄者肖像授权 —— 这条要在报价前问，不能在交付前问 |

### 5.2 明确**不能**照搬的

1. **Gameable 的角色生成管线是闭源 SaaS** —— 云端 25–35 分钟、credit 计费、角色资产不归你 → **不可进客户交付物**，只能当"浏览器端数字人编辑交互范式"和"引擎 MIT 部分"的参考。
2. **3DGS 社区的 Inria 官方实现不可商用** —— `gaussian-splatting` 与 `diff-gaussian-rasterization` 都是 research-only → 商用只能走 **MIT/Apache 路线**（`playcanvas/supersplat` / `GaussianSplats3D` / `getgameable/gameable-engine`）或**自研**（`gsplat` Apache-2.0 可作起点）。
3. **`LichtFeld-Studio` 是 GPL-3.0** → 只作独立进程或只读参考，**不链接进闭源交付物**。
4. **静态 GS 绑骨架的「关节大角度旋转会撕裂 splat」** —— 第三方已实测（挥手时腋下遮挡区撕开）→ 我们的数字人项目要么提前设计规避（权重手工修补 + 动作幅度限制），要么**直接走 skinned glTF 路径**（ADR 0014 的第三条路径，不需要 WebGPU）。
5. **25–35 分钟云端构建** → 不能进需要秒级响应的场景；也不能进"数据不出境"的政务项目（除非确认数据流）。
6. **免费/低档方案带 Gameable branding** → 商业交付必须 Creator 起（$99/月），且**下载与发布权限分离**（Free 可发布但带 branding、无下载）。
7. **MHR pose space 是 ~110 个命名语义标量，不是逐关节旋转** → 我们若做动作迁移，**不能假设能直接 retarget**。

### 5.3 一句话对外表述建议

> 「Gameable（AvatarOS 出品，创始人 Isaac Bratzel 亲自演示）把**动态 3DGS 数字人的编辑工作流整个搬进了浏览器**：骨骼绑定、权重绘制、高斯点删改与克隆修复、纹理绘制与图层，全部实时反馈。**对我们最有价值的不是产品，而是它开源的 MIT 引擎里那五份 ADR** —— ① 给上游 three.js 打 patch 却能**逐字节断言**没改坏上游语义；② 把「用哪个绑定后端」和「发什么表达空间」**显式分开**，理由是宽度相同的两个空间否则无法区分；③ 明确写下「**这不是模型，是矩阵乘 + LBS，别塞进推理运行时**」这类决策。这些恰好是我们执行器抽象层与交付资产链正在踩的坑。」

---

## 6. 待续

- [ ] 试注册 Gameable（private beta）→ **实测权重绘制 / 撕开问题 / 构建时长**，把「第三方拆解」的缺陷在自家账号上复现
- [ ] 读 `gameable-engine` 的 `packages/splat` 全文 + `diff-upstream.mjs` 实现 → 把 E1 变成我们自己的 **fork 治理 checklist**（对照我们 `rust-anything` 的本地 fork 做法）
- [ ] 读 ADR 0005/0007/0012/0014 **之外**的 ADR（0010 placeholder-assets、0005 之外的 0001–0014）→ 补全他们的决策全貌
- [ ] 核 `playcanvas/supersplat` 与 `GaussianSplats3D` 的**商用条款细节**（MIT 但依赖是否含 GPL 传染组件要逐条看）
- [ ] 评估 **skinned glTF 路径**（ADR 0014）对我们的适用性 —— 若客户不要求"真 3DGS 质感"，**skinned GLB + WebGL 回退**的工程量与风险远低于 splat 路径
- [ ] 把 **E3（空间不混用）** 与 **D11（执行器 HTTP 契约）**、DM1-Flash 的 `state_space` 字段**合并成一条我们自己的坐标空间规范**
- [ ] 把 **E8（Voxy 语音）** 与 MEMORY.md 里 MiniSkydive 的端侧 ASR 章节**并成一篇「浏览器端语音交互」笔记**

---

## 7. 一手来源

| 类型 | 地址 |
|---|---|
| 产品 | https://gameable.com（private beta）· https://gameable.com/developers · https://gameable.com/pricing |
| 公司 | AvatarOS Inc. · https://www.avataros.com/about（创始人 Isaac Bratzel，2022-11 创立） |
| 引擎（MIT） | https://github.com/getgameable/gameable-engine（★15，v0.2.0，2026-12-16）· npm `gameable` · 文档 https://engine.gameable.com |
| 语音（MIT） | https://github.com/getgameable/voxy |
| 关键 ADR | `adr/0005-fork-gaussian-splat.md`（fork + 逐字节断言）· `adr/0007-pluggable-rig-backend.md`（RigBackend + 空间分离）· `adr/0012-gnm-head-via-aosrig-bakedhead.md`（BakedHead 契约）· `adr/0014-skinned-gltf-body-skeleton.md`（第三条路径） |
| 视频出处 | Isaac Bratzel 于 X，2026-12-01T20:00:38Z，31,382 观看 / 514 like / 60 repost / 607 bookmark，标签 `#3DGS #threejs` |
| 第三方拆解 | Daniel Farinax 于 X，2026-12-08T06:25:51Z（静态 GS + MHR 骨架 + GNM 面部；大角度关节旋转撕裂；25–35 min 构建） |
| 3DGS 通用参考 | `MrNeRF/awesome-3D-gaussian-splatting`（MIT，★9049）· `playcanvas/supersplat`（MIT，★10898）· `mkkellogg/GaussianSplats3D`（MIT，★3009）· 🔴 `MrNeRF/LichtFeld-Studio`（GPL-3.0，★4276）· 🔴 `graphdeco-inria/*`（research-only） |
