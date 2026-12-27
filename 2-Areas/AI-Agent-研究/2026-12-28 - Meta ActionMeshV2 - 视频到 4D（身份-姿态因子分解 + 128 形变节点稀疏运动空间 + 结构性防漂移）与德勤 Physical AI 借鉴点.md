---
title: Meta ActionMeshV2 —— 视频到 4D（身份-姿态因子分解 + 128 形变节点稀疏运动空间 + 结构性防漂移）（与德勤 Physical AI 借鉴点）
date: 2026-12-28
type: research-note
subject: github.com/facebookresearch/actionmeshv2（**FAIR Noncommercial Research License v1 / 商业不可用** / Meta Reality Labs + UCL + SpAItial / 2026-12-15 建仓 / ⭐447）+ arXiv:2612.29558 + HF facebook/ActionMeshV2（14.56 GB，权重同 NC 许可）
tags: [4D生成, Video-to-4D, 视频到4D, 因子分解, identity-pose, 形变节点, deformation-nodes, 结构化防漂移, 稀疏运动空间, TripoSG, TripoSplat, 3DGaussian, geodesic-skinning, Meta, PhysicalAI, 仿真数据引擎, 合成数据, 许可红线, 口径纪律, 德勤项目]
related_notes:
  - 2026-12-24 - SimFactory（HoneyMeta）开源虚拟工厂 - 工艺因果仿真 × 真协议 × 五级故障注入 × ground-truth 标签与德勤落点.md
  - 2026-12-12 - World Labs Atlas - 自回归视角合成统一 3D 重建与生成 与德勤 Physical AI 落点.md
  - 2026-12-26 - 潜界 Versal 通用动作接口 - 跨本体预训练 + 异步双系统 + Learning from Agent Corrections 与德勤 Physical AI 借鉴点.md
  - 2026-12-23 - NVIDIA Dory 2.0-4B（Nemotron Labs）- 循环深度即推理算力旋钮（Elastic Latent Recurrence × GDP 定长状态 × K 按请求分配 × 逐项 6 胜 7 负）与德勤落点.md
---

# Meta ActionMeshV2 分析（2026-12-28）

> **一句话**：Meta Reality Labs + UCL + SpAItial 开源了 **ActionMeshV2** —— 把「视频里的动作」变成「3D 资产的动作」，
> 做法是**把 3D 资产的潜变量拆成「固定身份 + 稀疏姿态」**：身份只抽一次、**从不被生成**，所以**结构上不可能漂移**；
> 姿态只保留 **128 个表面形变节点**（每节点 3 位置 + 6D 旋转 = 9 维），**一个运动扩散模型同时驱动 mesh 与 3D Gaussians**。
> 端到端比上一代 ActionMesh **快 11×**（91 帧长序列上指标领先 23%）。
>
> ⭐ **对德勤最值钱的不是渲染效果，是那条「不变的部分只算一次、只生成变化的部分」的结构性防漂移范式** ——
> 这与我们长周期交付里的「上下文治理 / 契约冻结 / 只生成增量」是同一族思路，但 ActionMeshV2 给的是**形式化保证**，
> 而非事后修补。（同族印证：DS Bot 的 context steward checkpoint、Unitree 的哈希锁经验库、SimFactory 的因果链留痕。）
>
> ⚠️ **许可红线：代码与权重均为 `FAIR Noncommercial Research License v1`（2025-08-18）** → **德勤商业交付不得拷贝代码或权重**，
> 只能读方法、自研实现（同 HALO / Datawhale / Versal 一贯口径）。
> ⚠️ **口径落差：论文称「发布 ActionBench-Long」，但截至 2026-12-28 未找到其公开数据与评测脚本** → **91 帧上「领先 23%」目前无法第三方复现**。

---

## 0. 事实核实（2026-12-28 抓取，一手）

| 项 | 核实结果 |
|---|---|
| 仓库 | `github.com/facebookresearch/actionmeshv2` ✅ 真实存在（GitHub API 返回小写 `actionmeshv2`；README 给的 URL 用大写 `ActionMeshV2`，均可跳转） |
| 机构 / 作者 | **Meta Reality Labs** + **SpAItial** + **University College London** —— Remy Sabathier、David Novotny、Niloy J. Mitra、Tom Monnier |
| 论文 | **arXiv:2612.29558**（cs.CV，2026-12-17 19:07 UTC 提交，仅 v1，6,467 KB）· 标题《Self-Supervised 3D Shape Factorization for Long 4D Generation》 |
| 前作 | ActionMesh（**arXiv:2601.16148**，CVPR 2026）—— 同作者线，`facebookresearch/actionmesh` ⭐515 |
| **许可** | ⚠️ **`FAIR Noncommercial Research License v1`**（LICENSE.txt 原文确认，GitHub API 显示 `NOASSERTION / Other` → **必须读原文才看得出是 NC**）。**非商用研究用途**，禁商业牟利 |
| **权重许可** | ⚠️ **同为 FAIR Noncommercial Research License**（HF `facebook/ActionMeshV2` 的 `LICENSE.txt` + model card `license: other`）→ **连权重都不可商用** |
| 热度 | ⭐**447** / fork **52** / issue **2**（实查 4 条全是 PR，**无真实 issue**）· 建仓 **2026-12-15 10:29 UTC**，最后推送 **2026-12-22**，**仅 2 个 commit**（Initial commit + 加 arXiv 链接） |
| HF 权重 | `facebook/ActionMeshV2` —— 建仓 **2026-12-10**、最后修改 **2026-12-22**、下载 **2,868**、点赞 **346**；**总计 14.56 GB**：`motion_diffusion_model` **6.49 GB** + `mesh/{decoupler,coupler}` 各 **2.02 GB** + `gaussians/{decoupler,coupler}` 各 **2.02 GB**（全 safetensors） |
| 依赖 | **三个 git submodule**：`VAST-AI-Research/TripoSG`、`VAST-AI-Research/TripoSplat`、`runjie-yan/TripoSplat-Training`；HF 侧另拉 `facebook/dinov2-large`、`VAST-AI/TripoSG`、`VAST-AI/TripoSplat`、`briaai/RMBG-1.4` |
| 运行环境 | PyTorch **≥ 2.4** + 对应 CUDA 版 torchvision；Python ≥ 3.10；**`diffusers<0.37`**（README 明写「0.37+ 与 PyTorch 2.4 不兼容」）· `transformers<5` · `tensordict<0.15`；`diso` 与 `gsplat` 需 `--no-build-isolation` 单独编译 |
| 显存 | README 明写：显存不足加 `--low_vram`（Python 侧 `low_vram=True`），**结果相同、更慢**（与 v1 的 `--low_ram` 同思路） |
| 训练成本 | **内部 34.1K 动画资产语料**（不公开）· decoupler/coupler：**64×H100 训 1 天**（bfloat16 + Muon 优化器）· motion diffusion：**64×H100 训 5 天**（一半卡跑 mesh、一半跑 Gaussians） |
| 基准 | **ActionBench**（`facebook/actionbench`，2026-02-20 发布，128 个 Objaverse-XL 合成对象 × 16 帧 + **tracked** point cloud V=100,000；评价脚本在 **v1 仓库** `actionbench/`）· ⚠️ **ActionBench-Long 未找到公开数据/脚本** |
| 在线 Demo | HF Space `facebook/ActionMeshV2`（README 有链接）—— ⚠️ **本机 huggingface.co 443 不通，未验证是否在线** |

### 0.1 ⚠️ 三处口径落差 / 不可核实项（引用时必须写出来）

| 项 | 论文 / README 说 | 实际查到的 | 处理 |
|---|---|---|---|
| **ActionBench-Long** | §4.3：「we **introduce and release** ActionBench-Long」（48 个对象 × 91 帧） | v2 仓库 **无 eval/bench 脚本**（347 个文件里 `actionmeshv2/` 15 + `rendering/` 3 + `inference/` 1）；HF datasets 搜 `actionbench-long` **0 命中**，facebook org 下只有 `facebook/actionbench`（16 帧版） | ⚠️ **91 帧上「领先 23%」不可第三方复现**；报告里必须写「数据集/评测未随论文公开」 |
| **评测基准归属** | ActionBench 是自建基准 | 但它由**上一代 ActionMesh 的同一批作者**建、并随其发布 | 严格说是「自家考场」，但**数据与评价脚本公开** → 比闭源自建基准可强一档，仍需标注 |
| **训练数据** | 34.1K 内部动画资产 | **不公开** | 无法从头复现，只能用权重；训练侧不可验证 |

> 📌 **口径纪律**：全部性能数字为 **Meta 自测（单次运行口径未声明重复次数）**；对照组（Mesh4D / Motion324 / ActionMesh / L4GM / GVFD / STAG4D / SS4D / DreamGaussian4D）均为**各家在 ActionBench 上自跑**。

---

## 1. 核心方法论：**把 3D 潜变量拆成「固定身份 + 稀疏姿态」**

### 1.1 问题定义

近两年 video-to-4D 有两条路：
- **每帧重生成完整 3D 潜变量**（ActionMesh / SS4D / L4GM 等）→ 慢，且**形状会随时间漂移**（长序列尤其致命）；
- **只生成动作**（Motion324 / Mesh4D / GVFD）→ 快，但**绑死一种表示**（只管 mesh 顶点或只管 Gaussians）。

ActionMeshV2 的赌注：**形状与动作的表征需求是不对称的**——
> 精细几何需要高容量表征，但**时间上不变**；而动作在已知形状的前提下**可以极紧凑地描述**。

于是 4D = **一份身份 + 一串姿态**，而不是「T 份形状」。

### 1.2 因子分解（自监督，无人工标注）

- **姿态 = 128 个形变节点**（deformation nodes）：每个节点 = 表面点位置 `p ∈ R³` + 旋转的 **6D 连续表示** `r ∈ R⁶`（选 6D 而非四元数：连续、适合回归）。
- **Decoupler**：`Id = D(Z, A)` —— 从带姿态的潜变量里**剥掉姿态**，得到姿态不变的**身份**。
- **Coupler**：`Z' = C(Id, A')` —— 把**任何新姿态**装回同一身份 → 得到该姿态下的潜变量。
- **两者同架构**（`_TwoStreamTransformer`）：latent 流与 node 流**各自先过 2 层自注意力**，再**拼接过 6 层联合自注意力**，最后只读出 latent 槽位。width 2048 / 16 heads。
  - mesh：L=2048 token，C=64；3D Gaussians：L=8192 token，C=16。
- **自监督训练信号 = 跨姿态一致性损失（cross-pose consistency）**：
  `L_cross = ‖ C(Id_i, A_j) − Z_j ‖²`（同一资产的两个不同姿态）。
- **同步编码（关键工程细节）**：各姿态独立编码会导致第 ℓ 个 token 描述不同部位 → 必须在**参考姿态上一次性采样表面点与支撑点索引**，所有姿态共享同一 `Q`：`Z_i = E(Φ_i(X*), Q)`。**token 对应关系靠共享索引，不靠下标碰巧对齐。**
- **表示无关**：VAE 冻结、全部目标定义在潜空间 → decoupler/coupler 不绑定特定 VecSet；两种表示各训一对，**但共用同一套形变节点定义** → 单个运动模型通吃。

### 1.3 动作生成：只生成节点序列

- 运动扩散模型 = **DiT，21 blocks / width 2048 / 16 heads**，**rectified flow** 目标。
- 每个节点每帧 = 一个 token（**帧索引用 rotary embedding**）；自注意力横跨全部 `T×K` token。
- 视频条件 = **DINOv2 ViT-L/14** 逐帧特征做 cross-attention；身份条件 = 一次 cross-attention，**所有帧共享**。
- ⭐ **身份永远不参与去噪** → 「身份漂移」在架构上被消灭，而非靠惩罚项。
- **长序列**：16 帧窗口、**重叠 1 帧**首尾相接；所有窗口共享同一份参考节点与同一身份 → **误差只在节点序列上延伸，不会累积到身份**。
- **拓扑修复（附录 B，实用技巧）**：视频首帧生成的 mesh 里「手臂贴身体」这类粘连部位会被拉成大膜 →
  做法是：**保持身份不变**，在「把粘连部位分开的姿态」下重新解码一次参考 mesh（`Z† = C_mesh(Id*, A†)`），再动画它。**无需重训**，只是对 128 个节点做一次短优化（斥力项分开冲突节点对 + 吸引力项让刚性部位整体运动）+ 一次解码。

### 1.4 落地到资产

- **Mesh**：不逐帧解码（会改拓扑、断纹理），而是**直接形变参考 mesh**（保持 topology / UV / 纹理）。
  - 测地蒙皮：每顶点取 **S=6 个测地最近节点**，高斯权重 `w ∝ exp(−d_geo²/2σ_v²)`，`σ_v = (1/3)·max d_geo`；
  - 实际用 **1024 个加密节点**（FPS 选取，as-rigid-as-possible 插值跟随 128 个预测节点）；
  - 输出可选 **glTF skin（≤4 关节/顶点）** 或 **每帧一个 morph target**（精确但更大）。
- **3D Gaussians**：每帧用固定身份重新解码（表达力最强，且 Gaussians 无连接性/纹理，跨帧对应不重要）。

---

## 2. ⭐ 官方数据（自测，全部带口径）

### 2.1 ActionBench · video-to-4D（mesh，16 帧，128 对象）

| 方法 | 3D 源 | CD-4D ↓ | CD-3D ↓ | CD-M ↓ | 耗时 (s) |
|---|---|---|---|---|---|
| Motion324 | H3D-2.0 | — | — | — | — |
| ActionMesh | — | — | — | — | **91** |
| **Ours (mesh)** | H3D-2.1 | **0.061** | **0.045** | **0.145** | **8** |

（论文 Table 1；另跑了 TRELLIS.2 / TRELLIS / TripoSG 三种 3D 源做对照，见论文原表。）

### 2.2 ActionBench · video-to-4D（3D Gaussians，16 帧）

| 方法 | LPIPS ↓ | PSNR ↑ | SSIM ↑ | 耗时 (s) |
|---|---|---|---|---|
| TripoSplat | 0.186 | 15.22 | 0.797 | 141 |
| TRELLIS | 0.184 | 15.20 | 0.800 | 53 |
| STAG4D | 0.200 | 15.88 | 0.801 | 2476 |
| GVFD | 0.198 | 15.27 | 0.799 | — |
| **Ours (3DGS)** | **0.139** | **17.19** | **0.865** | **22** |

→ 对**每项指标的最佳先前工作**：LPIPS **−15%**、PSNR **+0.88 dB**、SSIM **+0.056**。

### 2.3 ActionBench-Long · {3D+video}→4D（mesh，**91 帧**，48 对象）

| 方法 | CD-4D ↓ | CD-3D ↓ | CD-M ↓ |
|---|---|---|---|
| Motion324 | 0.094 | 0.054 | 0.260 |
| Mesh4D | 0.071 | 0.044 | 0.190 |
| ActionMesh | 0.059 | 0.039 | 0.158 |
| **Ours (mesh)** | **0.049** | **0.030** | **0.122** |

→ 对 ActionMesh 的增益从 16 帧的 **2% / 4% / 11%** 扩大到 91 帧的 **23% / 17% / 23%**。
⚠️ **该基准的数据与评测脚本未公开（见 §0.1）**。

### 2.4 效率拆解（单张 H100，128 条 16 帧序列平均，含一次热身）

| 阶段 | Ours (s) | ActionMesh (s) |
|---|---|---|
| Image-to-3D | 4.7 | 4.7 |
| 身份抽取 | **0.2** | — |
| 运动去噪 | **2.5（22×）** | 54.6 |
| 动作施加 | **0.5** | 31.5 |
| **合计** | **7.9（11×）** | 90.8 |

→ 端到端 **11×**；若资产已给定（跳过 image-to-3D）**3.2 s vs 86.1 s = 27×**。
→ 机制：16 帧窗口只需注意 **16×128 = 2,048** 个节点 token（= 一个 TripoSG latent 的体量），而 ActionMesh 要注意 **16×2048 = 32,768** 个 latent token。

### 2.5 身份不变性（论文 Table 4，最有说服力的一组）

Top-1 检索「变换后的对象」在全部对象中的正确率，以及**到同一对象距离 / 到其他对象距离**之比（越小越纯）：

| 表示 | 编码 | 换姿态 | 刚体运动 | 姿态+刚体 |
|---|---|---|---|---|
| mesh | 原始 latent `Z` | 99.2% / 0.47 | **90.6% / 0.85** | 82.7% / 0.89 |
| mesh | **身份 `Id*`** | **100% / 0.09** | **100% / 0.03** | **100% / 0.10** |
| 3DGS | 原始 latent `Z` | 100% / 0.39 | 98.4% / 0.78 | 98.4% / 0.81 |
| 3DGS | **身份 `Id*`** | **100% / 0.09** | 100% / 0.08 | 100% / 0.14 |

→ 原始潜变量在**刚体运动**下几乎失效（0.85 → 与别的对象差不多远）；**抽出的身份则完全不变**。

### 2.6 消融（ActionBench mesh）

| 变体 | CD-4D ↓ | CD-3D ↓ | 耗时 (s) |
|---|---|---|---|
| 完整模型 | 0.063 | 0.055 | 8 |
| 去掉身份条件 | 0.066 | 0.057 | 8 |
| 节点用「方向」代替 6D 旋转 | 0.065 | 0.056 | 8 |
| K=64 节点 | 0.066 | 0.057 | 7 |
| K=256 节点 | 0.062 | 0.055 | **13** |

→ **K=256 几乎不涨分但慢 60%**；K=64 掉分 → **128 是甜点**（自由度不是越多越好，且要报时间代价）。
→ 附加消融：CFG 关闭 → CD-M 从 0.113 退化到 0.117；**CFG=1.4 最优**（2.0→0.115，3.0→0.120）。
→ 去噪步数**极其稳定**：5 / 10 / 15 / 30 步几乎同分（官方留 15 步，因为更少步数会带来轻微抖动）。
→ **动作施加方式几乎不影响结果**：直接用 128 节点蒙皮、或每顶点取 S∈{2,4,8} 个节点，各项指标都在默认值的 **0.001** 以内 → **生成的运动对施加方式鲁棒**。

---

## 3. 官方自陈的局限（论文原文，我们汇报时必须一起说）

1. **只能动画一个参考形状** → **无法建模拓扑变化或新生部件**（论文设想：偶尔与动作联合生成身份更新）。
2. 未来方向：**同一因子分解可支持 text-to-animation**（把视频条件换成文本条件）。
3. ⭐ **论文自己点明的下一站：「节点可作为 agentic motion editing 的接口」** —— 理由是：节点比顶点好操作、对任意形状都有定义、且与身份结合后**每个节点带语义**。

---

## 4. 对德勤项目的落点

### ⭐⭐⭐ 一级（可直接进 NemoClaw Physical AI 提案 / 交付方法论）

**C1 —— 「不变的部分只算一次、只生成变化的部分」= 长周期交付的**结构性**防漂移范式**

ActionMeshV2 最深的洞见不是效果，是**它把「防漂移」从工程祈祷变成了架构保证**：
身份 `Id*` 从头到尾只抽一次、**从不被生成** → 不可能漂移；误差只在「节点序列」这条低维、可延展的轨道上累积。

搬到我们这边：
- **上下文治理**：不要「每轮重新总结全部历史」（每轮重生成 = 逐轮漂移），而是「**契约/身份一次抽取并冻结** + 每轮只生成增量」。
- 这条已在我们的项目里多次出现同族印证：DS Bot 的 **context steward checkpoint**（就地压缩成交接摘要，不打断 session）、Unitree 的**哈希锁经验库**（经验可复用性由哈希判定）、SimFactory 的**因果链留痕**。
- ⭐ **ActionMeshV2 的增量是：它把「不变量不可被生成」写进了模型拓扑**，而不只是靠提示词约定 → 我们设计长时程 Agent 架构时，应优先找这类**结构性保证**，而不是事后加惩罚项/校验。

**C2 —— 状态压缩的收益是「注意力体量」而非「存储」**

128 节点 × 9 维 vs 2,048 个 latent token：**16× 压缩**，注意力从 32,768 token 降到 2,048（**16×**）→ 去噪快 **22×**。
→ 对我们：上下文治理的收益要算在**注意力窗口**上，不是只算 token 数/存储。
→ 我们的 append-only + 摘要压缩策略，可借鉴「**只对增量做注意力**」这一条（与 Dory 的「按请求分配推理预算档位」同族：把算力旋钮放在**增量维度**上）。

**C3 ⭐⭐ —— 「上下文保真度」可以做成可证伪指标，而不是靠人眼看摘要像不像**

ActionMeshV2 的身份不变性用 **Top-1 检索 + 距离比**（0.09 vs 原始 latent 的 0.47–0.89）来证明，这是**可自动复测的数字**。
→ 我们的对应物：**给「上下文摘要 / 交接摘要 / 契约快照」设计同款指标** —— 例如：给定同一任务的不同阶段（换姿态 = 换上下文形态），能否检索回同一「任务身份」？到同一任务的距离是否显著小于到别的任务？
→ 这条直接落在我们「**上下文摘要是否保真**」这个长期无解的问题上，给了一个**可自动验收的判据**（比「摘要读起来像不像」强一个量级）。

**C4 ⭐⭐ —— 「分解 → 组合」的解耦范式，可作为我们执行器抽象层的形式参考**

Decoupler 与 Coupler **同构互逆**，把「不变」与「变」在**表示层**就分开 → 这与 DSH 的 **Capability Seam 三角色**（Service Definition / Provider / Consumer）、与我们「Agent ↔ 执行器分层」是同构设计。
⭐ 但注意别混：ActionMeshV2 的「解耦」在**表示/数据层**（一个 latent 拆成身份+姿态），Versal 的「解耦」在**本体层**（动作接口里没有关节）—— 两者正交，可叠加。

**C5 ⭐⭐ —— 节点作为「Agent 可编辑的动作接口」= 论文自己点名的方向**

论文 §5 明确写：**节点可以作为 agentic motion editing 的接口**（比顶点简单、对任意形状定义、与身份结合后带语义）。
→ 这正是我们「**执行器动作接口**」诉求的 3D 版本：接口不暴露原始自由度（顶点/关节），而暴露**稀疏、带语义、可被 Agent 组合**的中间量。
→ 与 Versal「动作接口里没有机器人专属关节通道」**同族**（2026-12-26 那篇已归档）→ **两个独立来源同时指向「抽象层要瘦」**，可信度提升。

**C6 ⭐⭐ —— 视频→4D 是「仿真/训练数据引擎」的一条现实路径**

单目视频 → 可重渲染任意视角的 4D 资产 → 用于具身训练数据扩增。
⚠️ 但边界要说清：**只做视觉资产，不做物理可交互场景**（无碰撞/无关节语义/无法建模拓扑变化）→ 属于**数据资产线**，不等于「仿真环境」。
→ 与已归档的 **SimFactory**（真协议 + 真值标签 + 因果链）和 **World Labs Atlas**（自回归视角合成）构成三种数据引擎路线：**视觉资产 / 工业物理 / 场景重建**。

**C7 ⭐ —— 「自由度不是越多越好，且必须同时报时间代价」**

K=256 只从 0.063 变到 0.062，却慢 60%（8 s → 13 s）→ **我们要给客户做能力档位时，必须把「时间/成本」和「精度」并列写**，不能只给精度。
→ 与 Vork 那篇的「诚实披露模板」、OR-Tools 那篇的「档位选择」是同一条纪律。

**C8 ⭐ —— 去噪步数 5/10/15/30 几乎同分 = 可写进 SLA 的算力旋钮**

→ 我们交付私有化推理时，同样应给出「**降档不降质**」的证据（在哪一档开始退化、退化多少、代价多少），而不是笼统说「可调」。
→ 与 Dory 的「按请求分配推理预算」是同一族：**把旋钮显式暴露并给边界**。

### ⭐⭐ 二级（方法与警示）

**C9 ⭐⭐ —— ⚠️ 许可红线必须前置到选型表第一列**：FAIR Noncommercial Research License（代码 + 权重 + 数据集三重 NC）→ **德勤商业交付不得含其代码/权重/数据**；只能读方法、自研实现（与 HALO / Datawhale / Versal / FLAME 一贯口径）。
**C10 ⭐ —— 「自建基准」的判定要看两件事**：ActionBench 数据与评价脚本**公开**（比闭源自建基准可强一档），但它由**上一代同一批作者**建 → 仍需标注「自家考场」。
**C11 ⭐ —— 训练数据不公开 → 训练侧不可验证，只能推理侧验证**；任何「我们也训一个」的方案都要自建语料，成本另算。
**C12 ⭐ —— 依赖链要提前算账**：三个 submodule + 四个外部 HF 模型 + `diffusers<0.37` 的版本约束（且 README 明写 0.37+ 与 PyTorch 2.4 不兼容）→ **私有化环境的版本矩阵管理本身是交付成本**。
**C13 ⭐ —— 拓扑粘连的「短优化 + 重解码」修法**（附录 B）：无需重训，只对 128 节点做一次优化 → **「不改权重也能修资产」的思路值得单独记一条**。

### ❌ 不照搬 / 不成立

- ❌ **不作为德勤 Agent 框架选型的一部分** —— 属 3D 生成 / 数据引擎线，**Hermes v0.14 仍是德勤唯一 Agent 框架（2026-06-29 决策不变）**。
- ❌ **不进商业客户交付物**（NC 许可，代码与权重双重受限）。
- ❌ **不承诺「单视频 → 可交互 4D 场景」用于安全关键评估** —— 官方自陈无法建模拓扑变化/新生部件，且训练语料为内部合成资产（真实域只有定性 DAVIS 演示）。
- ❌ **不引用其 91 帧数据作为对外硬指标** —— 数据集与评测脚本未公开，无法复现（且是自测单次口径）。
- ❌ **不承诺本机可跑** —— 本机 **无 NVIDIA GPU**（`nvidia-smi` 不存在）+ **磁盘仅剩 457 MB（100% 满）** → **本地完全无法验证**（连权重都放不下）。

---

## 5. 待续

- [ ] **等 Meta 放出 ActionBench-Long**（数据 + 评测脚本）→ 出了才谈「23% 领先」可复现；可先去 HF 盯 `facebook/actionbench` 的 revision（最后修改 2026-12-03）。
- [ ] **核 HF Space `facebook/ActionMeshV2` 是否在线** —— 本机 huggingface.co 443 不通（hf-mirror 可用但只覆盖 models/datasets API，spaces 返回 HTML），需换网络或浏览器验证。
- [ ] **跟踪两个未合并 PR**（说明工程仍早期）：#3「修复 mesh deformation 死循环与空图崩溃」、#4「GLB morph 导出的非索引三角网格支持」→ 引用时**锁 commit**（当前 `main` 仅 2 个 commit）。
- [ ] **评估「视频→4D」在我们合成数据管线里的位置**：能否为具身训练/演示生成带真值的可重渲染资产（注意：只有视觉真值，无物理真值）。
- [ ] **把 C3（身份保真度的可证伪指标）落成一个我们自己的小实验**：对现有上下文摘要/契约快照做「换阶段检索 + 距离比」评测。
- [ ] **通读 12-26 Versal 那篇的动作接口一节**，与本篇 C5（节点作为动作接口）对照出「瘦抽象层」的统一写法，写进执行器抽象层文档。

---

## 相关

- GitHub：<https://github.com/facebookresearch/actionmeshv2>
- 论文：<https://arxiv.org/abs/2612.29558>（HTML：<https://arxiv.org/html/2612.29558v1>）
- 项目主页：<https://actionmeshv2.rsabathier.com>
- 权重：<https://huggingface.co/facebook/ActionMeshV2>（**FAIR NC，14.56 GB**）
- 前作 ActionMesh：<https://github.com/facebookresearch/actionmesh> · 论文 <https://arxiv.org/abs/2601.16148>
- 基准 ActionBench：<https://huggingface.co/datasets/facebook/actionbench>
- 相关笔记：[[2026-12-24 - SimFactory（HoneyMeta）开源虚拟工厂 - 工艺因果仿真 × 真协议 × 五级故障注入 × ground-truth 标签与德勤落点.md]] · [[2026-12-12 - World Labs Atlas - 自回归视角合成统一 3D 重建与生成 与德勤 Physical AI 落点.md]] · [[2026-12-26 - 潜界 Versal 通用动作接口 - 跨本体预训练 + 异步双系统 + Learning from Agent Corrections 与德勤 Physical AI 借鉴点.md]]
