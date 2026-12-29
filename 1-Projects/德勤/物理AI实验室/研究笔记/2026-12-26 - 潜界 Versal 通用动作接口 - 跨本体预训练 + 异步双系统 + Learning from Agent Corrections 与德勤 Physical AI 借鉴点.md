---
title: 潜界 Versal 通用动作接口 —— 跨本体预训练 + 异步双系统 + Learning from Agent Corrections（与德勤 Physical AI 借鉴点）
date: 2026-12-26
type: research-note
subject: github.com/LatentVerseTech/Versal（**CC BY-NC 4.0 非商用** / Python / LatentVerseTech org / 2026-12-23 建仓 / ⭐11）+ VersalScope（MIT）
tags: [具身智能, Embodied-AI, PhysicalAI, 跨本体, 动作接口, TCP, 执行器抽象层, 异步双系统, DAgger, ActionExpert, FlowMatching, Qwen3.5, 潜界, LatentVerse, 机器之心, 德勤项目, 许可红线, 口径纪律]
related_notes:
  - 2026-11-17 - Apple HALO - 感知式人形机器人全身动作（纯仿真数据 + 零样本 sim2real 91%）与德勤 Physical AI 借鉴点.md
  - 2026-11-30 - Datawhale Dive into Embodied AI 开源教程 - 具身智能中文工程教程体系与德勤 Physical AI 借鉴点.md
  - 2026-10-28 - DeepSeek Harness + DS Bot - 架构分析与德勤项目借鉴点.md
  - ../公众号文章/2026-12-25 - 仅用开源数据打穿具身预训练，潜界开源Versal，给Agent一双听话的「手」.md
---

# 潜界 Versal 分析（2026-12-26）

> **一句话**：潜界科技（LatentVerse）开源了 **Versal** —— 一个「**通用动作接口**」具身操作基座模型：
> 用**纯公开数据**（21,446 小时）预训练出一个**不含任何机器人专属关节通道**的 38 维动作空间，
> 同一份权重**零样本**跑通多款未见机器人；更值得注意的是它上层的 **异步双系统**
> （Agent 规划 ↔ 执行器连续动作）与 **Learning from Agent Corrections**（把 Agent 的纠正自动变成训练数据）——
> **这两点正是我们德勤 Agent 平台「Agent 与执行器分层 + 自我改进闭环」的一手外部案例。**
>
> ⚠️ **许可红线：代码与模型权重均为 `CC BY-NC 4.0`（署名-非商业性使用）**，README 明写
> 「商业授权请联系 LatentVerseTech」→ **德勤商业交付不得拷贝代码或权重，只能读方法、自研实现。**
> ⚠️ **热度实况：仓库 2026-12-23 建仓、⭐11 stars、fork 1，org 账号 3 天前才创建** → 极早期项目，数据全是厂商自报 + 自建基准。

---

## 0. 事实核实（2026-12-26 抓取，一手）

| 项 | 核实结果 |
|---|---|
| 仓库 | `github.com/LatentVerseTech/Versal` ✅ 真实存在 · `versal16b` 等 |
| **许可** | ⚠️ **`CC BY-NC 4.0`**（LICENSE 原文确认，`github.com` API 显示 `NOASSERTION / Other` → **必须读原文才看得出是 NC**） |
| 权重许可 | ⚠️ **同为 CC BY-NC 4.0**（HF model card frontmatter `license: cc-by-nc-4.0`）→ **连模型权重都不可商用** |
| 商业条款 | README：「For commercial licensing inquiries, please contact LatentVerseTech」→ **商业授权需单独谈** |
| 评测基准 | `LatentVerseTech/VersalScope` —— ✅ **MIT 许可**（仿真基准，可商用）· ⭐0 |
| 热度 | Versal **⭐11 / fork 1 / issue 0** · 建仓 **2026-12-23 08:02**，最后推送 2026-12-24 20:12 |
| 组织 | `LatentVerseTech` —— **2026-12-23 07:57 建号**，org，2 个公开仓库，followers 1 |
| 语言 / 体积 | Python / 1.8 MB（代码仓，不含权重）· 171 个条目 |
| 权重托管 | HuggingFace `LatentVerseTech/versal4b` `versal9b` `versal16b` · BF16 safetensors 自包含 |
| 文档 | Blog + **技术报告 PDF** + `docs/USAGE.md` + `ENVIRONMENT.md` + 3 个 model card + **3 个 Agent-Ready Skills** |
| 在线服务 | Versal API（宣称覆盖 40+ 本体）· 官网 latentversetech.com |

### 0.1 ⚠️ 公众号 vs README / model card：**四处口径不一致**（引用必须以 README 为准）

| 项 | 公众号（机器之心） | README / model card | 判断 |
|---|---|---|---|
| 桌面整理提速 | 205 s → 131 s，**降幅 36.1%** | **37.0%** | 数字对不上 |
| RoboDojo | 205.0 s → 146.6 s | **1.40× faster** | 表述不同，量级一致 |
| **推理硬件** | 「**一张消费级显卡**」 | **NVIDIA RTX PRO 6000**（专业工作站卡） | ⚠️ **口径明显夸大**，务必以 README 为准 |
| 4B 精度任务 | 0% → 38.8%(SFT) → 91.3%(DAgger×40) | 0% → **91.3%** | 阶段拆法不同，终值一致 |
| 对比基线 | Poke Aurora / Dream-1 / ORA | 另含 **π₀.₅ = 53.8%** | README 基线更多 |
| VersalScope 规模 | 42 类场景 / 360 原子子任务 | **360 原子子任务 / 1,800 rollouts**，跨 ARX X5、**未见** Franka 2F-85、Tianji Marvin，**六种语言无需翻译** | README 更全 |

> 📌 **口径纪律**：以上全部为**厂商自报值**，无第三方复测；对比对象（Poke Aurora / Dream-1 / ORA / π₀.₅）均为**各家自建基准自跑**
> → 引用时必须写「**自报值 + 口径条件 + 自建基准（自家考场）**」。
> ⚠️ 另注意：**「仅用开源数据」指预训练**（21,446 h 公开数据、零专有数据）；**后训练用的是自采的 10 条 SFT + 40 次 DAgger 纠正**，不是开源数据。

---

## 1. 核心方法论：它真正解决的是「**跨本体**」这一件事

Versal 的立论：通用具身控制难在**不同机器人的数据无法放在一起学**。

以「拿起杯子」为例：单臂与双臂即使夹爪划过相似轨迹，**各关节运动完全不同**；换个相机安装位，同一动作在画面里又变了样。

### 1.1 预训练前的三路对齐（工程含量最高的一段）

| # | 对齐维度 | 具体做法 |
|---|---|---|
| 1 | **时间对齐** | 逐源核对「视频 ↔ 机器人状态 ↔ 控制信号」的时间关系；修复或剔除轨迹中的**异常跳变**；把不同厂商控制信号统一为「**纯刚性（pure rigid）**」；再**重采样**使各来源「每一步的移动距离」尽量接近 |
| 2 | **统一动作描述** | 夹爪指尖操作点统一定义为 **TCP（工具中心点）**；分别用**头部相机**与**腕部相机**的坐标系描述它的位置与姿态 → 模型同时看两个视角，学习「怎么接近、在哪合拢、怎么提起」 |
| 3 | **告知相机↔夹爪相对位姿** | 训练与推理都把**相机内参**、**腕部相机↔TCP 相对位姿**喂给模型 → 换一台机器人、腕部相机装的位置变了，模型**依然知道夹爪指尖在哪** |

### 1.2 真正的护城河：**动作接口里没有关节**

> **「38-dim action / 20-dim proprio，zero robot-specific joint channels」**

关节空间被**彻底排除**，接口只保留**任务空间（EEF）**。这才是「一份权重跨本体」的技术前提；
否则每个本体都要重训动作头。

---

## 2. 动作接口契约（**最值得直接抄进我们执行器抽象层的一段**）

`action_dim=38`，`proprio_dim=20`，`horizon=50`（**一次预测 50 步动作**）。EEF + gripper 布局：

| 维度区间 | 角色 | 表示 | 归一化组 |
|---|---|---|---|
| 0–2 | 右 EEF ΔXYZ | **冻结的 chunk-start 腕部相机系**（米） | `eef_xyz` (q01–q99) |
| 3–8 | 右 EEF ΔRot6D | 同上（ΔR 前两行） | `eef_rot6d` (q01–q99) |
| 9 | 右夹爪 | 恒等，裁剪到 `[0,1]` | none |
| 10–12 | 左 EEF ΔXYZ | 同上 | `eef_xyz` |
| 13–18 | 左 EEF ΔRot6D | 同上 | `eef_rot6d` |
| 19 | 左夹爪 | 恒等 `[0,1]` | none |
| 20–22 / 23–28 | 右 EEF ΔXYZ / ΔRot6D | **主相机系** | `eef_xyz_camera` |
| 29–31 / 32–37 | 左 EEF ΔXYZ / ΔRot6D | 主相机系 | `eef_rot6d_camera` |

`proprio_dim=20`（主相机系）：右 EEF XYZ(0–2) + Rot6D(3–8) + 右夹爪(9) + 左 EEF XYZ(10–12) + Rot6D(13–18) + 左夹爪(19)。

**四个值得抄的设计决定**：

1. **旋转统一用 Rot6D**（取 3×3 旋转矩阵**前两行、行主序**）→ 天然规避欧拉不连续与万向锁，两臂两相机一视同仁。
2. **所有动作增量都在「冻结的 chunk-start 坐标系」**表达** → 整个 50 步动作块在块内自洽，与机器人当前绝对位姿解耦。
3. **相机内参编码成归一化 4D pinhole token**：`[fx/W, fy/H, 2·cx/W − 1, 2·cy/H − 1]` → **主点居中时映射到 0.0**，与分辨率无关。
4. **单臂机器人把 `left_*` 置 `null`，loss mask 自动屏蔽失效维度** → 同一份权重、单臂双臂通吃，不需要分叉。

**标定约定**（`xyz_mat_g`，长度 13）：`[x,y,z, r00..r22, gripper]`，主相机光学系 **+X 右 / +Y 下 / +Z 前**，
`r00..r22` 行主序且满足 `det(R)=+1, RᵀR=I`；TCP 偏移 `p_tcp = p_eef + R_eef @ offset_eef_m`；
腕部外参可选（`T_camera_tcp` → 9D `[tx,ty,tz,rot6d]`），**缺失时 loader 省略该 token 并保持 RoPE 对齐**。

---

## 3. 数据契约：VerseFlow Lance（schema 设计值得抄）

目录结构：`info.json` + 三张 Lance 表 `episodes.lance` / `frames.lance` / `videos.lance`。

**强制不变量**：`global_index == from_global_index + frame_index`（每一帧每一个 episode 都成立）。

- `episodes.lance`：`episode_index(i64)` / `length(i64)` / `from_global_index(i64)` / `task(str)` /
  `videos`（`{camera_key, video_index, from_timestamp, to_timestamp}`）/ **`segments`（子任务监督：`segment_index, start_frame_index, end_frame_index, concise_caption, detail_caption`）**
- `videos.lance`：PyArrow field metadata `{"lance-encoding": "blob": "true"}` 存 MP4/H.264/MPEG4/AV1，PyAV 解码
- `info.json`：必须锁 `lance_versions: {frames, episodes, videos}` 与 `target_fps`

> ⭐ **`segments` 里的 `concise_caption` + `detail_caption` 双字段，就是文章里「精简指令 + 细粒度指令」的落地结构** ——
> 一个 episode 里既标「把杯子拿起来」（任务级），也标「用右臂从侧面靠近、夹住杯柄、向上提起」（步骤级）。
> **标注粒度是「可被语言引导」这件事的真正载体**，而不是模型结构。

---

## 4. 语言可引导性（Steerability）：把「做对了」和「照做了」拆开

文章的关键提问：**「抓住杯柄拿杯子」vs「握住杯身拿杯子」—— 算成功吗？**
对「拿起杯子」这个目标，是成功了；但对下发指令的 Agent，**抓在哪里直接决定下一步能否顺利进行**（比如另一只手要擦杯身，夹爪恰好挡住）。

**训练侧双粒度标注**：先把长轨迹切成原子动作，再混合两种粒度的语言标注；
**失败重抓的过程也如实记录**（机器人第一次没夹稳、松开、重抓 → 细粒度标注照样写进去）；
同时过滤无意义停顿与采集者习惯性多余动作。

**评测侧分离两个维度**：
- **任务成功**（有没有做成）
- **指令遵循**（有没有照做）

真机对照（瓶子/杯子/灯笼 3 组 × 2 指令 × 5 次 = 30 次）：**Versal 28/30 = 93.3%**，Poke Aurora 53.3%、Dream-1 46.7%。
**VersalScope**（MIT 开源，仿真）覆盖 360 原子子任务 / 1,800 rollouts，跨 ARX X5、未见 Franka 2F-85、Tianji Marvin，**六种语言无需翻译**。

---

## 5. 异步双系统 ⭐⭐⭐（**对德勤最有价值的一段**）

> **「机器人在执行当前动作的同时，上层 Agent 可以继续观察、推理、决策。」**

- **Astra（LLM）** 拆长程任务 → 一条条动作指令；**Versal** 依据实时画面与机器人状态**连续生成并执行一段段动作**。
- 分工**随现场动态调整**：Versal 正在放置手中物体时，Astra 已提前决定下一件要抓的；底下物体被碰歪 → Astra 按最新画面改下一步放置指令。
- **Fixed-TCP 接管通道**（经标定）：遇到精细对齐，**Astra 可短暂接管，直接调整夹爪末端目标位姿完成纠偏，再把控制权交还 Versal**。
- **Agent 的干预与纠正被自动记录 → 直接成为 Versal 的新训练数据**（见 §6）。

**实测效果（自报）**：

| 场景 | 指标 | 单独 Astra | 双系统 | 变化 |
|---|---|---|---|---|
| YAM 办公桌整理（四阶段） | 耗时 | 205 s | **131 s** | **−36.1%（README 写 37.0%）** |
| 原版 RoboDojo 42 项长程任务 | 成功率 | 45/126 = **35.7%** | 51/126 = **40.5%** | **+4.8pp** |
| 同上 | 平均调模型次数 | **40.3** | **25.3** | **−37%** |
| 同上 | 平均耗时 | **205.0 s** | **146.6 s** | **−28%** |

---

## 6. Learning from Agent Corrections：从人类示范到从 Agent 纠正学习

**少样本后训练（YAM 四项接触密集任务：插销入孔 / 耳塞包装 / 拧开瓶盖 / 转移易碎薯片）**

| 阶段 | 平均成功率 |
|---|---|
| 零样本 | **0%** |
| 10 条示范 SFT | **38.8%** |
| +10 次人工纠正（DAgger） | **58.8%** |
| +20 次人工纠正 | **71.3%** |
| +40 次人工纠正 | **91.3%** |

- 每组实验均训练 **1,000 步**；
- 40 次纠正后单项：插销入孔 85%、耳塞包装 85%、拧开瓶盖 100%、完整转移薯片 95%；
- ⭐ **每项任务的训练数据中，机器人实际运动时长平均仅 14.8 分钟**（对比 π₀.₅ 的 53.8%）→ **纠正样本的采集成本极低，是这条路线成立的关键**。

**闭环**：在异步双系统里，Agent 已具备「发现错误 → 改指令 → 甚至直接接管纠偏」的能力 →
把**偏差发生时的状态 + Agent 给出的纠正动作**自动沉淀为经过验证的纠正轨迹 → 用于 DAgger 后训练 →
让执行器学会**原本需要 Agent 介入才能完成**的操作。

> ⭐⭐⭐ **这是整篇文章对我们最有价值的一句**：**Agent 不只是使用执行器，Agent 的每一次纠偏都是执行器的训练信号。**
> 这把「Agent 平台」从「调度工具」升级为「能力生产设施」。

---

## 7. 模型与部署（工程参考）

| 模型 | 骨干 | VRAM | 模式 | 延迟（RTX PRO 6000，无 CFG / CFG=4） |
|---|---|---|---|---|
| **Versal-4B** | Qwen3.5-4B + Action Expert | ~12 GB | Flash | **58.1 ms (17.2 Hz)** / 74.0 ms (13.5 Hz) |
| **Versal-9B** | Qwen3.5-9B 多模态 + Dense Flow-Matching Action Expert（hidden 1024 / inter 4096 / AdaLN / beta flow） | ~20 GB | Flash | **68.9 ms (14.5 Hz)** / 89.2 ms (11.2 Hz) |
| **Versal-16B** | **3-Expert MoT**（VLM + FLUX-VAE 世界模型 + Action），支持**未来图像生成** | ~40 GB | Standard | 229.6 ms (4.35 Hz) / 283.3 ms (3.53 Hz) |

- 通用能力含 **VQA**（不只出动作，还能看图问答）；
- **Subtask Start Conditioning**：以 `vit_0` = **子任务起始时刻的固定主相机帧** 作条件；
- 默认 `cfg_text_scale=4.0`，动作 10 步 Euler 采样；
- 关 CFG 提速 **16.17× / 24.93×**，README 宣称最高 **30.40×**；
- 锁定环境栈：Linux glibc≥2.31 / Python **3.10.20** / CUDA **13.0** + cuDNN 9.19 / torch **2.11.0+cu130** / triton 3.6.0 / flash-attn 2.8.3 / fla-core 0.5.2 / transformers 4.57.1 / pylance 10.0.0 / pyarrow 25.0.1 / av 17.1.0。

### 7.1 ⭐ 三个 **Agent-Ready Skills**（和我们生态直接相关，值得逐个读）

| Skill | 范围 |
|---|---|
| `skills/versal-data-adapter/SKILL.md` | VerseFlow Lance schema、标定、**38/20 坐标对齐**（本文 §2/§3 主要抄自此） |
| `skills/versal-posttrain/SKILL.md` | FSDP 后训练，**冻结 q01/q99 统计量**、CFG=4.0 dropout |
| `skills/versal-inference-deploy/SKILL.md` | 机器人部署、**子任务起始帧**、位姿解码、Web Studio |

> 💡 「把领域能力封装成 Agent Skill」这个做法，与我们把研究笔记/规范变成 skill 的路线一致 —— **可作为「外部项目的 Agent-ready 化」样本**。

---

## 8. 零样本跨本体（自报数据）

- 预训练覆盖的 **YAM**：22 项真机任务平均 **92.7%**（四模型第一）
- 未见过的 **天机 50.9%** / **LimX 54.1%**（两机平均 **52.5%**，对比 Poke Aurora 33.4% → **高 19.1pp**）
- 22 任务 × 4 模型 × 3 机器人 × 10 次 = **2,640 次**真机测试
- 另在**至简动力 i7 Pro / 千寻 Moz1 / 星尘 Astribot S1** 展示零样本（这些本体未在预训练中见过）

⚠️ 全部为厂商自报、无第三方复测、对手为各家自建基准自跑。

---

## 9. 对德勤项目的落点

> **口径**：Hermes Agent v0.14 仍是德勤项目唯一 Agent 框架（2026-06-29 决策）。
> 本篇属**执行器 / 物理层 / 数据契约**线，不参与框架选型。

### ⭐⭐⭐ 一级（直接进 NemoClaw Physical AI 提案）

- **P1 执行器抽象层的具体契约范本。** 我们此前的「物理执行器抽象层」只有概念（HALO 三层接口、DSH Capability Seam），
  **Versal 给了可直接落笔的字段级契约**：38 维动作 / 20 维本体感觉 / 零关节通道 / Rot6D / 冻结 chunk-start 系 /
  TCP offset / 归一化 pinhole token / 单臂置 null + loss mask。
  → **我们自己的执行器接口文档可以直接照这个结构写**，并明确「**接口里不放机器人专属通道**」这条铁律。
- **P2 「零关节通道」= 跨本体的前提条件。** 与 HALO 的「三层接口」、DSH 的「Capability Seam 三角色」同一层级，
  但 Versal 补了前两者没说的**「什么不该进接口」** —— **这条否定式约束才是跨本体成败的关键**。
- **P3 异步双系统 = Agent 平台分层的一手外部证据。**
  Agent **不直接控机器人**，只下发动作指令；执行器按实时状态连续出动作；Agent 在执行期间继续推理。
  → 德勤 Agent 平台（Hermes）与物理执行器之间应该是**这种关系**，而不是「Agent 逐关节写控制」。
  可直接作为提案里「为什么需要执行器抽象层」的论据。
- **P4 Learning from Agent Corrections = 平台的数据飞轮设计。**
  我们的平台若只做「调度」，价值封顶；**把 Agent 的每一次纠偏沉淀为可验证的训练信号**，平台才成为能力生产设施。
  → 这是提案里最容易被客户买单、也最少人讲的差异化点。

### ⭐⭐ 二级（方法与警示）

- **P5 标注粒度是「可引导」的载体。** `segments` 的 `concise_caption` + `detail_caption` 双字段结构
  → 我们做行业交付的**过程资产**（如金融理赔流程、政务审批步骤）时，同一颗粒度结构可直接映射。
- **P6 数据契约的不变量写法。** `global_index == from_global_index + frame_index` 这种**强制不变量**，
  配合 `info.json` 锁表版本与 `target_fps` → **我们做交付证据链时可套用同一套路**（版本锁定 + 可机检不变量）。
- **P7 许可红线必须前置检查。** ⚠️ **代码与权重都是 CC BY-NC 4.0** → 德勤商业交付**只能读方法、自研实现**，
  商业授权须单独商务谈判。（对比：VersalScope 是 MIT ✅，但那是仿真基准，不是模型。）
- **P8 口径纪律再添一例。** 公众号把 RTX PRO 6000 说成「消费级显卡」、提速 36.1% vs README 37.0%；
  且**「仅用开源数据」只指预训练**。→ 我们的对外材料引用厂商数字必须**以仓库 README 为准**，且写明「厂商自报 + 自建基准」。
- **P9 极早期项目的风险定价。** ⭐11 stars、org 账号 3 天前创建、14 open issues 里 3 个失败 →
  **当技术参考，不当依赖**；要真依赖，需先谈商业授权 + 锁定 commit + 自建复测。
- **P10 端侧可行性。** 4B ~12 GB VRAM / 9B ~20 GB / 68.9 ms（14.5 Hz）→ **端侧单卡可跑**，
  符合我们「政务/金融本地化、不依赖云端闭源大模型」的叙事（Versal 自己的骨干是开源 Qwen3.5）。

### ❌ 不照搬 / 不成立

- 「闭源大模型不可用 → 我们全开源」的论证**不完全成立**：Versal 批评 Astra 依赖云端，
  但 **Versal 的 Action Expert 与推理引擎（Flash）自研且权重 NC**，只是**骨干**用开源 Qwen3.5。
- CUDA 13.0 / flash-attn 2.8.3 / fla-core 的**版本栈很激进**（2026 年的新版本）→ 政务信创环境要重新选型。
- 「50 步动作块 + 68.9 ms」的延迟优势**依赖 RTX PRO 6000 与自研 Flash 内核**，不是通用部署可达。

---

## 10. 待续

- [ ] 读**技术报告 PDF**（`latentversetech.com/assets/docs/versal_technical_report.pdf`）：
  重点看 **「纯刚性控制信号」的数学定义**、**重采样的距离度量**、**Rot6D 增量在 chunk 内的自洽性证明**、
  **Flow-Matching Action Expert 的训练目标**、**VersalScope 的 rollout 协议与统计口径**。
- [ ] 逐个读 3 个 **Agent-Ready Skills**（data-adapter / posttrain / inference-deploy）→ 对比我们自己的 skill 封装习惯。
- [ ] 查 `data/verse/wrist_calibration.py` 与 `action_sampling_contract.py` 的实现 → **腕部相机标定与动作采样契约**怎么做。
- [ ] 核 **HF 权重页的实际许可与文件清单**（确认是否与仓库一致，是否有商用例外）。
- [ ] 评估 **「零关节通道」对我们现有执行器抽象层的影响** → 是否要调整我们自己的接口字段设计。
- [ ] 查 **commercial licensing** 的现实可得性（潜界初创，⭐11 stars，商业授权成熟度存疑）。

---

## 相关

- 仓库：<https://github.com/LatentVerseTech/Versal>（**CC BY-NC 4.0**）/ <https://github.com/LatentVerseTech/VersalScope>（MIT）
- 权重：<https://huggingface.co/LatentVerseTech> · Blog：<https://latentversetech.com/blog/versal.html>
- 技术报告：<https://latentversetech.com/assets/docs/versal_technical_report.pdf>
- 原文存档：`../公众号文章/2026-12-25 - 仅用开源数据打穿具身预训练，潜界开源Versal，给Agent一双听话的「手」.md`
- 横向关联：[[2026-11-17 - Apple HALO - 感知式人形机器人全身动作]]（三层接口 / 仿真即数据引擎，许可为专有）
- 横向关联：[[2026-10-28 - DeepSeek Harness + DS Bot]]（Capability Seam 三角色 / 配置行打包 / Secret 遮蔽）
- 横向关联：[[2026-11-30 - Datawhale Dive into Embodied AI]]（Sim2Sim 数值门禁 / Sim2Real 上机 SOP，许可同为非商业）
