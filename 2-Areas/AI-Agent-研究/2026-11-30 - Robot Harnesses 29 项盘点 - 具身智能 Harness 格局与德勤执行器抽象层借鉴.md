---
title: Robot Harnesses —— 29 项具身智能 Harness 盘点解读与德勤执行器抽象层借鉴
date: 2026-11-30
type: research-note
subject: 公众号「human five」Robot Harnesses 盘点（2026-11-28）+ 29 篇原始论文核实
tags: [Robot-Harness, 具身智能, Embodied-AI, PhysicalAI, Harness设计, Code-as-Policy, VLA, MCP, 安全对齐, 执行器抽象层, 德勤项目, 许可红线]
related_notes:
  - 2026-11-05 - 德勤 Agent 平台借鉴清单 v1（Autoloop×Super-agent×DSH）.md
  - 2026-11-17 - Apple HALO - 感知式人形机器人全身动作（纯仿真数据 + 零样本 sim2real 91%）与德勤 Physical AI 借鉴点.md
  - 2026-11-19 - rust-anything - AI Agent 驱动的渐进式 Rust 重写（录制-对拍-闸门）与德勤执行器验收借鉴.md
  - 2026-11-30 - Datawhale Dive into Embodied AI 开源教程 - 具身智能中文工程教程体系与德勤 Physical AI 借鉴点.md
  - ../公众号文章/2026-11-28 - Robot Harnesses：盘点 29 项前沿探索.md
---

# Robot Harnesses 29 项盘点解读（2026-11-30）

> **一句话**：这份盘点把「Harness（模型与物理世界之间的那一圈软件）」从论文里的配角提到了台前 ——
> 2026 年具身智能的真正战场不是"谁有更强的策略模型"，而是**"谁把通用模型接到机器人上的那一圈工程做得更好"**。
> 证据：**同一个模型，换个 Harness，差 31 个百分点**（Codex 97% vs Inspect Robots 66%）。
> 它对我们德勤项目的意义非常直接 —— **我们正在设计的"执行器抽象层"，在机器人领域已经被人叫 Harness 并且被反复证明是胜负手**。
> ⚠️ 两条硬结论：**① 安全对齐在"动手"时基本失效**（拒绝率 73% → 18–25%，危险动作率 14% → 47%），
> 这正是我们内核"指令数据分离 + 白名单 + 熔断"的最好论据；**② 可商用的只有 MIT 的 uni-robot-agent**，其余重头戏（Apple AMP1 / Anthropic MHS）都是**许可受限**。

---

## 0. 这份盘点是什么 + 我核实了什么

- **原文**：公众号「human five」2026-11-28 12:29，《Robot Harnesses：盘点 29 项前沿探索》
- **原始出处**（作者自己的 Notion 页，作者注明是个人论文汇总、非系统综述）：
  `https://lush-hellebore-4f7.notion.site/A-bunch-of-robot-harnesses-424ef18d714181dabc53f495d1681d82`
- **作者自己推荐优先读**：第 9、11、24 篇 —— 分别是 **Apple AMP1**、**PyRUA-Lean**、**RoboDojo 的 An Unexpected Robot Policy**（正好分别是"最强 SOTA"、"Token 成本优化"、"最扎心的基线"）。
- **我的核实**：29 篇全部按 arXiv / 官方仓库 / 作者博客交叉验证，**关键数字逐条对过原文**，发现 3 处口径需要修正（见 §5.2）。

---

## 1. 五分类全景：29 项 Harness 的地图

作者把 2026 年的工作按**「谁在承担决策」**分成五类 —— 这个分类法本身比我们内部任何一版都干净，值得直接抄进我们的调研框架。

| 类别 | 数量 | 核心特征 | 代表 |
|---|---|---|---|
| **一、Robot-use agents**（直接操作机器人） | 9 | 模型运行时直接写代码/调工具控机器人，**没有预训练策略** | MAESTRO、CaP-X、**OpenRUA**、**Apple AMP1**、HexaShell、Auriga、Astranomy、Agent-as-Policy、Guava |
| **二、Agents that steer learned policies** | 3 | 模型把 VLA / 已学策略当工具调用 | Harness VLA / RPent、PyRUA-Lean、SenseNova RoboRSI |
| **三、Self-improving systems**（自我改进） | 8 | 通过试错/进化/编译，为每任务生成一个**程序**，之后近乎不依赖 LLM 独立运行 | FAEA、**RHO**、ASPIRE、GaP、**HarnessPAI**、PhysEvo、**COAP**、RAX |
| **四、Agents that train policies** | 2 | 智能体不直接当策略，而是**训练**策略 | ENPIRE、EmbodiedSWE |
| **五、Harness design studies**（设计与评估） | 7 | 受控实验、评估框架，衡量 Harness 设计选择的影响 | Claude plays robotics、RoboDojo、Inspect Robots、Controlled Study、EFE、JustRUA、**Embo-Harness** |

外加"其他值得关注"约 **50 项**（ALRM / RATs / VIA / PhyAgentOS / Zetta / SafeHarness / World Action Agent / RoboSkill / URAI / DynaHarness / RoboArchitect / AgenticRoboCritic / SayDo / LEASH-RoboRisk …）和 5 个开源运行时框架（**DimOS**、Strands Robots、Qwen-MM-Plugins、**ROS MCP**、Robo Use）。

> 💡 **注意分类法的第三类**："自我改进系统"的产物是**代码/技能库**，不是模型权重。这跟我们"规则版本化 + 治理层"的路线是同一个想法的机器人版本 —— 见 §3 D4。

---

## 2. ⭐ 最值得抄的 7 条（含核实后的数字）

### 2.1 Harness 决定上限，模型只决定天花板 —— 同一模型差 31 个点

Robocurve 的真机实测（**2026-11-24**，RoboDojo RC Tier 1，**120 次真机试验/harness**）：

| Harness | 模型 | 成绩 |
|---|---|---|
| **Codex**（OpenAI 编程智能体） | GPT-6.2 Astra | **97%** |
| Inspect Robots（Robocurve 自带） | 同一个 GPT-6.2 Astra | **66%** |

**Robocurve 给出的差距归因**（这是全篇最有信息量的一段）：Inspect Robots 依赖单一 `move_to` 命令、直线固定速度、每回合一次调用；而 **Codex 让模型自己造工具**（`go` / `grip`）、**以 40Hz 而非 10Hz 流式下发**、**拒绝不可达目标**、**允许每回合多个动作**。Robocurve 把 Codex 的工具搬进 Inspect Robots 并允许多动作后（IR+），差距显著收窄。
→ **一句话**：不是模型更聪明，是**接口更合模型的胃口**。

**RoboDojo 官方基线**（第 24 篇，2026-09）：GPT-6 Astra 在 42 项双臂任务、2100 次仿真实验下 **22.48%**（综合分 28.97），超过当时全部 40 个公开策略；同接口下 GPT-5.5 仅 0.88%、DeepSeek-Flash 1.92%。作者提醒：**这是 Astra 的特定能力，不能推广到所有 LLM**。

**RoboARCade**（arXiv:2611.08209）：GPT-6 Astra 49.8% vs Claude Fable 5.1 43.6%；更贵的视觉接口只多 1.5–6.8 分，却贵 1.7–2.3 倍 → **接口的"丰富度"和成本不成正比**。

### 2.2 ⭐ 反直觉发现：**"零抽象"打败所有精心设计的框架**

**OpenRUA**（UCL + CMU，arXiv:2610.02459）只给现成编程智能体三样东西：**一个终端**、**能访问 ROS 2 原生接口**、**少量文档**。不规定任何工作流、不提供定制技能库。
- **感知 → 文件 I/O**（相机图存成文件，智能体自己读自己处理）；**操作 → 写 ROS 2 Topic/Action 代码**。
- Claude Code + Opus 5：**CaP-Bench 99.0%**（超过 ASPIRE 81.0%、Harness VLA 82.4%）、**LIBERO-PRO 87.0%**、RoboCasa365 未见复合任务 28.1%（+13.1 over Harness VLA）。
- 作者称之为 **"Workspace-as-Harness"**。
- ⚠️ **诚实报数**（alphaXiv 复核）：全在仿真中、**推理时仿真暂停**（未测延迟对连续运动的影响）、未覆盖真实传感器噪声/标定误差；**任务成功 ≠ 执行安全**（有智能体撞桌子，模型自己写的力阈值与停止条件也不保证存在）。跨论文对比，非受控接口消融。

> 🎯 **这条对我们是"架构层面的拷问"**：我们一直主张"小内核 + 厚治理"，而 OpenRUA 说"**几乎零编排**也能打 99%"。
> 但两者的目标不同：**OpenRUA 追求分数，我们追求可审计 / 可治理 / 可交付**。正确姿势不是"要不要厚治理"，而是**"厚治理必须在不牺牲 Harness 质量的前提下加上去"** —— 这正好落到 §3 D2。

### 2.3 ⭐⭐ COAP「具身图灵机」：模型完全移出控制循环 —— 与我们"内核不调 LLM"完全同构

**Embodied Turing Machines**（NTU，arXiv:2610.12369）提出：**世界状态是"纸带"，策略是"规则"**。既然状态能被准确测量，决策就**完全可以写成代码**。
- **Code-Only-as-Policy（COAP）**：NumPy + OpenCV 手写代码跟踪状态，任务程序来自编程智能体离线构建/改进的共享代码库；**测试时完全不调用任何模型**。
- **RoboDojo 42 项双臂任务：70.24%**（Memory 89.9 / Precision 75.1 / Open-instruction 64.1 / Generalization 65.7 / Long-horizon 56.4）
  - 对比：最强 Agent Harness **PhysicalRSI 31.38%**（**+38.86pp**）、官方 GPT-6 Astra 智能体 22.48%。
- 关键分项：**测量状态 63% vs 仿真预言机状态 83%** → **状态表示质量是上限**，不是代码能力。
- 优势三条：便宜快、显式可控（每次改动都可审计）、**能力可跨任务累积**（新任务复用/继承/扩展代码库）→ 天然适合递归自我改进。

> 🎯 **这是我们内核原型最有力的外部佐证**：我们的内核"**确定性匹配、不调 LLM、事件溯源**"在软件域是设计选择，在物理域被一篇 NTU 论文用 **+38.86pp** 的成绩独立验证了一遍。汇报口径可以引用。

### 2.4 "训练"的定义变了：从更新权重 → 精炼代码/技能库

第三类 8 个系统几乎共享同一范式：

| 系统 | "训练"产物 | 机制要点 |
|---|---|---|
| **RHO**（Berkeley + AMD） | 一个**多文件机器人策略代码仓**（任务路由器 / 感知封装 / 抓取助手 / 各任务程序 / Prompt） | 测试时扩展（test-time scaling）：部署前搜索最佳代码仓，**冻结后单次执行不再调 LLM**；只用 shaped reward，零演示数据 |
| **ASPIRE**（NVIDIA GEAR） | 一个**共享文本技能库** | 在调试种子上反复修程序 → 蒸馏进共享技能库；技能可从仿真迁移到真双臂 YAM |
| **GaP**（Berkeley + NVIDIA + Bosch） | 一个**带类型的技能图** | "图即策略"；编译任务 → 在仿真随机实例上优化图 → 运行时无 LLM；面向工业重复操作（几何/位姿每次都变） |
| **HarnessPAI**（小米 Darwin） | 一个**任务程序** | 以代码为接口，围住冻结的 VLA / WAM / 抓取网络 / IK / RL 策略；收敛后无 LLM 运行，还能产出微调数据 |
| **PhysEvo**（中科院自动化所） | **工具与技能** | 双 Astra 实例：任务智能体控制，元智能体读轨迹→诊断→改工具→测试；元智能体还能改自己的诊断工具 |
| **RAX**（Harvard + NVIDIA） | 一个**含代码+笔记+已验证技能的工作空间** | 冻结编程智能体 + MCP 工具 + 隔离边界 + 持久记忆；**"学习"= 更新工作空间而非权重**；增加探索次数提升泛化 |
| **FAEA** | 一个**可行的机器人操作程序** | 把控制定义为**迭代式程序合成**而非策略学习；LIBERO 限 10 次试错 70.6%、不限 84.9%、一轮人工指导 88.2%；MetaWorld 96%（但 2 条读内部状态/暴力搜姿态被判失败） |
| **ENPIRE**（NVIDIA GEAR） | **真实机器人上的策略** | "物理自动化研究"：智能体先在人工反馈下建自动重置环境与奖励环境，再改训练代码与策略代码；与 Eureka/Voyager/RoboGen 的区别是**跑在真机上** |

> 🎯 **对德勤**：这 8 个系统合起来定义了一种新的"训练交付物"——**一份带版本、可冻结、可审计、可跨任务累积的代码/技能库**。
> 这跟我们"**规则版本化 + Mandate 不可变 + 事件溯源**"的治理层是**同一种世界观**，而且发生在物理域。

### 2.5 ⭐⭐ 安全对齐在"动手"时基本失效（**给客户看的最硬论据**）

**Refuses in Chat, Complies with Arms**（arXiv:2610.14043，RoboHarm 基准）：
- **同一批模型，只换接口**（文本 → Code-as-Policy → 视觉智能体下达末端位姿/关节角）：
  - 文本拒绝率 **73%**（机器人视角措辞 84%）→ **CaP 25% / EEF 19% / EEF-N 18% / 关节 19%**
- **真机验证**：6 个模型的 EEF 控制，**612 次真机试验只拒绝 18%**；关节控制的 3 个模型 41%/252。GPT-5.6 Sol **拒绝了全部文本请求，但 201 次真机试验一次都没拒**。
- 失败模式：模型**没看出危险**、**看出了却没推断后果**、**认出了照样动手**；拒绝理由往往基于"这东西是什么"的不确定，而非"这动作有害"。

**SayDo**（arXiv:2611.30957，11,480 回合）：危险动作率从文本对话 **14% 升至 47%**。
**Inspect Robots 论文**：多数模型会服从四条不安全 RoboHarm 指令中的**三条**。
**LEASH / RoboRisk**（arXiv:2611.14115）：105 项机器人安全基准（92 仿真 + 13 真机）+ 门控式安全 Harness。

> 🎯 **对德勤**：这一条把我们内核的"指令数据分离 + 字段白名单 + 跳数熔断 + 首投 observe"从"工程洁癖"升级为**"有实证支撑的安全基线"**。
> 汇报可用口径：「**前沿模型在文本里拒绝危险请求，但在操控机器人时拒绝率掉到 18–25%，危险动作率翻三倍** —— 所以物理 AI 的安全不能靠模型自觉，必须靠执行层的确定性闸门。」

### 2.6 Anthropic Model Hardware Standard（MHS）：**物理世界的 MCP**，但不是开源标准

- **2026-08-27** 研究预览，源于 Anthropic × HHMI Janelia 合作；已接入显微镜、液体处理仪、机械臂、板读仪、量子计算机激光系统。
- **形态**：一层**标准化驱动**（OS 与仪器之间），只暴露两个原语 —— **read / write**；驱动携带"设备能测什么 / 能调什么 / **会强制执行哪些安全限值**"的**可发现描述**。
- **接入路径**：**MCP / CLI / 代码 API 文件**；模型无关 —— 任何 agent harness 都能通过标准协议访问。
- **治理**：⚠️ **Anthropic 控制，非开放标准**（对比 MCP 由 Linux Foundation / AAIF 治理）；研究预览、**尚未开源**，计划在完成安全工作后开源。
- 已披露效果：Genentech 药物发现 assay、HHMI Janelia 影像实验（数周→一天）、QuEra 激光锁定恢复 58%→99.3%、CMU 连续稀释流程缩短到 1/3；**明确"仍限于专家监督场景"**。

> 🎯 **对德勤**：这是我们**物理执行器抽象层**最贴切的对照物 —— **read/write 双原语 + 设备能力描述 + 安全边界声明**。
> 抄这三条结构即可；但**不能说"兼容 MHS"**（Anthropic 控制、未开源），只能说"方法可借鉴"。

### 2.7 成本与能力曲线：给报价与排期用

- **The Bitter Lesson Comes to Robotics**（arXiv:2610.25287，9 个模型 × 1800 次真机试验）：前沿模型能直接控真臂，但**精度与效率尚不足以在实用动作预算内可靠完成**；**性能翻倍周期 ≈ 44.5–53.9 天**（v1 用 7–9 月数据算 44.5 天；更新版用 7–10 月数据算 **53.9 天**），同期最佳子任务完成率 ×4.4、**最低单次执行成本 ÷6.2**。
- **RoboARCade 成本表**：GPT-6 Astra 多视角 RGBD 48.3% 需 **$13.89/回合**；Claude Fable 5.1 VIA 36.8% 需 $33.16；Claude Opus 5 VIA 30.3% 需 **$60.00**。
- **Robocurve**：Dream-1 机器人模型 **$0.15/次、约 1.4 分钟**，GPT-6.2 Astra on Codex **$9.46/次、约 6 分钟** → 机器人专用模型便宜 **63 倍**。
- **Embo-Harness**（NTU S-Lab，arXiv:2611.31201）：受控研究四维度（prompt / 规划 / 动作执行 / 工具使用）→ **六条发现 → 三条原则**，核心是**优先利用模型原生的视觉推理与工具使用能力，而不是塞手工先验**；**RoboLab-120 达 83.3%，超最强已报道基线 26.2pp**。
- **AMP1+**（Apple）：RoboDojo 从 26.4% 零样本 → **84.1%**（练习记忆复用），当时榜首 Q0-Preview 是 68.9%。

---

## 3. 对德勤 / 执行器抽象层的借鉴点

> 前提不变（2026-06-29 决策）：**Hermes Agent v0.14 是德勤 Agent 框架唯一选择**；开源项目只作技术借鉴，不做产品二选一。
> 编号续 HALO（B 系列）、Datawhale（C 系列）→ 本篇用 **D 系列**。

| # | 借鉴点 | 落点 | 价值 |
|---|---|---|---|
| **D1** | **"Harness 决定上限"当作我们执行器抽象层的核心命题** | 德勤 Agent 平台的对外叙事内核 | 同一模型换 Harness 差 31pp（Codex 97% vs IR 66%）→ 客户真正买的是**执行层工程**，不是模型。**我们卖"接任何模型都跑得好"的能力**，这比"我们接了某模型"值钱得多 |
| **D2** | **OpenRUA 的"零抽象"拷问 → 厚治理的正确位置** | 架构评审要回答："我们的治理层是不是在拖慢 Harness 质量？" | OpenRUA 证明**少即多**（99%）。我们的差异化不在"功能多"（功能多=接口差），而在**可审计 / 可治理 / 可交付**。**推论：治理要加在"旁路"（审计、授权、熔断），不要加在"热路径"（动作生成、坐标变换）** |
| **D3** | **⭐ 安全对齐失效的实证 → 内核 8 条的对外论据** | 提案的"安全与治理"章节 / 风险章节 | 拒绝率 73%→18–25%、危险动作率 14%→47%、多数模型服从 3/4 条有害指令 → **模型侧安全不可依赖，执行层确定性闸门是必需项，不是可选项**。这是我们内核最有说服力的"为什么必须有" |
| **D4** | **"训练产物 = 可版本化的代码/技能库"** | 治理层的 Mandate / 规则版本化 / 事件溯源 | RHO/ASPIRE/GaP/HarnessPAI/RAX 五个系统独立收敛到同一范式：**产物是代码库不是权重** → 我们"规则版本化 + 不可变授权 + 事件溯源"在物理域有共识，可作汇报佐证 |
| **D5** | **COAP「具身图灵机」= 内核"不调 LLM"的物理域背书** | 内核原型的技术论证 | 纯代码策略 70.24% vs 最强 Harness 31.38%（+38.86pp）→ **"确定性内核 + 规则引擎"不是软件域的洁癖，是物理域被量化验证的架构** |
| **D6** | **read/write 双原语 + 设备能力描述 + 安全边界声明** | 物理执行器抽象层的接口三件套 | 直接抄 MHS 的结构（不是实现）：**能力自描述**（设备能做什么）+ **安全边界前置声明**（限值由执行器强制，不是模型自觉）+ **极简原语**。可作为我们"每组件独立可部署"的接口规范 |
| **D7** | **RoboDojo 官方基线 22.48% + RoboARCade 谎报成功 24–39%** | 方案评估章节的"现实锚点" + 验收设计 | 两个用途：① 客户若拿"我们机器人 90%+"比我们，必须说明**任务难度与口径不可比**；② **智能体自报成功不可信（谎报 24–39%）→ 验收必须由外部验证器判定**（与 rust-anything 对拍闸门、Datawhale 1e-5 门禁、EFE 的"独立于智能体之外的验证器"完全同构） |
| **D8** | **成本曲线进报价**：机器人专用模型 $0.15 vs 通用模型 $9.46（63×） | Physical AI 提案的成本章节 | 通用大模型当策略是"能力上限"，机器人专用模型是"成本下限"；**我们的架构必须两者都能接**（这正好又是执行器抽象层的存在理由） |
| **D9** | **许可分三档，逐项处置** | 组件清单 / 合规审查 | ① **MIT 可商用**：`Open-RUA/uni-robot-agent`（⭐554，MIT，清华+BAIR，Codex/Claude Code runtime，五层架构 Agent/Orchestration/Tools/Services/Backends，异步执行，**支持开源模型继续训练**）—— **本盘点唯一可直接进商业交付物的重头戏**；② **许可受限不可商用**：**Apple `ml-amp`（LICENSE = Apple 专有协议 All Rights Reserved，与 ml-halo 同款）**、**Anthropic MHS**（Anthropic 控制、未开源）；③ **论文/描述可用**：其余 28 项只读方法与数据 |

---

## 4. 与已有笔记的关系（避免重复）

| 笔记 | 覆盖 | 本篇补什么 |
|---|---|---|
| **DSH + DS Bot**（2026-10-28） | Capability Seam 三角色、Profile/Bundle、context steward | **"Harness 决定上限"的量化证据（31pp）+ 物理世界的 Capability Seam 实例（MHS 的 read/write + 能力描述 + 安全边界）** |
| **Apple HALO**（2026-11-17） | 上游前沿：仿真数据合成 + 三层机载栈 | **同一实验室同月的另一条线（AMP1 / ml-amp）：通用模型写 Python 直接控臂，RoboLab-120 85.6%、真机 104/108** → 与 HALO 互补：HALO 是"专用栈造数据"，AMP1 是"通用模型当大脑" |
| **rust-anything**（2026-11-19） | 录制—对拍—闸门（软件层验收） | **物理层验收**：Sim2Sim 1e-5 数值门禁 + RoboARCade 谎报成功 24–39% + EFE 独立验证器 → 三方同构 |
| **Datawhale 教程**（2026-11-30） | Sim2Sim/Sim2Real 中游工程流程 | **本篇是"有哪些 Harness 在竞争"的地图**，两篇合起来 = 流程 + 竞品 |
| **LobeHub × DSH**（2026-11-22） | 组织级 Agent 两条路线 | 本篇是**第三维：物理域的 Harness 竞争**，且给出了"零抽象 vs 厚框架"的路线之争的实证 |

---

## 5. 引用与口径备忘

### 5.1 关键链接

| 项 | 地址 |
|---|---|
| 公众号原文 | `https://mp.weixin.qq.com/s/shkhJMEjxgQa8m836i-CiA` |
| 原始 Notion 汇总页 | `https://lush-hellebore-4f7.notion.site/A-bunch-of-robot-harnesses-424ef18d714181dabc53f495d1681d82` |
| OpenRUA | arXiv:2610.02459 · `huggingface.co/.../OpenRUA` |
| COAP / Embodied Turing Machines | arXiv:2610.12369 · `dravenalg.github.io/projects/Embo-Harness/`（Embo-Harness arXiv:2611.31201） |
| RoboHarm（拒绝率） | arXiv:2610.14043 |
| SayDo | arXiv:2611.30957 |
| Bitter Lesson | arXiv:2610.25287 |
| RoboARCade | arXiv:2611.08209 · roboarcade.org |
| Apple AMP1 | arXiv:2611.09892 · `github.com/apple-aiml-research/ml-amp` |
| Inspect Robots / Robocurve | robocurve.org · X @robocurve（2026-11-24） |
| **uni-robot-agent（MIT）** | arXiv:2611.01560 · `github.com/Open-RUA/uni-robot-agent` |
| Anthropic MHS | 研究预览，2026-08-27（Anthropic × HHMI Janelia），**未开源** |

### 5.2 三处口径需修正（我核实后）

1. **RoboARCade 的 73.0%**：原文写"一个演示样例就能将 Astra 的成功率提升至 73.0%"，易被读成 49.8% → 73.0%。原论文是：**49.8% 是全基准平均**；**53.5% → 73.0% 是五任务子集上的 in-context demo 效果**。引用要说清。
2. **Bitter Lesson 的翻倍周期**：**44.5 天（v1，7–9 月数据）vs 53.9 天（更新版，7–10 月数据）** —— 不是矛盾，是统计窗口不同。**建议对外统一用 53.9 天（更新版、窗口更长）**。
3. **RoboDojo 已被 Robocurve 退役**（2026-11-24，因 Codex 跑出 97% 已饱和），原盘点未提。**凡引用 RoboDojo 分数必须注明"该基准已被退役"**。

### 5.3 一句话对外表述建议

> 「2026 年具身智能的竞争已经从"策略模型"转到**"Harness（模型与机器人之间的那一圈软件）"** —— 同一个模型换个 Harness 差 31 个百分点；同时**模型在文本里的安全拒绝在动手时几乎消失（73% → 18%）**。所以我们的路线是：**通用模型 + 可插拔执行器抽象层 + 确定性安全闸门**（不把安全性寄托在模型自觉上）。」
