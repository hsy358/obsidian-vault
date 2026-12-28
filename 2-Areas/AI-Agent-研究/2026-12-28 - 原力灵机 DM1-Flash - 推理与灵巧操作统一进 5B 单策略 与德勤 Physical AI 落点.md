---
title: 原力灵机 DM1-Flash —— 把「想什么」和「怎么动」塞进同一个 5B 策略：视觉记忆 + 结构化 CoT + 统一 TCP 坐标系 + 256 段动作分块，与德勤 Physical AI 落点
date: 2026-12-28
type: research-note
subject: dexmal/opendm（Apache-2.0，★2591，2026-07-06 建仓）/ Dexmal/DM1-Flash（HF + ModelScope，Apache-2.0，21.6 GB）/ Dexinf 推理框架（Rust + CUDA，**源码未公开**）/ Qwen3.5-4B 主干 + 0.8B Action Expert / 技术报告 DM1-Flash: Towards Dexterous Intelligence（20.6 MB PDF，**无 arXiv 编号**）
tags:
  - 德勤项目
  - Physical-AI
  - 具身智能
  - VLA
  - 统一动作表示
  - 视觉记忆
  - 思维链
  - 流匹配
  - 投机解码
  - 评测协议
  - 口径纪律
status: 已核验（GitHub API 逐 commit 读取 opendm README.zh-CN.md 全文 + config.json + commit 时间线 + ModelScope API（license/文件清单）+ 官方技术博客 dexmal.com/blog/dm1-flash 全文 + 技术报告 PDF 全文 97,787 字符 pdftotext + RoboChallenge 公开榜单交叉核对；**未实测模型**）
related_notes:
  - 2026-12-15 - Google Antigravity Robotics Plugin - 具身 Agent 的技能化封装与德勤 Physical AI 落点.md
  - 2026-11-30 - Robot Harnesses 29 项盘点 - 具身智能 Harness 格局与德勤执行器抽象层借鉴.md
  - 2026-11-17 - Apple HALO - 感知式人形机器人全身动作（纯仿真数据 + 零样本 sim2real 91%）与德勤 Physical AI 借鉴点.md
  - 2026-11-30 - Datawhale Dive into Embodied AI 开源教程 - 具身智能中文工程教程体系与德勤 Physical AI 借鉴点.md
source: 公众号《机器人如何做到既会思考，又能灵巧操作？原力灵机推出新一代具身智能模型 DM1-Flash》（何大人转述，2026-12-28）→ 官方一手：https://github.com/dexmal/opendm · https://www.dexmal.com/blog/dm1-flash · https://dexmal.github.io/opendm/paper/DM1-Flash-Towards-Dexterous-Intelligence.pdf · https://huggingface.co/Dexmal/DM1-Flash · https://www.modelscope.cn/models/Dexmal/DM1-Flash
---

# 原力灵机 DM1-Flash —— 5B 单策略里的「脑子 + 肌肉」

> 公众号这段话讲的是 2026-12-28 刚发布（原力灵机官方新闻同步见钛媒体/界面新闻）的新模型 **DM1-Flash**。我把官方一手材料全部拉下来核了一遍，结论是：**模型是真的、指标口径要改、但公众号里有一个关键词被拔高了。**
>
> 最值钱的技术点不是「50 亿参数」，是三个可以直接抄进我们物理执行器抽象层的东西：**统一 TCP 坐标系**（跨机型零样本迁移的地基）、**视觉记忆 + 结构化 CoT 的联合监督**（让机器人能「发现自己抓空了」）、**Thinking / Non-Thinking 双模式**（同一个模型同时当慢速规划器和快速执行器）。

---

## 0. TL;DR（12 条）

1. **⭐ 是真的，且今天开源**：`dexmal/opendm` 仓库 **2026-12-27 13:15** commit `26146bd` = "feat: launch DM1-Flash model and Dexinf inference guide"，**2026-12-28 03:44** 又补了 ModelScope 链接与技术报告徽章。权重在 HF `Dexmal/DM1-Flash` + ModelScope `Dexmal/DM1-Flash`，**均为 Apache-2.0**，`model.safetensors` **21.6 GB**。仓库许可 **Apache-2.0**（★2591 / fork 162，2026-07-06 建仓）。
2. **⭐ 模型本体 = Qwen3.5-4B 主干 + 0.8B Action Expert = 5B**。ModelScope 模型卡明写 `base_model: Qwen/Qwen3.5-4B`；`config.json` 里 `architectures: DM05Qwen35ForCausalLM`、`model_type: qwen3_5_text`、主干 32K 上下文 + **混合线性注意力层**（`linear_num_key_heads:16` / `linear_num_value_heads:32` / `linear_conv_kernel_dim:4`）。**不是从零预训练**，是在开源 VLM 上做具身化训练 —— 这一点公众号没说，汇报时必须讲清楚。
3. **⭐⭐ "Always-On" 不是官方术语，是公众号加的**。我 grep 了官方技术报告全文（97,787 字符）：**"always-on" 只出现 1 次，且在 Discussion 章的展望句**里（"At deployment, an always-on robot must balance the computational demands of reasoning and dexterous control against its power and compute budgets"）。**官方从未把它当作模型特性名**。官方真正对应的是四件具体的事：视觉记忆（多相机历史帧）、结构化 CoT、1,564 项仿真任务在线训练、**DexLoop 异步边云后训练**（arXiv 2612.29272，另篇）。→ **口径必须改**：不能说「凭借 Always-On 能力」。
4. **⭐⭐ 自建基准 vs 公开基准，结论相反**：自建的 **178 项真机任务上 62.92%（336/534）**，号称是 DM0.5 的 2.6 倍；但换到公开的 **RoboChallenge Zero（8 项）只有 35.00%，在 12 个模型里排第 7**，被 GPT-6.3 Astra（70%）甩开 35 个点。**两个数字都是真的，但只有第二个能被别人复现。**
5. **⭐⭐⭐ 用时对比有协议不对等，别当"快 16 倍"讲**：官方报告明写评测协议差异 —— **Skydive 的超时规则是 15 分钟或连续 10 分钟无进展**；**GPT-6.3 Astra 是 30 分钟**。DM1-Flash 平均 64.25s、Skydive 264.71s、Astra 1028.37s。→ 对外表述必须写「**自报值 + 口径条件**」三件套，不能说「比 Astra 快 16 倍」。
6. **⭐⭐ Thinking / Non-Thinking 消融是这份报告最诚实的一块**：同一批 178 任务、**两种模式各 534 次试验**，Non-Thinking **54.87%** → Thinking **62.92%（+8.05pp）**，增益覆盖 18 类动作中的 12 类、17 类泛化条件中的 15 类。最大增益 push +25.4pp / pour +22.2pp / hang +16.7pp / 双臂交接 +14.3pp / press +14.3pp。**但 spreading / wiping / pulling 三类在 Thinking 模式下反而更差**（这三类需要持续跟踪物体状态变化）—— 官方没有藏这一点，我们抄这段消融方法论。
7. **⭐⭐⭐ 统一 TCP 坐标系 = 最值得整段搬走的一条**：给每个夹爪定义 **TCP 坐标系，原点设在两指尖之间，+X 轴永远指向"夹爪接近目标"的方向**；模型预测**相对平移/旋转 + 夹爪开度变化**。结果：同一个模型在 **8 种构型**上零样本平均完成度 **70.57%**（DOS W1 92.83% / Franka 84.58% / YAM 77.85% / ALOHA 71.94% / Dual ARX5 66.82% / Dual PiperX 62.68% / SO-101 58.40% / SO-101+NexArm 49.49%）。**异构双臂（SO-101 左臂 + NexArm 右臂）零样本也有 49.49%**。→ 这套「末端坐标系规范化」正是我们「每个组件独立可部署 + 跨本体复用」缺的那块地基。
8. **⭐⭐ 推理加速的三个工程手法可直接复用**：① **用前 6 次决策的推理链做投机解码**（Thinking 模式下 token-by-token 自回归占单次调用延迟的 **88.2%**，加速 **1.09×–1.68×**，312 次稳态回放中生成 token 与预测动作 **bit-for-bit 一致**）；② **跨决策复用视觉特征**（Non-Thinking、4×RTX 4090，26 次稳态回放中 24 次命中复用 = **92.3%**，降延迟约 **8.0%**）；③ **8×H100 张量并行 + NVSwitch multicast + 权重流式读**，中位延迟 Thinking **−40.4%** / Non-Thinking **−47.2%**，输出与基线一致。→ 这套「**推理链可复用性**」的做法，对我们做**长程任务的低延迟闭环**极有参考价值。
9. **⭐ 部署门槛（比想象中低）**：官方 Quick Start = **单张 RTX 4090（24 GB）可跑**（H100 80GB / RTX PRO 6000 Blackwell 验证过 GPU 自动识别），需 **约 21 GiB 宿主内存** + **20.2 GiB 磁盘**，Docker 跑 `dexmal/dexinf:runtime-0.1.0`，CUDA 12.8 驱动。输出 **30 Hz、一次 50 步动作分块**（`chunk_size: 50`，`action_dim: 64`），flow matching **固定 10 步扩散**。
10. **⚠️ Dexinf 源码没公开**：README 与模型卡都写「配套的**开源**推理框架 Dexinf」并给出 `https://github.com/dexmal/dexinf`，但 **该仓库 API 返回 404，全站搜索无同名仓库**（`DexINF/dexinf.github.io` 是另一家）。**目前只发 Docker 镜像，不发源码。**→ 引用时只能写「**Docker 镜像已发布，源码未开源**」，不能写「已开源推理框架」。
11. **⚠️ 技术报告没有 arXiv 编号**：`arxiv.org` 全库检索 "DM1-Flash" **零命中**；报告只挂在 GitHub Pages（20.6 MB PDF）与仓库 `docs/paper/`。作者署名 **Dexmal Team**（30 人，字母序）。→ 引用写「Dexmal Team, *DM1-Flash: Towards Dexterous Intelligence*, Technical Report, 2026」，**不要编 arXiv 号**。
12. **⚠️ 报告没有 Limitations 章节、没有 Safety 章节**：全文 grep `safety` / `guard` / `emergency stop` **零命中**，也没有失败案例分析章节。对一家要进金融/政务交付的公司来说，**这是我们必须自己补的空白**（对照 Antigravity 那篇的 `robot_safety_policy.md` 基线）。

---

## 1. 事实卡（2026-12-28 实测）

| 项 | 值 |
|---|---|
| 模型 | **DM1-Flash**，5B（4B VLM 主干 + 0.8B Action Expert） |
| 主干底座 | **`Qwen/Qwen3.5-4B`**（ModelScope 模型卡 `base_model` 字段；`config.json` `architectures: DM05Qwen35ForCausalLM`） |
| 动作专家 | 8 层 / hidden 2048 / intermediate 8192 / **混合线性注意力**；条件流匹配，`chunk_size: 50`、`action_dim: 64`、`fm_time_sampling: shifted_uniform`、`fm_time_shift: 5.0`、`fm_time_weighting: vpp2` |
| 损失 | `cot_loss_weight: 1.0` + `ar_loss_weight: 1.0` + `L_CFM`；**stop-gradient**（Knowledge Insulation，Driess et al.）→ 动作损失不回传主干 |
| 训练数据 | **> 100 万小时**具身数据 + 大规模多模态语料；在线训练用 **1,564 项**仿真任务（MuJoCo + Isaac Sim） |
| 权重 | `model.safetensors` **21.6 GB**（单文件）；HF `Dexmal/DM1-Flash` + ModelScope `Dexmal/DM1-Flash` |
| 许可 | 权重 **Apache-2.0**（ModelScope API `license: apache-2.0`；模型卡 `license: apache-2.0`）；代码仓 `dexmal/opendm` **Apache-2.0** |
| 推理框架 | **Dexinf**（Rust + CUDA，统一 HTTP 接口）；**源码未公开**，仅 Docker `dexmal/dexinf:runtime-0.1.0` |
| 部署门槛 | Linux x86-64 + Docker + NVIDIA Container Toolkit + CUDA 12.8 驱动；**RTX 4090 24 GB 可跑**；~21 GiB 宿主内存 + 20.2 GiB 磁盘 |
| 输出 | **30 Hz，50 步动作分块**，flow matching **10 步**；支持 `output = tcp / joint / eef`（`joint` 走服务端 IK） |
| 记忆 | 会话内保留历史观测，运行时**最多取 16 个历史时刻**、相邻间隔 **1 秒**；`memory_enabled` / `reset_memory` / `session_id` + `current_action_step` |
| 支持机型 | **9 个 `robot_type`**：`dosw1` / `aloha` / `yam` / `arx5` / `piperx`（head+左腕+右腕，joint 14 维）、`so101_nexarm`（12 维）、`nexarm`（左/右/顶/腕，6 维）、`franka`（cam1+cam2+腕，8 维）、`so101`（顶+腕，6 维） |
| 论文 | *DM1-Flash: Towards Dexterous Intelligence*，Dexmal Team，Technical Report，**无 arXiv 编号** |
| 时间线 | 2026-12-27 13:15 开源 commit → 2026-12-28 03:44 补链接 → 2026-12-28 官方发布 + 媒体通稿 |

---

## 2. 架构解剖：为什么「统一」才是重点

### 2.1 一次决策的数据流

```
多相机历史帧 + 当前帧 ──┐
                        ├─→ 4B VLM 主干（Qwen3.5-4B 底座）
指令文本 ───────────────┘        │
                                 ├─→ Thinking（显式推理链）
                                 ├─→ Answer（行动计划）
                                 └─→ 多层级表征 ──→ 0.8B Action Expert
                                                        ↓ 条件流匹配（10 步）
                                              50 步动作分块 → 30 Hz 执行
```

**关键设计（报告 §4.2）**：

- **视觉记忆 O** = 多相机同步采集的历史观测 + 当前观测。Action Expert 的条件输入 `C̃_ϕ = sg[C_ϕ(O, ℓ, r)]` **只编码视觉记忆、指令和 CoT**。
- **stop-gradient**：动作损失**不更新主干**，主干只被语言建模损失（CoT 标注）训练 → 主干保持通用推理能力不被动作数据带偏（这就是 Knowledge Insulation 的用法）。
- **联合监督**：每条样本按可用监督，走 `L_LM`、`L_CFM` 或两者同时（Eq. 6）。

### 2.2 训练三段（预训练 → 仿真在线 → 后训练）

| 阶段 | 做法 | 关键数字 |
|---|---|---|
| **Stage 1 预训练** | 机器人多源数据 + 多模态语料联合训练；主干自回归学 CoT，动作专家学条件流匹配 | > 100 万小时具身数据 |
| **Stage 2 仿真在线训练** | 自建 **1,564** 项 MuJoCo + Isaac Sim 操作任务；rollout 中**专家策略监控物体位姿与接触状态**，机器人卡住或偏离目标时**专家接管**，从成功 rollout 里**提取专家的纠正动作**存入 replay buffer，与 Stage-1 离线数据按权重 α 混合 | 1,564 任务；在线损失 `L_sim = α·E_B + (1−α)·E_Doff` |
| **Stage 3 后训练** | 用 **DexLoop**（arXiv 2612.29272）异步边云后训练：机器人执行与云端训练**解耦**，1–16 台真机并发，人在环纠正 | DM0.5 后训策略：RoboChallenge Table30 V2 10 任务 **95.0%**、16 任务 **93.1%**（每任务 20 次 rollout）；后训周转 **3.9–8.3×** 提速，操作员采集时间 **−2×** |

### 2.3 训练工程（可直接抄的两条）

1. **GPU 间负载均衡**：不等分样本数，而是按 **token 数 / 图像 patch 数 / 各数据源解码时间** 动态分配 → 离线仿真中 **token 数不均衡 48.7% → 6.1%**，**image patch 不均衡 54.0% → 6.6%**。
2. **序列打包 + 边界重置**：打包避免 padding；**每个样本边界重置 recurrent state 与 causal convolution history**，并把 full attention 限制在样本内 → 防止跨样本泄漏。> ⚠️ 这条与 Datawhale 那篇笔记里「重置要清 LSTM 隐状态 (h,c)」的结论一致，可交叉印证。

---

## 3. 推理基础设施：三个加速手法（最工程、最可抄的一段）

| 手法 | 做法 | 数字 |
|---|---|---|
| **投机解码（用推理链自己当草稿）** | 在**最近最多 6 次决策**的推理链里找与当前推理链末尾匹配的 token 段，用其后继 token 作草稿；主干并行验证，**保留最长匹配前缀**，首次不匹配处换回主干预测并丢弃剩余草稿；**在单个 CUDA Graph 里同步更新 KV cache + recurrent state + conv history** | Thinking 模式下 token-by-token 自回归占单次调用延迟 **88.2%**；加速 **1.09×–1.68×**；**312 次稳态回放，生成 token 与预测动作 bit-for-bit 一致** |
| **视觉特征跨决策复用** | 同一帧出现在相邻观测窗口时复用已编码特征，不再重编码 | Non-Thinking、**4×RTX 4090**：26 次稳态回放中 **24 次命中（92.3%）**；配合并行 resize 与批量写，**降延迟约 8.0%** |
| **多 GPU 推理** | 分片通信降低同步开销；Thinking 模式用 **NVSwitch 硬件组播 + 权重流式读** | **8×H100**：中位单次调用延迟 Thinking **−40.4%** / Non-Thinking **−47.2%**；输出与各自基线一致 |

**双模式定义（报告 §5.2）**：
- **Thinking 模式**：主干先生成推理链 + 行动计划，Action Expert 用二者预测动作。
- **Non-Thinking 模式**：主干跳过 CoT，Action Expert 直接从视觉观测与指令的上下文表征预测动作。
- 两种模式下 Action Expert **在整个流匹配过程中复用主干的 KV cache**；机器人执行前几步动作后，用新观测做下一次决策。

---

## 4. 评测结果全表（全部为官方自报值）

### 4.1 自建真机基准（178 项任务 · 3 种初始布局 = 534 次试验/模型）

任务集**独立于训练数据设计**，未用这些任务的轨迹训练，全部零样本（无任务专属示范、无微调）。
**18 类动作**（grasp / place / press / stack / wipe / **bimanual handover**…）+ **17 类泛化条件**（物体属性、空间关系、指令约束、跨步状态跟踪）。

| 模型 | 成功率 ↑ | 平均完成度 ↑ | 成功用时 (s) ↓ |
|---|---:|---:|---:|
| DM0（2026-02） | 12.01% | — | — |
| DM0.5-0822 | 28.84% | — | — |
| DM0.5-1009 | 44.94% | — | — |
| **Skydive**（OpenAI） | 34.27% | 57.51% | 264.71 |
| **GPT-6.3 Astra** | 74.16% | 90.29% | 1,028.37 |
| **DM1-Flash** | **62.92%**（336/534） | **83.15%** | **64.25** |

⚠️ **协议不对等**（报告 §评测协议原文）：Skydive **超时 = 15 分钟或连续 10 分钟无进展**（取先到者）；GPT-6.3 Astra **超时 = 30 分钟**。用时差不可直接解读为"快 16 倍"。

### 4.2 Thinking vs Non-Thinking 消融（同 178 任务，各 534 次试验）

| 模式 | 成功率 |
|---|---:|
| Non-Thinking | 54.87% |
| **Thinking** | **62.92%（+8.05pp）** |

- 覆盖 **18 类动作中的 12 类**、**17 类泛化条件中的 15 类**
- 最大增益：**push +25.4pp**、**pour +22.2pp**、**hang +16.7pp**、**双臂交接 +14.3pp**、**press +14.3pp**
- 泛化条件最大增益：**按状态识别目标 55.6% → 80.6%（+25.0pp）**、**按相对大小选择 52.8% → 75.0%（+22.2pp）**、**排除类 +20.0pp**、**跨步记忆 +20.0pp**
- ⚠️ **反向项**（官方主动披露）：**spreading / wiping / pulling 在 Thinking 模式下成功率下降** —— 这三类需要持续跟踪物体状态变化并连续调整

### 4.3 公开基准（README 表格，零样本 vs 各基准微调策略）

| 基准 | DM1-Flash | 对照 |
|---|---|---|
| **RoboChallenge Zero**（8 项真机） | 35.00%，166.13 s —— **12 个模型中第 7** | GPT-6.3 Astra 70.00% / Gemini 4 Neon 62.50% / Claude Opus 5.6 55.00% / GPT-6.2 Astra 55.00% / GPT-6 Astra 50.00% / Claude Fable 5.2 50.00% |
| **RoboDojo-Sim**（42 项仿真） | 零样本 **44.41** / 成功率 **35.03%** | Claude Fable 5.2 零样本 64.90；Claude Opus 5.5 零样本 39.40；GPT-6 Astra 零样本 28.97；**PhysBrain-1.5-VLA-3B 基准微调 50.47**；DM0.5 基准微调 24.90；π0.5 基准微调 11.41 |
| **LIBERO-PRO**（40 任务 × 5 扰动 = 10,000 回合） | 零样本 **75.14%** | RageVLA n1 基准微调 73.00% / GeoMerge-OPD 67.30% / AT-RoPE 59.40% / PreWAM 58.70% / SafeRobo CPT 57.11% / OpenWAM-α 55.71% / Faster-WAM 54.50% / π0.5 53.20% |
| **RoboLab**（120 项） | 零样本 **61.25%** | TG-WGI-RSI 61.00% / FLUX-mimic-x 54.60% / Lakeside 51.00% / Cosmos3-Nano-Policy 36.80% / π0.5 28.00% / DreamZero 25.70% / π0-FAST 15.50% / GR00T N1.6 7.20% |
| **LocoManiLab**（SFT，Unitree G1 移动操作） | **策略泛化 50.26%** / **域随机化 80.57%** | XR-1 47.90% / 69.00%；DM0.5 42.70% / 70.20%；π0.5 36.50% / 60.50%（报告：234 任务总体 50.3%，+2.4pp；最高随机化等级 71.3% vs DM0.5 62.8%） |

### 4.4 13 项视觉语言基准（零样本，等权平均）

| 维度 | **DM1-Flash (5B)** | PhysBrain 1.5 (8B) | Hy-E-VLM-1.0 (30B-A3B) | Claude Fable 5.2 | GPT-6.3 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|---:|---:|
| 指代与可供性（5 项） | 77.78 | 76.88 | 73.56 | 66.65 | 82.10 | 83.92 |
| 空间定位与放置（4 项） | 74.99 | 66.30 | 63.28 | 72.07 | 85.98 | 90.55 |
| 三维空间推理（1 项） | 85.05 | 86.20 | 70.00 | 84.19 | 94.48 | 95.90 |
| 通用视觉与具身问答（3 项） | 73.07 | 76.90 | 79.27 | 68.62 | 89.97 | 82.96 |
| **13 项均值** | **76.39** | 74.35 | 71.44 | 70.12 | 86.06 | 86.66 |

> 结论：**5B 的具身模型在 13 项 VLM 基准上打平 8B 具身模型、超过 30B-A3B 通用 VLM，但仍显著落后于闭源前沿大模型（86+）**。→ 汇报口径：DM1-Flash 的强项是**具身操作**，不是通用 VQA。

---

## 5. 口径纪律与风险（对外汇报必读）

### 5.1 「Always-On」要改口径

| 公众号说法 | 核实后 |
|---|---|
| 「凭借 **Always-On 能力**，机器人能够在任务执行过程中持续感知、推理与决策」 | **官方技术报告全文只在 Discussion 展望句里出现一次 "always-on"**，从未作为模型特性名。官方对应能力是：① 视觉记忆（多相机历史帧，运行时取最多 16 个历史时刻、间隔 1 s）② 结构化 CoT（Thinking/Answer）③ 1,564 项仿真任务在线训练 ④ **DexLoop 异步边云后训练**（arXiv 2612.29272）。→ **改写为：「支持会话级视觉记忆与结构化思维链，可持续感知并自我纠错；配套 DexLoop 异步后训练体系支撑 7×24 在线迭代」** |

### 5.2 其余口径校正

| 公众号说法 | 核实后 |
|---|---|
| 「推理与行动能力融合于同一个模型」 | ✅ 属实，且比 VLA+Action Head 更进一步：**主干与动作专家联合训练（stop-gradient 隔离）+ CoT 标注显式监督「为什么这么做」** |
| 「从双手精准交接物体」 | ✅ 属实：18 类动作含 **bimanual handovers**（7 个交接任务）；vs DM0.5 最大增益 **+42.9pp**；Thinking 模式再 +14.3pp |
| 「判断算式正误」 | ✅ 属实：技术报告 Figure 14b —— 白板上的算式（`1+1=9` → 按 ✗；`1×3=3` → 按 ✓），换式后按钮位置与决策规则不变 |
| 「自主完成长达 10 分钟的寿司制作任务」 | ⚠️ **技术报告全文 grep "sushi" 零命中** → 属**宣传片 demo**，非评测任务，**无可引用指标**。对外引用须注明「官方演示视频，未提供量化结果」 |
| 「新一代具身智能模型 DM1-Flash」 | ✅ 属实，2026-12-28 发布并开源 |

### 5.3 风险清单

1. **自建基准 = 自家考场**：178 项基准由原力灵机自建、自评（62.92%），对比对象是两个**闭源模型**，第三方无法复现 → 引用必须标注「**自报值 + 口径条件**」。
2. **公开基准上名次一般**：RoboChallenge Zero 第 7（35%）；RoboDojo-Sim 零样本第 3。**自建与公开结论相反，必须两个都报**。
3. **推理框架源码未开源**：Dexinf 只有 Docker 镜像 → 无法审计、无法改、无法进客户环境（除非用镜像，但镜像也是黑盒）。
4. **权重许可 Apache-2.0 但依赖 Apache-2.0 的 Qwen3.5-4B** → 需单独核对 Qwen3.5-4B 的许可与商用条款（本次未逐条核）。
5. **报告无 Limitations / Safety 章节**，`safety` / `guard` / `emergency stop` 零命中 → **安全基线必须我们自建**。
6. **部署门槛不低但也不高**：单卡 4090 可跑是好消息；但 **21 GiB 宿主内存 + 20.2 GiB 磁盘 + Docker + CUDA 12.8**，客户现场环境要提前评估。
7. **命名地雷（MEMORY.md 已记录，此处再次确认）**：官方对比基线里的 **Skydive = OpenAI 的具身模型**（GPT-6.1 Terra 底座的小尺寸版本），**不是** openSkydive / MiniSkydive(MiG-NJU) / Freefall。→ 汇报必须写「**OpenAI Skydive**」全称。

---

## 6. 德勤落点

> 口径纪律不变：**Hermes v0.14 仍是德勤项目 Agent 框架的唯一选择（2026-06-29 决策）**；本篇属 **Physical AI / 执行器线**，不参与框架选型。

### 6.1 值得整段搬走的（按优先级）

| # | 借鉴点 | 落点 | 为什么值钱 |
|---|---|---|---|
| **D1** | **统一 TCP 坐标系**（原点在两指尖间，+X = 接近方向；模型只预测相对平移/旋转 + 夹爪开度） | **物理执行器抽象层的动作契约 `canonical_contact_in_each_arm_base`** | 这是「换一台机器人还能用」的**唯一可操作前提**；8 构型零样本 70.57%、异构双臂 49.49% 是硬证据。**没有这层，我们每个客户都得重训** |
| **D2** | **同模型双模式（Thinking / Non-Thinking）+ 显式消融**（54.87% → 62.92%，并主动披露 spreading/wiping/pulling 反向） | **执行器层的「快慢双模」**（快路径出动作、慢路径做复核与接管），并把消融表写进我们的选型报告模板 | 与我们已有的「快慢双模 + 慢路径独立复核」思路完全同构，**且给了可引用的数字与反向案例** |
| **D3** | **推理链复用式投机解码**（拿最近 6 次决策的推理链当草稿，单 CUDA Graph 同步更新 KV/recurrent/conv） | **长程交付任务的低延迟推理层** | 同一份素材榨两次价值；**bit-for-bit 一致**这条是"可验收"的硬证据，比"快了 40%"有用 |
| **D4** | **视觉记忆 + 结构化 CoT 联合监督**（自标注"为什么这么做"；stop-gradient 隔离动作损失） | **数据侧的标注规范**：动作片段必须带意图标注 | 我们的执行器数据目前只有动作轨迹；**带意图的轨迹是"能自我纠错"的唯一数据来源** |
| **D5** | **专家接管式在线训练**（机器人卡住/偏航时专家接管，从成功 rollout 提取纠正动作入 replay buffer） | **仿真侧专家纠正数据生产 SOP** | 比纯 offline SFT 高效；与 Datawhale 那篇的「Sim2Real 五阶段 SOP」互补 |
| **D6** | **自建基准的协议写法**（任务独立于训练数据设计；每任务 3 种初始布局；「成功率」+「平均完成度」双指标；**对每个对手写清超时规则**） | **我们的 `evalscorecard/` 基准协议模板** | 「平均完成度」这个第二指标很值钱——失败也计分，避免只报成功率；**把对手超时规则写进协议**正是这次学到的教训 |
| **D7** | **视觉特征跨决策复用**（92.3% 命中，−8.0% 延迟） | 视觉编码层缓存 | 边缘算力下的直接省电手段 |
| **D8** | **训练侧负载均衡**（按 token / patch / 解码时间分配 → 不均衡 48.7%→6.1%） | 我们的多源数据混训管线 | 直接影响我们的训练成本曲线 |
| **D9** | **样本边界重置 recurrent state + causal conv history** | 我们的 SFT 数据管线 | 与 Datawhale 的「清 LSTM 隐状态」结论**交叉印证**，可作为我们代码审计项 |
| **D10** | **DexLoop 异步边云后训练**（1–16 真机并发；后训周转 3.9–8.3×；人在环纠正） | **交付期的持续迭代架构**（机器人执行与云端训练解耦） | 直接对应德勤「交付不是结束，是持续运营」的形态；1–16 台并发意味着我们可做**客户现场多工位并行迭代** |
| **D11** | **统一的 HTTP 推理接口 + 9 种机型配置 + `GET /{robot}/metadata` 自描述** | **执行器 HTTP 契约**（自描述元数据 + 状态空间显式声明） | `metadata` 端点返回相机名/输出形状/末端坐标系/单位与限位 → 我们的执行器也应该有，**否则集成全靠口头对齐** |
| **D12** | **会话级记忆的显式开关**（`memory_enabled` / `reset_memory` / `session_id` / `current_action_step` 按 30 Hz 计） | 我们的会话与回合状态机 | 「记忆可关可清」是**数据合规刚需**（政务/金融），不是可选项 |

### 6.2 明确**不能**照搬的

1. **Dexinf 依赖** —— 源码未开源，**不能进客户交付物**；只借鉴它的**接口设计**（`/v1/infer` multipart + JSON 双形态、`/{robot}/metadata` 自描述、诊断开关 `include_ik_diagnostics` / `include_history_diagnostics`）。实现用我们自己的（Rust 或 Python 均可，按现有栈定）。
2. **21.6 GB float32 权重的分发方式** —— 客户现场走离线交付要先评估磁盘与分发合规；可考虑转 bf16/FP8 分发（**但需自证精度等价**）。
3. **自建 178 项基准** —— **不要抄基准本身**；抄它的**协议写法**（D6）。我们的基准必须与我们的任务对齐，且**尽量选公开基准**做交叉验证。
4. **「Always-On」这个说法** —— 官方都没这么叫，我们更不要在对外材料里用。
5. **模型本体作为交付依赖** —— Qwen3.5-4B 底座 + Apache-2.0 权重虽可用，但**要单独核 Qwen3.5-4B 的许可与商用条款**，且需评估是否要把「5B 单策略」作为架构约束绑死。
6. **「双模式 = 一个模型」的强绑定** —— 我们的执行器架构里，快路径与慢路径**可能分属不同模型/不同进程**（Agent 侧 reasoning vs 端侧控制），不要为了模仿而耦合。

### 6.3 一句话对外表述建议

> 「原力灵机 12 月 28 日开源了 **DM1-Flash**（5B，Apache-2.0，权重 21.6 GB，单卡 4090 可跑）。它的技术主张不是参数小，而是**把「推理」和「灵巧操作」压进同一个策略**：主干用 Qwen3.5-4B 出思维链与行动计划，0.8B 动作专家用条件流匹配出连续动作，两段用 **stop-gradient 隔离**。对我们最有价值的三件事是：① **统一 TCP 坐标系**（跨 8 种构型零样本 70.57%）；② **同一模型双模式**（Thinking 比 Non-Thinking 高 8.05pp，且官方主动披露三类反向任务）；③ **推理链自复用式投机解码**（1.09–1.68× 且输出 bit-for-bit 一致）。**但要说清三件事**：178 项 62.92% 是自建自评基准；公开的 RoboChallenge Zero 上它只排第 7（35%）；配套的 Dexinf 推理框架**只有 Docker 镜像、源码未开源**。」

---

## 7. 待续

- [ ] 核 **Qwen3.5-4B** 的许可与商用条款（DM1-Flash 权重的上游依赖）
- [ ] 找 **Dexinf** 的更多线索：是否有闭源源码、是否会开源、Docker 镜像内是否可提取 licence 文件
- [ ] 读 **DexLoop** 技术报告全文（arXiv 2612.29272 / `dexmal/dexloop` 仓库）：异步边云后训练的具体协议，尤其是**客户端故障注入下的云端训练续跑**怎么做的
- [ ] 跑一遍 **RoboChallenge Zero**（浏览器全离线、零 API key）验证我们自己的接入路径（对照 Skydive-Arena 那次）
- [ ] 评估 **DM1-Flash + 我们执行器抽象层**的最小 PoC：拿 `piperx`（示例目录带 head/left/right 三图 + states.json）跑 `no_cot` + `tcp` 输出，验证 D1 的 TCP 契约能不能直接吃
- [ ] **补我们自己的 safety 基线**（对照 Antigravity 那条的 `robot_safety_policy.md`），DM1-Flash 报告里没有这层
- [ ] 把 **C1/C2（引用纪律）+ D6（基准协议）** 一起写进对外材料规范

---

## 8. 一手来源

| 类型 | 地址 |
|---|---|
| 代码仓（Apache-2.0，★2591） | https://github.com/dexmal/opendm |
| DM1-Flash 开源 commit | `26146bd`（2026-12-27 13:15）· 链接补丁 `68804d3`（2026-12-28 03:44） |
| 技术博客 | https://www.dexmal.com/blog/dm1-flash |
| 技术报告 PDF（20.6 MB，无 arXiv 号） | https://dexmal.github.io/opendm/paper/DM1-Flash-Towards-Dexterous-Intelligence.pdf （仓内 `docs/paper/`） |
| 权重 | https://huggingface.co/Dexmal/DM1-Flash · https://www.modelscope.cn/models/Dexmal/DM1-Flash |
| 模型卡关键字段 | `base_model: Qwen/Qwen3.5-4B` · `license: apache-2.0` · `pipeline_tag: robotics` |
| DexLoop（异步后训练） | arXiv:2612.29272 · https://github.com/dexmal/dexloop |
| 公开基准 | https://robochallenge.ai · https://robocoliseum.ai/leaderboard · https://robodojo-benchmark.com/ |
| 公司 | 原力灵机 Dexmal（北京；主体：原力灵机（重庆）智能科技股份有限公司；2026-06 与 Atomix 合并；2025-11 融资近 10 亿元，阿里 / 蔚来资本领投） |
