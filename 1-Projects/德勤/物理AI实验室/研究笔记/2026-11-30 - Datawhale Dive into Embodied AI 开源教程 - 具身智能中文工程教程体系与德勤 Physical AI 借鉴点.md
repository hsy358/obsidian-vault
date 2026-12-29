---
title: Datawhale Dive into Embodied AI 开源教程 —— 中文具身智能工程教程体系与德勤 Physical AI 借鉴点
date: 2026-11-30
type: research-note
subject: github.com/datawhalechina/dive-into-embodied-ai（CC BY-NC-SA 4.0 / Python+Docusaurus / 2026-04-28 建仓）
tags: [具身智能, Embodied-AI, PhysicalAI, sim2real, sim2sim, VLA, ROS2, 强化学习, 人形机器人, MuJoCo, IsaacLab, AMD-ROCm, Datawhale, 德勤项目, 验收闸门, 许可红线]
related_notes:
  - 2026-11-17 - Apple HALO - 感知式人形机器人全身动作（纯仿真数据 + 零样本 sim2real 91%）与德勤 Physical AI 借鉴点.md
  - 2026-11-19 - rust-anything - AI Agent 驱动的渐进式 Rust 重写（录制-对拍-闸门）与德勤执行器验收借鉴.md
  - ../公众号文章/2026-11-30 - 具身智能入门！Datawhale出品从零到部署.md
  - ../../1-Projects/德勤/NemoClaw-Physical-AI/报告/2026-06-26_pptx_NemoClaw Physical AI Consulting Proposal.md
---

# Dive into Embodied AI 分析（2026-11-30）

> **一句话**：Datawhale 出了一套**中文具身智能工程教程**（`dive-into-embodied-ai`），覆盖「导论 → 理论 → 实战 → 在线仿真」四栏；
> 它真正的价值不是算法，而是把 **Sim2Sim 验证 → Sim2Real 上机** 这两段最脏、最容易翻车的工程流程，
> 写成了**带门槛、带自动化脚本、带失败排查清单**的可复用范式 —— 正好补我们 Physical AI 交付里最缺的那一环。
> ⚠️ **许可红线：CC BY-NC-SA 4.0（非商业）**，且仓库根目录**没有 LICENSE 文件** → 不能进商业客户交付物，只能读方法、自研实现。

---

## 0. 事实核实（仓库现状，2026-11-30 抓取）

| 项 | 核实结果 |
|---|---|
| 仓库 | `datawhalechina/dive-into-embodied-ai` ✅ 真实存在，非笔误 |
| 建仓时间 | 2026-04-28（`created_at`）；最后推送 2026-11-29 |
| 热度 | ⭐ **904 stars** / 90 forks（建仓约 7 个月，中文教程里算相当能打；首轮核实 897→904 为同日增长） |
| 许可 | README 徽章写 **CC BY-NC-SA 4.0**（署名-非商业性使用-相同方式共享）；⚠️ **仓库根目录无 `LICENSE` 文件**，GitHub API `license` 字段返回 `null` → **仅 README 声明，非标准许可文件** |
| 语言构成 | Python 5.86 MB（绝对主力）+ JS 0.50 MB + Shell 0.30 MB + TS 0.27 MB；C++ 仅 3.6 KB（基本没有真机 C++ 交付） |
| 站点 | Docusaurus + Tailwind，docs 分 `introduction / foundations / practices / overview` 四段 + 独立的 `simulation/`（浏览器内 MuJoCo WASM） |
| 配套代码 | `codes/foundations/{perception, robotics-and-ros2, world-model}` + `codes/practices/{amd, humanoid, quadruped, vla}` |
| 自动化脚本 | `scripts/check-simulation.mjs`、`check-simulation-models.mjs`、`check-playgrounds.cjs`、`check-i18n.cjs`、`export-pupper-web.py` 等 30+ 个校验脚本 |
| 在线仿真 | 浏览器直接跑，**7 款机器人**：Unitree Go2 / G1 / H1 / H1-2 / Pupper v3 / MicroDuck / Quaddle，支持**实时外力推撞（按 `P`）**抗扰测试；站点统计口径 **7 款机器人 · 29 篇完整实战 · 0 配置上手体验** |

> 💡 公众号原文（动力智造实验室，2026-11-30 10:20 发）只是这个仓库的**推广贴图**，正文很短；
> 真正的信息量在仓库文档本身 —— 下面都是抓 README / docs 目录 / 实战总览得到的。

### 0.1 补充核实（第二轮，补 4 张配图里的信息）

公众号原文是**微信「贴图号」格式**（`appmsg_type=9`），正文主体其实是 **4 张长图**，文字只是一段摘要。
已抓图落盘 `1-Projects/德勤/物理AI实验室/公众号文章/images/2026-11-30_Datawhale具身智能教程_0{1..4}_*.png`，图里比文字多出的信息：

| 配图 | 新增信息 |
|---|---|
| 1 项目主页 | README 首屏的**三步学习法**（① 先建学习地图 → ② 带着问题补理论 → ③ 用实战解决真问题）；语言支持 **中文 / English / Italiano**；合作方 **AMD University Program** |
| 2 在线仿真首页 | 定位语「**让机器人，感知并行动**」「浏览器零配置玩仿真」；**起点分流：算法/AI 转身、硬件/控制转身、AMD/云计算**；统计 **7 款浏览器机器人 · 29 篇完整实战 · 0 配置上手体验**；G1 演示标注 **12-DoF 双足行走 + 0.55 m/s 侧向推撞恢复** |
| 3 四栏目录 | 每栏的「适合什么时候看 / 核心内容 / 入口」三列表；理论基础被显式分成 **大脑（RL·VLA·World-Model）/ 小脑（控制器·运动规划）/ 感官（VLM·定位触觉·标定）/ 工程（仿真·ROS 2·机械结构·CAN & MCU）** 四象限 |
| 4 精选实战九宫格 | 9 个 Demo 的技术要点；⭐ **多出一个正文没提的真机项目：`ReBot-Act`（真实机械臂方块抓取与放置）**；`Quaddle` 端到端导航标注 **10 GB 显存可复现**；`Flamingo` 用 Isaac Lab + PPO + **CaT Control** |

**两个口径提醒**：
- 「29 篇完整实战」是**全站**口径；「机械臂系列 11 个已上线」是**子类**口径 —— 不要混用。
- `docs/foundations/hardware/` 目录**只有一个 `placeholder.md`**（6 KB）→ 硬件章节确实基本空缺，"7 款机器人 / 29 篇实战"的含金量主要在**仿真与教程**，不在硬件工程。

---

## 1. 教程体系：四栏结构（这是它的"课程设计"）

```
🧭 具身导论   introduction/  什么是具身智能 / 发展脉络 / 任务与技能 / 载体形态 / 挑战 / 技术栈 / 就业岗位
📐 理论基础   foundations/
   ├ controllers/          PID → LQR → 轨迹跟踪 → MPC → 阻抗力控 → 集成 → 实践路线图
   ├ rl-for-robotics/     MDP → DP → MC → TD → DQN → PolicyGrad → ActorCritic → PPO → SAC → IL → DDPG/TD3
   ├ vla/                 RT1 → RT2 → OpenX → OpenVLA → ACT(action chunking) → DiffusionPolicy → π0 → π0.5 → π0.6(在线学习) → π0.7 → RTC 实时执行
   ├ world-model/         综述与地图 → DreamerV3 → CARDreamer
   ├ perception/          传感器标定 sim2real / OD 时间戳与状态估计 / 投影 / 在线标定诊断
   ├ simulation/          Isaac Sim → MuJoCo(MJCF) → Gymnasium → PyBullet
   ├ robotics-and-ros2/   12 讲：运动学/变换/FK-IK/ROS2 工程/Topic/Service/Action/Param/Launch/TF/URDF/RSP/MoveIt2
   ├ communication/       CAN 与 MCU
   └ hardware/            ⚠️ 只有 placeholder.md（**硬件章节基本空缺**）
🛠️ 项目实战   practices/  humanoid(9) · quadruped(6) · robot-arm(11) · vla(3) · mobile-manipulation(3) · amd
🎮 在线仿真   simulation/  浏览器 MuJoCo WASM，零配置
```

**教学法值得抄**：明确写「不必等理论学完再动手」——先玩在线仿真建立手感，再带问题查理论，最后做项目实战闭环。这跟我们给客户做**能力建设型交付**（不是只交一个系统，还交一套让客户自己能跑起来的方法论）完全同构。

---

## 2. ⭐ 最值得抄的三块工程方法

### 2.1 Sim2Sim 验证范式：把"跨引擎跑偏"变成可自动化的验收关

它的核心论断很硬：**90% 的 Sim2Sim 失败不是策略泛化差，而是"契约对齐错误"**。因此它给的不是建议，而是**六类掉点根因 + 排查顺序 + 数值门禁**：

| # | 掉点根因 | 关键手法 |
|---|---|---|
| ① | **关节与执行器顺序错位**（头号杀手） | 训练框架按 BFS 树排（Go2 训练用 `FL/FR/RL/RR`），官方 SDK 可能是 `FR/FL/RR/RL` → **绝不靠数组下标，一律按关节名建 `policy_idx ↔ sim_joint_id ↔ actuator_id` 显式映射表** |
| ② | 观测归一化 / 缩放 / 坐标系符号 | 四元数序 MuJoCo `[w,x,y,z]` vs ROS `[x,y,z,w]`；`qvel[3:6]` 是**机身局部系**；重力投影静止时应为 `[0,0,-1]`；`VecNormalize` 的均值方差**必须烘焙进 ONNX 图**（Sub/Div 节点），否则部署端漏做或重复做 |
| ③ | **数值合同验证** | 固定观测批量对比"训练框架推理"vs"部署运行时 ONNX"，**最大逐元素误差必须 < 1e-5**，超阈值直接 assert 失败（仓库在 `unitree_rl_mjx.export.install` 与 `export-pupper-web.py` 强制执行） |
| ④ | 控制周期 / Decimation / 底层 PD 路径 | `dt=0.002, decimation=10 → 50Hz` 严格对齐；区分 `<position>` 伺服 与 `<motor>`+外部 PD 力矩环，`kp/kd/default_angles/action_scale` 必须完全一致 |
| ⑤ | 物理模型与接触求解差异 | **实测数据（Go2 MJX → 官方 `unitree_mujoco`）**：去除前 2 秒瞬态后，`vx=1.0` 从 0.93 → **0.85**（迁移良好）；但横移 `vy=0.4` 从 0.30 → **0.18**、原地转 `wz=0.8` 从 0.81 → **0.41** —— **旋转几乎掉一半**。根因：官方场景全碰撞网格 + 求解器迭代不同 + 1kHz PD 与训练端航向伺服语义不一致 |
| ⑥ | 初始状态与重置逻辑 | 重置不只清 `qpos/qvel`，还要清 **历史动作缓冲 `last_action`、步态相位计数器、LSTM 隐状态 `(h,c)`**，并先 `mj_forward` 再构造首帧观测 |

**它还把验收脚本化了**（`scripts/check-simulation.mjs` / `check-simulation-models.mjs`）：一份合格的 Sim2Sim 验收**不应只看一段视频**，至少覆盖 5 组指令（直行 / 停稳 / 转向 / 侧移 / 急停）的稳定推进与跟踪误差阈值。

> 🎯 **对我们的直接价值**：这正好是 HALO 笔记里 B6「评估口径模板」的**可执行版本** —— HALO 讲了怎么诚实分层报数，这份讲了怎么让报数**自动化、可回归**。且 ⑥（清 LSTM 隐状态）这种"只有真跑过才会知道的坑"，属于**付费经验**，我们自己踩一遍要一周。

### 2.2 Sim2Real 上机 SOP：五阶段安全流程（严禁跳步）

| 阶段 | 动作 | 判据 |
|---|---|---|
| 1 **离线回放** | 真机录的 `rosbag`/CSV 喂给部署端程序 | 观测量级/符号与仿真分布一致，无 NaN/Inf/跳变 |
| 2 **悬空干跑** | 机器人吊离地面，人手远离，物理急停就位 | 12 关节缓慢平滑回标称站姿（无反向猛甩）；极小前向指令下四腿相位交替与仿真一致、无高频抖动 |
| 3 **保护绳零速站立** | 松弛保护绳 + 平地 `FixStand` → `[0,0,0]` | 观察 ≥30s：无持续高频震荡、电机温度电流无异常飙升、无单向漂移 |
| 4 **低速闭环** | 最大指令临时限幅到标称 **30%–50%** | 直行/停稳/小幅转向/侧移；急停能在 1 帧内把关节切回阻尼（`kd>0, kp=0`） |
| 5 **渐进放开 + 抗扰** | 恢复全速，换地面（胶垫/木地板/短绒地毯）+ 轻推机身 | 记录命令速度/估计速度/关节电流/峰值温度/推理耗时，作为下一轮域随机化依据 |

配套还有 **Sim2Real Gap 五大来源表**（执行器动力学 / 通信推理延迟 10–35ms / 质量与质心偏移 / IMU 与编码器误差 / 地面接触摩擦，含训练期与部署期对策），以及**真机三层解耦部署架构**：

```
硬件接口(DDS/CAN) 500–1000Hz  →  状态整理 + 安全监控（零位偏置/限幅/倾覆保护/E-Stop）  ⇄  策略推理线程 50Hz（ONNX/TensorRT，推理 <2ms）
FSM 至少四态：Passive(阻尼) → FixStand(PD 起立) → Velocity(RL 接管) → E-Stop(急停软切阻尼)
```

> 🎯 **对我们的直接价值**：**这套五阶段流程可以近乎原样搬进 Physical AI 实施排期与验收标准**。客户最怕的正是"你们说能上真机，出事了谁负责"—— 有了这套分阶段带判据的流程，交付风险就可控、可报价、可写进合同附件。

### 2.3 工程纪律：AMD 专区 + 硬件门槛被算清楚了

- **同一份代码双栈跑**：MuJoCo MJX/JAX 移植宇树官方 `unitree_rl_mjlab`，**同一份代码在 AMD ROCm 与 NVIDIA CUDA 上训练 Go2 速度策略**，导出 ONNX 直通**未改动的官方 `unitree_mujoco` + C++ 控制器**完成 Sim2Sim 闭环。
- **硬件门槛给得诚实**：Go2 MJX **单卡 8GB 显存**可训、**9.8 亿步**训练；ACT 双臂在 R9700 上 BF16 训练 + 断点续训 + 20 回合闭环评测；MicroDuck 需**从源码编译 ROCm Warp / MuJoCo Warp**，并修掉动态 broadphase 缓存问题 + 做 API 兼容回归。
- **在线仿真 = 交付前的一致性锚点**：策略导出到浏览器 WASM（`export-pupper-web.py`，含 **256 组参考对齐**），这样客户/学员不开显卡也能复现同一策略。

---

## 3. 项目实战矩阵（选型时按交付诉求查）

| 方向 | 项目数 | 代表项目 | 技术主线 |
|---|---|---|---|
| **人形** | 9 | Unitree G1 人形运控 / Flamingo 两轮足 Isaac Lab / MicroDuck RL | G1：`unitree_rl_gym` + 16 项奖励拆解 + 10,000 轮 PPO 曲线 + 0.2–0.8 m/s 多速度 MuJoCo Sim2Sim + 浏览器**无状态 LSTM** ONNX 部署 + AMP / Get-Up / GR00T WBC 进阶；Flamingo：8-DoF 轮足**欠驱动平衡**、4096 环境并行 PPO vs **约束式 RL（CaT）**、ONNX 归一化融合导出、MuJoCo 零样本抗扰压测；MicroDuck：`mjlab` + MuJoCo Warp 训 **18 个动作模式**，另有 **12 步课程**（跑→跳→越墙→前滚翻→起身）含**奖励防套利**设计 |
| **四足** | 6 | CS123 从零到一 / Go2 MJX / Quaddle / Sim2Sim / Sim2Real | CS123 是 8 章连载（执行器→运动学→建模→步态→策略训练→感知闭环→LLM 指令控制→视觉追球） |
| **机械臂** | 11 | LeRobot 讲义 + SO-101 真机 + MuJoCo pick-place + DDPG 三件套 + ROS2/MoveIt2 | SO-101 真机：硬件连通 / 安全测试 / 动作回放；**LeRobot 中文课程讲义已整理 Unit 0–2** |
| **VLA** | 3 | ACT / Quaddle SmolVLA / π0.5+RECAP | ACT（ALOHA 双臂交接）、SmolVLA 微调 + **CPG 低层运控 + temporal ensembling + 任务分解**、π0.5+RECAP 在 **LIBERO** 复现（价值模型/优势标注/ACP） |
| **移动操作** | 3 | SLAM+Nav2 / 视觉语言导航 VLN / 底盘+机械臂协同 | |
| **AMD** | 5+ | AUP Learning Cloud / Go2 MJX / MicroDuck RL / ACT / Pupper | 云端算力用 **Ryzen AI APU + JupyterHub + Code Server + ROCm**，浏览器内完成课程练习与小规模实验 |

**几个值得注意的细节**：
- **G1 的"无状态 LSTM"浏览器部署** —— 解决 RNN 策略在 ONNX/WASM 里状态难管理的老问题，正好呼应 HALO 笔记里的「**生成式计划 + 实时执行**」接缝问题。
- **π0.6 在线学习**、**RTC 实时执行**、**CARDreamer**（世界模型做右转）—— 前沿算法都留了中文实现，不只是综述。
- ⚠️ **hardware 章节只有 placeholder**，**C++ 代码仅 3.6 KB** → 它是**教程与仿真栈**，不是可直接上车的生产代码。真机部分（SO-101 / Pupper）也是教学向。

---

## 4. 对德勤 / NemoClaw Physical AI 的借鉴点

> 前提不变（2026-06-29 决策）：**Hermes Agent v0.14 是德勤 Agent 框架唯一选择**；开源项目只作技术借鉴，不做产品二选一。
> 编号续 HALO 笔记的 B 系列 → 本篇用 **C 系列**，避免语义混淆。

| # | 借鉴点 | 落点 | 价值 |
|---|---|---|---|
| **C1** | **Sim2Sim 数值合同门禁（max_diff < 1e-5）+ 关节名映射表 + LSTM 状态清零** | 物理执行器抽象层的**部署等价性验收**（接 rust-anything 的"录制-对拍-闸门"、LobeHub Acceptance 的 observable checks，三者合并成内核下限第 9 条） | 我们现在缺的正是"换执行器/换仿真器后行为等价"机器判定；**1e-5 数值门禁 + 显式 ID 映射**是最小可实现版本 |
| **C2** | **Sim2Sim 验收脚本化（5 组指令 + 阈值，不看视频看数字）** | Physical AI 交付的**回归测试套件** | 把"能跑"变成"每次都跑"，可直接进 CI |
| **C3** | **Sim2Real 五阶段安全上机 SOP（带判据、严禁跳步）** | 实施排期 + 合同附件 + 风险条款 | 客户最怕真机出事；有了分阶段判据，风险可报价、可追责 |
| **C4** | **真机三层解耦部署架构 + 四态 FSM** | Physical AI 边缘部署拓扑（边缘主机 + 本体算力） | 与 HALO B3 分层部署同构，但**多了安全层与急停态**的工程细节 —— 政务/金融客户必问 |
| **C5** | **诚实报数模板（旋转掉一半：wz 0.81→0.41）** | 方案评估章节 + ROI 章节 | 客户信不信，全看敢不敢写"哪里会掉"；**敢写掉点的方案，比只报 91% 的方案可信度高一个量级** |
| **C6** | **中文教程体例（导论/理论/实战/仿真 + 带问题查理论）** | 客户**能力建设型交付物**（培训 + 练习 + 验收脚本） | 咨询交付真正的差异化常常在"客户团队能不能自己继续跑" |
| **C7** | **在线仿真当"零门槛演示/预演"** | 售前 POC + 投标演示 + 提案 v2 附录 | 浏览器内 7 款机器人 + 抗扰测试 = 不用买机器就能让客户"上手摸一下" |
| **C8** | **硬件门槛与成本口径（单卡 8GB / 9.8 亿步 / ROCm 双栈）** | 报价与排期估算 | 帮客户判断"买 NVIDIA 还是 AMD"；**同一份代码双栈**对信创/国产化场景是好卖点 |
| **C9** | **⚠️ 许可红线** | 组件清单 / 合规审查 | **CC BY-NC-SA 4.0 = 非商业**，德勤是商业交付 → **不得拷贝代码/文档进客户交付物**；仓库根目录**无 LICENSE 文件**，连"以 CC BY-NC-SA 授权"都不算严谨授权 → 口径只能写「**公开教程，方法可借鉴，实现需自研**」 |

**可选深挖方向**：
- 抄 **G1 的"无状态 LSTM"导出**（16 项奖励 + 10000 轮 PPO 曲线 + 浏览器 ONNX 部署）→ 这是"**RL 策略怎么变成可交付制品**"的完整样板，HALO 只到"训练策略"没讲交付形态；
- 抄 **Flamingo 的 CaT（约束式 RL）** → 物理约束（不能倒、不能超力矩）用 RL 的 Lagrangian/约束建模表达，比手写 reward 惩罚项更稳；
- 抄 **MicroDuck 12 步课程 + 奖励防套利** → 长链任务课程设计，正好呼应 HALO B7「排期要按人写任务的速度算」；
- 抄 **π0.6 在线学习 / RTC 实时执行 / CARDreamer** → VLA 侧的"在线自适应"与"生成式计划的实时落地"，跟我们 DSH/Apple HALO 两篇里反复出现的"生成式计划 + 实时执行接缝"是同一命题。

---

## 5. 与已有笔记的关系（避免重复劳动）

| 笔记 | 覆盖了什么 | 这篇补了什么 |
|---|---|---|
| **Apple HALO**（2026-11-17） | 上游前沿：纯仿真数据合成 + 三层机载栈 + 91% 单任务 | **中游工程**：怎么把一个策略从仿真搬到真机并**证明它等价、安全、可回归** |
| **rust-anything**（2026-11-19） | 代码迁移的"录制—对拍—闸门" | 同一范式在**物理世界**的对应物（数值合同门禁 + 关节映射 + 状态清零） |
| **LobeHub × DSH**（2026-11-22） | 组织级 Agent 的验收范式 | 补齐**物理层**的验收（此前三篇都在软件层） |
| **DeepSeek Harness**（2026-10-28） | 可插拔执行器抽象层 | **执行器抽象层要在物理世界跑**，需要 C1/C4 这样的"物理等价性 + 安全态"定义 |

---

## 6. 引用与口径备忘

- 仓库：`https://github.com/datawhalechina/dive-into-embodied-ai`（⭐897 / fork 89，2026-11-30 抓取）
- 在线教程：`https://datawhalechina.github.io/dive-into-embodied-ai/`（推荐网页版：全文搜索 + 交互演示 + 一键复制 Markdown）
- 在线仿真：`https://datawhalechina.github.io/dive-into-embodied-ai/simulation`（7 款机器人，`P` 键外力推撞）
- 许可：README 徽章 **CC BY-NC-SA 4.0**，**根目录无 LICENSE 文件**，GitHub API 判定 `license: null`
- 公众号原文：`https://mp.weixin.qq.com/s/XYbZX8DbQ0dg9_XsW34Kbw`（动力智造实验室，2026-11-30 10:20）
- 一句话对外表述建议：「Datawhale 开源了一套中文具身智能工程教程（⭐900+，CC BY-NC-SA，**非商用**），最有价值的不是算法而是 **Sim2Sim 数值门禁 + Sim2Real 五阶段上机 SOP** 这两套工程流程 —— 方法可借鉴，代码不可直接用于商业交付。」
