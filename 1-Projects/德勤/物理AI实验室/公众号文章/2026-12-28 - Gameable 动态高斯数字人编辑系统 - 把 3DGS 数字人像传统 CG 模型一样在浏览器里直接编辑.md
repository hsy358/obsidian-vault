---
title: Gameable 动态高斯数字人编辑系统 —— 把 3DGS 数字人像传统 CG 模型一样在浏览器里直接编辑
date: 2026-12-28
type: video-summary
source: 视频（**Isaac Bratzel 本人发布于 X，2026-12-01**；何大人转述要点 + 附三个开源链接）—— ⚠️ **作者即创始人本人，不是第三方评测**
author: Isaac Bratzel（AvatarOS Inc. 创始人）
tags:
  - 3DGS
  - 数字人
  - 原力灵机
  - 具身智能
  - 浏览器端渲染
  - WebGPU
related_notes:
  - 2026-12-28 - Gameable 动态高斯数字人浏览器端编辑 - fork 治理 与空间分离 ADR 与德勤落点.md
status: 已核实（官方 site/pricing/developers + 引擎仓库 4 份 ADR 全文 + 4 个 3DGS 仓库许可正文）
---

# Gameable 动态高斯数字人编辑系统

> 视频要点（何大人转述，2026-12-28）：
>
> Gameable 推出动态高斯数字人编辑系统，让 3DGS 数字人像传统 CG 模型一样在浏览器中直接精细编辑。核心功能包括：
> 1. 完整骨骼绑定；
> 2. 骨骼权重绘制与调整，实现更精细的动作控制；
> 3. 直接删除或恢复高斯点，配合克隆和修复工具完善模型；
> 4. 纹理绘制与图层编辑，所有操作实时反馈。
>
> 意义在于把动态高斯数字人的制作流程从传统 CG 软件搬到浏览器端，降低编辑门槛。
>
> 开源链接（3DGS 相关，非本系统官方仓库，视频未提供源码地址）：
> `https://github.com/graphdeco-inria/gaussian-splatting`
> `https://github.com/graphdeco-inria/diff-gaussian-rasterization`
> `https://github.com/MrNeRF/awesome-3d-gaussians-splatting`
>
> #3DGS #threejs

---

## 小助核实补充（2026-12-28）

**✅ 四个功能全部属实**，且在官方博客与创始人推文里都能对上：官方卖点原句 "**Fully rigged.** ... **No rigging by hand.**" / "**Paint weights**, clean up edges and paint texture in the app"；创始人推文 "delete or restore **Gaussians**... tools to **clone, heal**, and paint textures... **work in layers**"。

**⚠️ 但要先说清一个身份问题**：**视频作者就是 Gameable 的创始人本人**（Isaac Bratzel，AvatarOS Inc. 创始人，也是 `MrNeRF/awesome-3D-gaussian-splatting`、`LichtFeld-Studio`、`GaussianSplats3D` 这套 3DGS 开源生态的作者）。所以这是**厂商创始人演示自家产品**，不是第三方评测 —— 引用时不能写成"实测"。

**⚠️ 三个链接：两个不可商用，一个 404**

| 链接 | 状态 | 许可 | 判定 |
|---|---|---|---|
| `graphdeco-inria/gaussian-splatting` | ★24835 | API `NOASSERTION`；正文 Inria License："*may be used **'non-commercially'**, i.e., for research and/or evaluation purposes only*" | 🔴 **不可商用** |
| `graphdeco-inria/diff-gaussian-rasterization` | ★1517 | 同一份许可，更狠："*THE USER CANNOT USE, EXPLOIT OR DISTRIBUTE THE SOFTWARE **FOR COMMERCIAL PURPOSES OF ANY NATYPE**...*" | 🔴 **不可商用** |
| `MrNeRF/awesome-3d-gaussians-splatting` | **404** | — | ⚠️ **链接名有误**，真实是 **`MrNeRF/awesome-3D-gaussian-splatting`**（★9049，MIT，2026-12-21） |

> 何大人那句「非本系统官方仓库」的判断是对的 —— 这三个都不是 Gameable 本系统的源码。**本系统真正开源的是引擎 `getgameable/gameable-engine`（MIT）**，视频里没给。

**✅ 商用友好替代栈**（已逐个核许可）：`getgameable/gameable-engine` MIT ✅ ／ `playcanvas/supersplat` ★10898 MIT ✅（浏览器端 3DGS 编辑器）／ `mkkellogg/GaussianSplats3D` ★3009 MIT ✅ ／ ⚠️ `MrNeRF/LichtFeld-Studio` ★4276 是 **GPL-3.0**（copyleft，红线）。

**📌 产品与商业事实**

- **Gameable = AvatarOS Inc. 的产品**，private beta；角色 = **dynamic gaussian avatar**（3DGS + 骨骼 + 面部 + 声音 + 动画 + 独立分享页），云端构建 **25–35 分钟**。
- 引擎：three.js **r186** `GaussianSplat` + **WebGPU** 渲染，游戏逻辑编译成 **QuickJS WebAssembly**（**WIT world** 契约，含 Rust guest），内置 **Jolt 物理** / **authoritative multiplayer rooms**；29 个 package，v0.2.0。
- 定价：**新角色 120 credits**；Free $0 / Starter $29 / **Creator $99（1500 credits，$99/月起才「免 branding 发布」+ BYOK）** / Pro $249 / Scale $999 / Enterprise 定制（SSO + 角色 + **肖像权合同**）；**$1 = 5 credits**；每角色一次免费全量重做。
- ⚠️ **数字人商用必须有被摄者肖像授权** —— 只有 Enterprise 档才提供 likeness contracts，这条要在报价前问。

**⚠️ 第三方已实测的缺陷**（Daniel Farinax, 2026-12-08）：Gameable 把**静态** 3DGS 绑到 **Meta MHR 骨架 + Google GNM 面部**，静态近景很好，但 **大角度关节旋转（如挥手）会把 splat 撕开**，尤其遮挡的腋下区域；构建 25–35 min。→ 这正好解释了"权重绘制"这个功能为什么重要（它是修撕裂的手段）。

**⭐⭐⭐ 真正的价值在引擎仓库的五份 ADR（不属于视频内容，但更值得抄）**

1. **ADR 0005** — three.js r186 的 `GaussianSplat` 属性只拷一次、只在相机方向变化 > ~1.81° 才重排、**没有逐帧更新路径** → 动态角色必须 fork。他们的做法是 **insertion-only patch + `diff-upstream.mjs` 剥掉改动块后断言与上游 `three@0.186.0` 逐字节相同**（sha256 记 `UPSTREAM.md`，作为 pretest + 单测双跑）。
2. **ADR 0007** — **「用哪个绑定后端」与「发什么表达空间」必须分开**（`rig` vs `expression_space`），理由是"两个宽度恰好相同的空间，否则无法区分"。
3. **ADR 0007** — Google GNM 只是**矩阵乘 + LBS**，走推理运行时更慢且会拖进第二个执行提供方 → **直接写成 WGSL shader，不用 ONNX**。
4. **ADR 0012** — pack 脚本只 import 一个常量模块取参数布局，**防止模型参数块变化被静默烘焙成过期布局**。
5. **ADR 0014** — 第三条角色路径：**skinned glTF**（带 `JOINTS_0`/`WEIGHTS_0` 的 GLB + 内嵌动画），**不需要 WebGPU**，可跑 WebGL 回退 —— 若客户不要求"真 3DGS 质感"，这条路径工程量与风险远低于 splat 路径。

**🎁 顺手发现**：官方还给 **MCP connector**（`https://mcp.gameable.com/mcp`，11 个工具），且 **Gizmo 花钱前必须先问**（"nothing is charged without a yes"）；配套 `getgameable/voxy`（MIT）做浏览器端语音采集（always-on + **pre-roll 环形缓冲** + **Silero VAD in Web Worker** + 可选 RNNoise WASM + **barge-in** + 可观测状态机）—— 与我们笔记里 MiniSkydive 的端侧 ASR 是同一条技术路线。

---

**完整研究笔记（含 4 份 ADR 逐条拆解、许可核验表、德勤落点 E1–E10）**：
`/root/vault/1-Projects/德勤/物理AI实验室/研究笔记/2026-12-28 - Gameable 动态高斯数字人浏览器端编辑 - fork 治理 与空间分离 ADR 与德勤落点.md`
