---
title: "Robot Harnesses：盘点 29 项前沿探索"
author: "human five"
publish_date: "2026-11-28 12:29:24"
saved_date: "2026-11-30"
source: "wechat"
url: "https://mp.weixin.qq.com/s/shkhJMEjxgQa8m836i-CiA"
original_url: "https://lush-hellebore-4f7.notion.site/A-bunch-of-robot-harnesses-424ef18d714181dabc53f495d1681d82"
tags:
  - Robot-Harness
  - 具身智能
  - Embodied-AI
  - PhysicalAI
  - VLA
  - Code-as-Policy
  - Harness设计
  - AI-Agent-研究
  - 德勤借鉴
related_notes:
  - ../AI-Agent-研究/2026-11-30 - Robot Harnesses 29 项盘点 - 具身智能 Harness 格局与德勤执行器抽象层借鉴.md
---

# Robot Harnesses：盘点 29 项前沿探索
![](https://mmbiz.qpic.cn/mmbiz_png/Kltic3d4ibvZicdh8JicIwaa9sytKLKvZrPRoIdUC8q77AMqzd9ibXbIhtgEMTDInQMqde4JFfGZ8dttjIUoOS6gkkR3RNXHeKWo0iaP6mHWcybys/640?wx_fmt=png&from=appmsg)

https://lush-hellebore-4f7.notion.site/A-bunch-of-robot-harnesses-424ef18d714181dabc53f495d1681d82

本文总结了 29 种用于机器人操作（Robot Manipulation）的 LLM Harness，主要涵盖 2026 年的相关工作。按照发布时间，这些工作被划分为五个类别：

- **机器人直接操作型智能体（Robot-use agents）：** 模型在运行时通过代码或工具直接控制机器人。
- **学习策略引导型智能体（Agents that steer learned policies）：** 模型将视觉语言动作模型（VLA）或其他已学习的策略作为工具进行调用和控制。
- **自我改进系统（Self-improving systems）：** 智能体通过实践、进化或编译，为每项任务生成一个程序，随后该程序可以在几乎不依赖 LLM 的情况下独立运行。
- **策略训练型智能体（Agents that train policies）：** 智能体生成训练数据，或执行自动化研究循环，以训练已学习的策略。
- **Harness 设计研究与评估（Harness design studies and evaluations）：** 通过受控实验、评估和框架研究，衡量不同 Harness 设计选择的影响，以及前沿模型作为机器人控制策略的能力上限。
*这是一份供个人使用的论文汇总。我在文中添加了大量个人评论和推荐，但不会像常规学术综述那样进行系统性的横向比较。**如果不想一次性阅读全部论文，我推荐直接阅读第 9、11 和 24 篇。这几篇是我个人比较喜欢的论文，因为它们要么达到了当前最先进水平（SOTA），要么进行了设计良好的消融实验（具有重要启示），要么具有一些我特别欣赏的独特之处，或者兼具上述特点。***

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Kltic3d4ibvZibibaUO2DAolALWDw8ediadNRhqmZ9nNPuZCCVUwQVGq2eV1WWsPCm0SsedLPtBATTY4nvnwjfqdiaV1ZoZY4tYjUbXf614ha5L4Q/640?wx_fmt=png&from=appmsg)

*关于这份列表的收集方法，我推荐阅读《How I read papers》（我是如何阅读论文的）。*

## 一、机器人直接操作型智能体（Robot-use agents）

### 1. MAESTRO（宾夕法尼亚大学，2025 年 11 月）

MAESTRO 致力于实现通用机器人操作能力，而无需使用遥操作（Teleoperation）数据训练端到端策略。

它采用视觉语言模型（VLM）作为编程智能体，通过一个经过精心整理的工具库编写 Python 代码。该工具库涵盖感知、抓取、运动规划、几何计算和图像编辑等功能，并在一个“规划—执行—反应—重新规划”（Plan, React and Replan）循环中运行。

作者的核心观点是：仅仅提供工具是不够的，真正能够将一系列机器人模块整合成可运行系统的，是围绕这些工具构建的编排式 Harness（Orchestration Harness）。

在使用 Franka DROID 配置的 8 项真实桌面操作任务中，MAESTRO 在其中 6 项任务上取得了最高的平均任务完成进度，超过了 π₀、π₀.₅，以及对 Gemini Robotics 代码即策略（Code-as-Policy）智能体的复现版本。整个过程中无需进行任何零样本以外的 VLA 调用，也没有调用 VLA。

同一个 Harness 还在搭载 PiPER 机械臂的 Unitree Go2-W 四足移动机器人上，完成了 4 项移动操作任务。

![](https://mmbiz.qpic.cn/mmbiz_jpg/Kltic3d4ibvZich1UpEmEWiaqdcV2NhE5T6v3cNxTDrzAmONUGZ7vFBr3gBdKaZ6Y3Jnv2ZLBXiadtbMsP2KjfvKA2d2CR3Js64ELLXjYHaKkzO8/640?wx_fmt=jpeg&from=appmsg)

MAESTRO 将感知、控制、几何计算、图像编辑和学习策略模块组合起来，在 Franka 机械臂和轮式四足机器人上执行零样本任务。

### 2. CaP-X / CaP-Agent0（NVIDIA、伯克利大学、斯坦福大学，2026 年 3 月）

CaP-X 研究的是代码即策略（Code-as-Policy）机器人操作方法。在这种方法中，LLM 不直接输出机器人动作，而是通过调用感知和逆运动学（Inverse Kinematics，IK）基础操作模块来编写 Python 代码。

该论文同时贡献了三个方面：

- 一个基准测试平台：CaP-Gym 和 CaP-Bench。
- 一个无需训练的智能体：CaP-Agent0。
- 一套强化学习（RL）方法：CaP-RL。
CaP-Gym 提供基于 Gymnasium 的仿真环境。在每一个交互回合中，系统接收一次观测，生成 Python 代码，并在具有状态保持能力的交互式 REPL（Read-Eval-Print Loop）环境中执行。其覆盖的环境包括 robosuite、LIBERO-PRO 和 BEHAVIOR。

因此，CaP-X 既是一个智能体，也是一个基准测试平台。包括 AMP1、ASPIRE、HarnessPAI 和 RAX 在内的多个后续 Harness 系统，都在其基准测试套件上报告了实验结果。

![](https://mmbiz.qpic.cn/mmbiz_png/Kltic3d4ibvZicw6ORAvAfJbTBz6X8LyLshS1V1b9jysMyNrFlViaUXcBOnBatKgh4w0UYKd1M9hA8Tia4iajcicMtFGl862GwIOblUrzoibDcLzNics/640?wx_fmt=png&from=appmsg)

CaP-Agent0：技能库、视觉差分模块以及并行集成推理机制。

### 3. Guava（马里兰大学、伊利诺伊大学厄巴纳-香槟分校、Amazon FAR，2026 年 6 月）

Guava 旨在利用语言模型智能体解决桌面机器人操作问题，尤其关注如何让这类智能体足够轻量、快速，从而能够在本地运行。

它采用 ReAct 风格的 Harness，每个交互回合只发出一次语义工具调用（Semantic Tool Call），并利用 SAM3 对工具进行视觉定位和关联。

一个前沿教师模型 GPT-5.4 使用该 Harness 生成经过验证的仿真轨迹，其中还包括任务失败后的恢复分支（Recovery Branches）。随后，这些轨迹被蒸馏到一个 4B 参数模型中，而该模型仍然通过完全相同的 Harness 运行。

由于教师模型和学生模型共享同一套交互接口，因此教师模型每个回合中的上下文信息，包括历史记录、推理过程和工具调用，都可以直接转化为训练数据。

这使 Guava 成为该研究集合中唯一一个从设计之初就以模型蒸馏（Distillation）为目标构建的 Harness。

![](https://mmbiz.qpic.cn/mmbiz_png/Kltic3d4ibvZicqEA2CR76Uj8KkFbtxxnsuNiaccR8mxxiaYlNkwyVp2anyicR4EOe4D2fLusR9BP1M5NUgzibttW0TlF6d18lYmC8Ic2NCI0Lwjgo/640?wx_fmt=png&from=appmsg)

教师模型在仿真环境中生成的轨迹，被蒸馏到 Guava-4B 中，并通过相同的 Harness 进行部署。

### 4. Agent as Policy（圣母大学、加州大学圣迭戈分校，2026 年 9 月）

Agent as Policy（AGP）致力于在不进行任何任务专项训练的情况下，实现真实世界中的机器人操作。其核心思路是直接将一个未经修改的编程智能体作为机器人策略（Policy）。

研究人员为一个保持原始权重不变的标准编程智能体（Codex 或 Claude Code）提供了一个包含七条命令的机器人 CLI（命令行接口）以及经过标定的摄像头。

在每一个执行步骤中，智能体根据任务规范、接口文档、历史记录和工作空间文件选择工具调用，然后观察环境、编写 Python 代码、控制真实机械臂，并验证执行结果。

任务可以通过人类演示视频、目标图像或自然语言进行描述。随后，一个独立的准备智能体（Prep Agent）会将这些输入转换为具体的任务定义。

![](https://mmbiz.qpic.cn/mmbiz_jpg/Kltic3d4ibvZ9xR42x5VcuQibpHYiaOK7jaMQ8pbpRiaAdFvibMZDtOsxjeUlvZogzXlq1R8xcov5XGkPJG5gogV1L8RJgr00NdJOXicEaW7gVcPSg/640?wx_fmt=jpeg&from=appmsg)

Agent as Policy 与 Code-as-Policies 的对比，以及五类任务分组。

### 5. OpenRUA（伦敦大学学院、卡内基梅隆大学，2026 年 10 月）

OpenRUA 探讨了一个问题：机器人直接操作型智能体是否真的需要专门定制的 Harness？

大多数系统都会通过精心设计的基础操作模块、技能库或学习策略来封装机器人。而这个软件工程团队采取了不同的方案：他们只给一个现成的编程智能体提供一个能够访问机器人原生 ROS 2 接口的终端、少量文档和初始脚本，不规定任何预设工作流程。

在这种被称为“工作空间即 Harness”（Workspace-as-Harness）的设计中，感知任务被转化为文件 I/O 操作：摄像头图像和深度图像被保存为文件，智能体可以读取这些文件，并使用自己编写的代码进行处理。

机器人操作则被转化为通过 ROS 2 Topics（话题）和 Actions（动作接口）编写控制代码。

使用 Claude Code 和 Opus 5 时，OpenRUA 在 CaP-Bench 上取得了 99.0% 的成绩，在 LIBERO-PRO 上取得了 87.0% 的成绩，整个过程不需要机器人训练、先前的任务经验，也不需要访问任务成功判定条件（Success Predicate）。

![](https://mmbiz.qpic.cn/mmbiz_png/Kltic3d4ibvZ8fy0I8q018ZekRcD1nvxY0k4kHWM97feqnuYdADFaNbhxFCf5dlSe3iaZl4Gsz0AJLXhaFnxVgUlGHKreyNK4dA8DmwPjGwkzU/640?wx_fmt=png&from=appmsg)

OpenRUA：一个现成的编程智能体通过终端、ROS 2 和包含文档、工具、快照及脚本的工作空间来操作真实或仿真机器人。

### 6. Astranomy（NVIDIA SRL，2026 年 10 月）

[GPT-6 Astra 直接控制机器人-能力、成本与实时性边界](https://mp.weixin.qq.com/s?__biz=Mzg5Mzg3ODEwNA==&mid=2247509173&idx=1&sn=45aca1fd490902bc8abbf0bb4a93e4f3&scene=21#wechat_redirect)

Astranomy 研究的是：如果只在推理阶段设计动作表示形式和上下文信息，通用模型能否在完全不进行机器人领域微调（Robot Fine-tuning）的情况下，直接充当机器人策略？

NVIDIA 的这项研究在 RoboLab-120 基准上，以零样本方式评估 GPT-6 Astra，采用了三种不同的形式：

- **Direct（直接控制）：** 每次调用都是无状态的（Stateless），接收 3 帧图像作为输入，并返回一组分块输出的绝对末端执行器目标位置。
- **Agentic（智能体式控制）：** 使用一个具有持久会话状态的 Codex 会话，每个交互回合提交一个末端执行器目标位置。
- **Orchestrated（编排式控制）：** Astra 接收世界动作模型（World-Action Model）提出的动作方案，并可以接受、编辑或覆盖这些方案。
实验配置使用 RoboLab 中的 DROID Franka 机械臂，运行频率为 15 Hz。推理期间仿真器暂停，每项任务执行 5 个实验回合，且不使用代码 SDK、场景模型或深度信息。

![](https://mmbiz.qpic.cn/mmbiz_png/Kltic3d4ibvZ8feIbsX3iaMhIM7Cf5Lwj6uU0clcxkhbO6zVyOib9DiaV5FKkib8lB64icbPhjQJYCSkohePkjJgHCgX2S64D5xYvl5tibBdabeuV4o/640?wx_fmt=png&from=appmsg)

GPT-6 Astra 的不同策略形式与 RoboLab-120 排行榜的对比。

### 7. HexaShell（HexaFuture，2026 年 10 月）

[HexaShell：率先突破RoboDojo 40大关！让 Coding Agent 从使用工具，到迭代与创造工具](https://mp.weixin.qq.com/s?__biz=Mzg5Mzg3ODEwNA==&mid=2247509761&idx=1&sn=f06b35f02e3fa2221d9034c0cee3f56a&scene=21#wechat_redirect)

HexaShell 致力于通过一个轻量级、与具体任务无关的代码即策略 Harness，实现通用机器人操作能力。

在每个交互回合中，视觉语言模型（VLM）会在一个具有持久状态的沙箱会话中编写一个 Python 代码单元，并调用 14 种通用工具，其中包括：

- 4 种运动控制工具。
- 5 种感知工具。
- 5 种状态管理工具。
感知任务由 SAM 3 和多视角几何方法处理，而不是直接由 VLM 完成。

同一个 Harness 可以运行在 RoboDojo、RoboCasa365、LIBERO-PRO、RoboTwin 以及真实 PiPER-X 机械臂上。对于每个平台，只需要一个适配器和一个 Prompt。

这种轻量化设计本身也是从早期 HexaShell-Preview 项目中总结出来的经验。

在早期项目中，优化器进行了 769 轮优化，生成了约 7.8 万行任务专用代码。该系统在 RoboDojo 官方评测中达到了 46.9%，但存在严重的过拟合问题。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Kltic3d4ibvZicqo71w2iaHS6iaoTuo9omCAZD9C7nY7eTlDQGZtIyia8BJUYkjNNRfoMquazEPEM3QV7kSXu6DDs4FFUWibpK4YLGt1O6o1lSb1yU/640?wx_fmt=png&from=appmsg)

HexaShell-Preview：一个执行智能体执行失败，随后优化器智能体编写或修复工具。

### 8. Auriga（StellarEdge，2026 年 10 月）

Auriga 研究如何利用通用视觉语言模型实现零样本机器人操作。机器人必须在单次执行过程中完成一个从未见过的任务，期间不能进行练习试验、人工演示或环境重置。

作者将这一困难归结为“规划—执行鸿沟”（Planning-Execution Gap）。

在包含 210 个实验回合的 RoboDojo 诊断测试中，GPT-6 Astra 在使用特权动作（Privileged Action）沿着其选定的路径点移动物体时，成功率达到 76.2%；但当它通过标准 RoboProbe 接口实际控制机械臂时，成功率只有 22.5%。

模型通常能够正确选择目标物体和目标位置，而失败主要来自以下问题：

- 抓取位置偏差仅有几毫米，却导致抓取失败。
- 物体在移动过程中脱落。
- 机械臂或物体与容器边缘发生碰撞。
该 Harness 被刻意设计为与具体任务无关，不包含任何任务专用代码、Prompt 或仿真器特权状态。

其核心原则是：Harness 负责测量、检查和报告，而所有任务决策，包括如何从失败中恢复，都由模型自行完成。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Kltic3d4ibvZibrtTvDM2O1f8NjSjAIyDgBcD7UGx8prKicxofXSqYY3uP3w8Libgz9RzoSjCicnPb3pJGzd0AVrD3VaOUbico70iaVQaLmkJEjT7eQ/640?wx_fmt=png&from=appmsg)

Auriga 维护任务信念状态和证据记录，在世界暂停时预览动作，并通过统一的动作准入网关发送每一条运动指令，该网关会返回执行凭证。

### 9. AMP1（Apple，2026 年 11 月）

AMP1 通过让前沿 LLM 使用代码控制机器人机械臂，实现零样本机器人操作。

模型在一个具有持久状态的解释器中，针对一个小型 SDK 编写 Python 代码。它能够感知环境、编辑场景模型、发送带时间信息的路径点（Waypoints），并通过图像检查自身的执行结果。

该 Harness 刻意不提供抓取、放置或推动等预定义技能，因此模型必须在每次任务执行过程中自行编写这些技能。

同一个 Harness 可以运行在单臂、双臂和移动机器人上，平台之间唯一需要改变的是机器人描述文件和摄像头配置。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Kltic3d4ibvZ8jxiah7ZnAKhC9iacblJgQ3R7GJOEHGupAe7f5o3iczMU4FRDRicoE5G1pRq8gU2gNc6Y2Y5E2HhQhAOKfD80OlzU5qjUtId8VTRQ/640?wx_fmt=png&from=appmsg)

AMP1 Harness：模型、持久化 Python 解释器，以及用于感知、传感和运动控制的 SDK。

## 二、学习策略引导型智能体（Agents that steer learned policies）

### 10. Harness VLA / RPent（清华大学、RLinf，2026 年 7 月）

Harness VLA（以 RPent 的名称发布）旨在解决端到端视觉语言动作模型（VLA）在训练分布之外容易出现性能脆弱的问题。

它不对 VLA 进行微调，而是让一个 LLM 智能体通过 JSON 格式的基础动作调用（Primitive Call）逐步控制机器人。

在这种设计中，一个冻结参数的 VLA 被视为接触操作基础模块（Contact Primitive），智能体可以反复调用它，并结合一小组固定的解析运动操作。

智能体通过探索每项任务时收集的记忆信息进行引导。

其核心观点是：围绕一个冻结的策略组合不同基础操作，可以使该策略的能力超越其原始训练分布。

![](https://mmbiz.qpic.cn/mmbiz_png/Kltic3d4ibvZic0lGY46n70trYyBIva798Mc8sobrHu96UhEUpxNDkxNicZ6yp5icOZbJfI3WZyMiax6eHvjrXiauUcqxWd1rWicQ1WINaOuTELZhbQ/640?wx_fmt=png&from=appmsg)

规划器从固定的基础操作库中选择动作，其中包括 vla_act；任务记忆和全局记忆共同为规划提供信息。

### 11. PyRUA-Lean（北京大学，2026 年 10 月）

PyRUA-Lean 关注的是：通过调用动作基础操作（Action Primitives）控制机器人的视觉语言模型智能体，其 Token 成本问题，包括调用视觉语言动作模型（VLA）的情况。

在工具调用接口中，每一个依赖先前执行结果的步骤都需要再次调用 LLM。同时，每次运动操作都会返回摄像头图像，而这些图像又需要在后续每次 LLM 调用中被重新处理。

该论文研究了一个问题：

如果智能体能够通过编写 Python 代码组合这些基础操作，在本地检查执行结果，并且只返回自己明确要求的信息，是否能够在降低开销的同时提高任务成功率？

![](https://mmbiz.qpic.cn/mmbiz_png/Kltic3d4ibvZibDL0DNGJM44iaeCnmptnytjpgpWSmWJqOfscX8EKAfmIAsr3muACDDEl6VSedufZqxFHcC8kCYGCYRFBdsYuGZedMoVFPRWwibM/640?wx_fmt=png&from=appmsg)

与工具调用方式相比，PyRUA-Lean 提高了任务成功率，同时降低了 Token 消耗和成本；其小型训练型代码模型还能泛化到未见过的实例。

### 12. SenseNova RoboRSI（GPT-6 Astra 研究，2026 年 10 月）

[当GPT-6-Astra刷爆具身仿真benchmark](https://mp.weixin.qq.com/s?__biz=Mzg5Mzg3ODEwNA==&mid=2247509510&idx=1&sn=893887aab63223a68c98b03afd97479d&scene=21#wechat_redirect)

SenseNova RoboRSI 研究的是：前沿语言模型 GPT-6 Astra 作为通用机器人控制器，究竟能够达到怎样的能力水平，以及哪种 Harness 设计能够充分发挥其能力。

该论文是一项大规模实证研究，涵盖 12 个机器人基准测试和 8 台真实机器人，所有机器人均通过 SenseNova 开源的 RoboRSI 工具调用 Harness 进行控制。

研究分为两个部分：

- **能力上限研究：** 在 12 个基准测试中评估模型的能力上限，允许使用上下文演示（In-context Demonstrations），并将步骤预算提高至原来的 10 倍。
- **Harness 消融研究：** 在 42 项 RoboDojo 任务上开展实验，独立分析不同 Harness 设计选择所产生的影响。

![](https://mmbiz.qpic.cn/sz_mmbiz_jpg/Kltic3d4ibvZ8yEbYj8wKF67U844evTVTvcFvPCeeMMSnFBVicu2A2ZLANcUsMF5licVKK1rGWzC9cwxaicCY9PnsX2icZhCFCLtLY5EOHsYbcUWg/640?wx_fmt=jpeg&from=appmsg)

RoboRSI 运行时架构：智能体循环、技能与工具、基准测试适配器。

## 三、自我改进系统（Self-improving systems）

### 13. FAEA（独立研究人员，2026 年 1 月）

FAEA（Frontier Agent as Embodied Agent，前沿智能体即具身智能体）研究的是如何降低将机器人操作策略适配到新任务时的成本。

对于 VLA，这通常意味着需要收集演示数据并进行微调。

Tsui、Fang 和 Hwu 探讨了另一种可能性：一个未经修改的软件工程智能体（通过 Claude Agent SDK 运行 Claude Opus 4.5），能否通过在仿真环境中反复试错，自行发现一个可行的机器人操作程序？

该论文题为《Demonstration-Free Robotic Control via LLM Agents》，已被 IROS 2026 接收。它将机器人操作定义为一种迭代式程序合成（Iterative Program Synthesis）问题，而不是策略学习问题。

智能体通过各仿真器自身的成功判定机制进行评分，测试环境包括：

- **LIBERO：** 使用 Franka Panda 机械臂的 120 项任务。
- **ManiSkill3：** 14 项任务，每项任务使用 5 个随机化种子。
- **MetaWorld：** 使用 Sawyer 机械臂的 50 项任务。
所有实验均使用特权状态（Privileged State）和绝对末端执行器位置控制。

实验结果如下：

- LIBERO：将试验次数限制为 10 次时，成功率为 70.6%。
- LIBERO：取消试验次数限制后，成功率提升至 84.9%。
- LIBERO：在此基础上接受一轮人工指导后，成功率达到 88.2%。
- ManiSkill3：成功率为 85.7%（70 次试验中成功 60 次）。
- MetaWorld：成功率为 96%（50 次试验中成功 48 次）。其中，两条通过读取内部状态或暴力搜索最终姿态的轨迹被判定为失败。

### 14. RHO（加州大学伯克利分校、AMD，2026 年 6 月）

RHO 研究的是通过测试时扩展（Test-time Scaling）实现机器人操作。论文将这种方法称为“机器人 Harness 优化”（Robotics Harness Optimization）。

对于每项任务，系统会在部署阶段投入额外计算资源，搜索一个性能良好的策略，然后使用冻结后的程序执行任务。

它并不是让 LLM 在每次任务执行期间持续进行推理，而是让一个编程智能体（例如 Codex 或 Claude Code）在仿真环境中迭代优化一个完整的多文件机器人策略代码仓库。

候选代码仓库包含以下组件：

- 任务路由器（Task Router）。
- 感知封装模块（Perception Wrappers）。
- 抓取辅助模块（Grasp Helpers）。
- 各任务对应的执行程序。
- 如果 LLM 仍然参与运行，则还包含相应的 Prompt。
搜索过程结束后，冻结后的代码仓库可以在单次执行中运行，不再需要调用 LLM。

整个过程中不使用任何演示数据，只使用经过设计的环境奖励（Shaped Environment Reward）。

![](https://mmbiz.qpic.cn/sz_mmbiz_jpg/Kltic3d4ibvZ8c0ZiaFiakAPtgqlKvJqicHrt5IHGWRibicFKhHyHI4G7LiaCBDrVsWaNOiaW8wu4UsRbkALBq2WfgIs0OnoQZelmxdolO64lshkFFtM/640?wx_fmt=jpeg&from=appmsg)

HELIX 搜索循环与运行时架构。

### 15. ASPIRE（NVIDIA GEAR，2026 年 7 月）

[NVIDIA 提出ASPIRE： Agentic /Skills Discovery for Robotics](https://mp.weixin.qq.com/s?__biz=Mzg5Mzg3ODEwNA==&mid=2247501844&idx=1&sn=bf89fb16a80e91f786933b558c9549be&scene=21#wechat_redirect)

ASPIRE 研究的是：如何在不使用演示数据或梯度下降的情况下，为每项机器人操作任务生成可靠的机器人程序。

它对“训练”的定义是技能精炼（Skill Refinement）。

编程智能体在一组调试种子（Debug Seeds）上对每项任务对应的机器人程序进行调试。经过验证的修复结果随后被蒸馏到一个共享的文本技能库中。

因此，这里的训练结果不是一组模型权重，而是一个技能代码仓库。

这些技能还可以从仿真环境迁移到真实的双臂 YAM 机器人上。

![](https://mmbiz.qpic.cn/mmbiz_png/Kltic3d4ibvZ9Bqug14tKiapN6XBnjOh3HcjL43xLzibyI77ka5pNt9CrGJyib8AMcOhjSIhWoDibnzW4oFfoBsdZnURQ4CSsicczwT1gGoWd74THQ/640?wx_fmt=png&from=appmsg)

ASPIRE：协调器、并行执行智能体、执行引擎、进化搜索以及共享技能库。

### 16. GaP：Graph-as-Policy（伯克利大学、NVIDIA、博世，2026 年 7 月）

GaP 研究的是“变分自动化”（Variational Automation）问题。

在这种场景中，机器人需要反复执行同一类任务，但每次任务中的物体几何形状和位姿都可能发生变化。

这是一个典型的工业重复操作场景，也是 VLA 和 TAMP（Task and Motion Planning，任务与运动规划）基线方法容易出现性能下降的场景。

GaP 的解决方案是：让一组 LLM 智能体将任务描述编译成一个具有类型定义的感知、规划和控制技能图（Typed Graph）。

随后，系统通过在仿真环境中反复执行随机化实例来优化该图，最终在机器人上运行时不再需要 LLM 参与。

在 GaP 中，图本身就是策略（The Graph Is the Policy）。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Kltic3d4ibvZ8QOvkYR0icAKfiaV1HQfj0ECRUBqdZyHBHo9iat8Ufg6XjjgEZRmxEflEOjrXiadgV5ibe9Am7D1ndLicajeDQ2qrWgr21m3JBsiaaEs/640?wx_fmt=png&from=appmsg)

GaP：任务规范与 CAD 模型、多智能体图生成器、仿真自学习以及图执行器。

### 17. HarnessPAI（小米 Darwin Agent Team，2026 年 9 月）

HarnessPAI 研究的是：如何在不重新训练模型的情况下，让冻结的动作模型可靠地完成任务。这些模型包括：

- 视觉语言动作模型（VLA）。
- 世界动作模型（World-Action Models）。
- 抓取网络（Grasp Nets）。
- 逆运动学（IK）策略。
- 强化学习（RL）策略。
其核心方案是将代码作为接口。

一个编程智能体通过多轮执行轨迹（Rollouts），不断进化和优化围绕这些模型构建的任务程序。

该程序负责：

- 任务分解。
- 感知。
- 几何计算。
- 动作模型调用。
- 成功状态检查。
当程序收敛后，就可以在不调用 LLM 的情况下独立运行。

此外，它还可以生成训练数据，用于微调 VLA 和世界动作模型。

![](https://mmbiz.qpic.cn/sz_mmbiz_jpg/Kltic3d4ibvZ8Z1d3B9Tg3KRTVBtCiaIBhksNyQiaeDRsxdcsRxm3FXlr5NMQsYtuV6lhogRDnnG5pr1RiaaTsQXnrlmyktAGB0YsN9ykoV5HZ78/640?wx_fmt=jpeg&from=appmsg)

HarnessPAI：一个 Harness 可以适用于不同场景、不同机器人本体以及不同动作模型后端。

### 18. PhysEvo（中国科学院大学、中国科学院自动化研究所，2026 年 10 月）

PhysEvo 研究的是前沿模型在机器人操作中理论上能够做到什么，与其实际可靠完成任务的能力之间的差距。

在包含 10 项任务的 RoboDojo 评估中，直接使用 Astra 时，成功率只有 26%。

作者发现，许多失败并非来自模型本身，而是来自 Harness 设计。

例如：

- 在倒水过程中，机器人手持的瓶子遮挡了手腕摄像头的视野。
- 工具中心点（Tool Center Point，TCP）接口使用局部逆运动学，导致机械臂折叠成一种阻碍后续操作的姿态，而模型无法覆盖或修改这一姿态。
PhysEvo 的解决方案是：围绕一个冻结的模型构建物理递归自我改进（Physical Recursive Self-Improvement）机制。

其中：

- 一个 Astra 实例作为任务智能体，负责控制机器人。
- 另一个 Astra 实例作为元智能体（Meta-Agent），负责读取执行轨迹、诊断失败原因、编辑工具和技能，并测试修改结果。
元智能体甚至能够改进自身的诊断工具。

整个过程不需要更新模型权重，也不需要单独训练动作策略。

![](https://mmbiz.qpic.cn/mmbiz_png/Kltic3d4ibvZib765LEiaXTia7lJdocD70EBObDNfgWo0mJBVnZloWoFG4dVozehVzQgwbCicCUyib42zic0ibS86pqYuWwQ2JuSnf2Zpkr1pLyVvZMI/640?wx_fmt=png&from=appmsg)

PhysEvo 执行“执行—诊断—修改—测试—继承”的循环，并将其成功率与直接使用 Astra 的方式进行比较。

### 19. Embodied Turing Machines（南洋理工大学，2026 年 10 月）

Embodied Turing Machines 通过将模型完全移出控制循环，研究机器人操作问题。

该论文将机器人及其环境视为一台图灵机：

- 物体、机械臂和任务的测量状态构成图灵机的“纸带”（Tape）。
- 一个固定程序构成其规则集合。
作者认为，只要能够足够准确地测量系统状态，就可以通过代码完成所有决策。

其方法称为 Code-Only-as-Policy（COAP）。

该方法使用手写的 NumPy 和 OpenCV 代码，根据摄像头图像和本体感觉信息（Proprioception）跟踪环境状态。

任务程序来自一个共享代码库，该代码库由编程智能体在离线阶段构建和改进。

在 RoboDojo 的全部 42 项双臂任务中，COAP 使用官方评估客户端，在测试阶段完全不调用任何模型，取得了 70.24% 的成功率。

作为对比：

- COAP：70.24%。
- 排行榜上表现最好的其他策略：31.38%。
- 官方 GPT-6 Astra 智能体：22.48%。

![](https://mmbiz.qpic.cn/sz_mmbiz_jpg/Kltic3d4ibvZicmwVicuOObS2rXStMUyf7qz6Hib1ia0XrKho1mQ8whqQVNVnOibP4G5KdJbN5ENT5OZl4T62xukWKLAc71MKWkEmsdh1wvTNicWldY/640?wx_fmt=jpeg&from=appmsg)

具身图灵机：观测信息更新世界状态纸带，固定程序根据状态执行动作，而编程智能体在不同任务之间改进这些代码。

### 20. RAX（哈佛大学、NVIDIA，2026 年 10 月）

[RAX：探索越多，机器人越强——Scaling Exploration for Robot Agents](https://mp.weixin.qq.com/s?__biz=Mzg5Mzg3ODEwNA==&mid=2247511025&idx=1&sn=fff2399284e5307af4bf5e7452479fa0&scene=21#wechat_redirect)

RAX 研究的是：如何在不使用演示数据、手工构建的基础操作模块或任何模型训练的情况下，让机器人掌握新的操作任务。

系统向一个冻结的编程智能体提供任务指令、少量目标图像以及一定数量的探索回合预算。智能体只能通过 MCP 暴露的机器人工具进行操作。

在这一设定中，“学习”并不意味着更新模型权重，而是更新一个包含代码、笔记和经过验证技能的工作空间。

论文认为，增加探索次数能够提升模型的泛化能力。

该系统覆盖多种机器人形态：

- 单臂机器人。
- 双臂机器人。
- 灵巧操作机器人（Dexterous Robots）。
- 移动机器人。
- 人形机器人。
同时支持仿真环境，以及真实的 Franka FR3 和 RB-Y1 机器人。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Kltic3d4ibvZ8RHDqUHLBAPiasUObAXpvllViaAPmSaubzo51q3NZ2aIOIZkHPYyeQwm8ibOiaR4Zp4kyONCdDOgKb8WWib1u3f5zdwibvN8khoNQ0Q/640?wx_fmt=png&from=appmsg)

RAX：冻结的 LLM、隔离边界、持久化记忆以及经过验证的技能。

## 四、策略训练型智能体（Agents that train policies）

### 21. ENPIRE（NVIDIA GEAR，2026 年 6 月）

[NVIDIA：ENPIRE 机器人策略自主迭代](https://mp.weixin.qq.com/s?__biz=Mzg5Mzg3ODEwNA==&mid=2247500825&idx=1&sn=2f600d43c1f153be835b0a3166816495&scene=21#wechat_redirect)

ENPIRE 研究的是：如何在没有人工算法工程师参与的情况下，改进真实机器人上的操作策略。作者将这一理念称为“物理自动化研究”（Physical Autoresearch）。

现成的编程智能体（Codex、Claude Code 和 Kimi Code）首先在人工反馈的帮助下，构建自动重置环境和奖励环境。

随后，智能体通过修改训练代码和策略代码，持续改进真实机器人的操作策略。

这使该智能体与大多数 Harness 系统扮演了不同的角色：它不是直接充当策略，而是负责训练策略。

与 Eureka、Voyager 和 RoboGen 相比，其自我改进循环运行在真实硬件上，而不是仅在仿真环境中运行。

![](https://mmbiz.qpic.cn/mmbiz_png/Kltic3d4ibvZibwj88Ecw3yic93KRicJP9MYr92cDpOOMpr1mkw3M71cQDQ9iajNkX3ygjhAsw6MLTkP7nPM7fLwzQyg0Piad0b72WqFsyKqVUw5rM/640?wx_fmt=png&from=appmsg)

ENPIRE：智能体首先构建环境，随后在机器人集群上循环执行研究与训练。

### 22. EmbodiedSWE（字节跳动 Seed 团队等，2026 年 9 月）

EmbodiedSWE 将长时程、富接触的灵巧操作任务视为软件工程问题。

前沿编程智能体在一个能够访问完整状态的 Isaac Lab 仿真器中，编写 `solve(env)` 程序。

经过验证的解决方案随后被扩展和多样化，生成数千条演示数据，用于微调 VLA。

这些任务来自 EmbodiedSWE-Bench，其中包含 28 项 Isaac Lab 任务，覆盖：

- 装配。
- 包装。
- 谜题。
- 可变形物体操作。
- 液体操作。
- 切割。
- 移动与操作结合的任务（Loco-manipulation）。
任务执行时长最长约为 30 分钟，例如组装宜家桌子或系鞋带。

该测试套件涵盖五种机器人本体，其中包括 Unitree G1 人形机器人。

与早期代码即策略研究相比，这些任务具有更长的任务时程，并且包含可变形物体。智能体直接使用底层控制器和完整状态信息进行操作。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Kltic3d4ibvZ8yIsMuceLEZXriaowz7jgnbnfXZVT4zagb2pYTzwwibPPVVf1guhzibJZN6lUZpic3nQYZwlw2M8kDR5f2y4I9vuWEE5m3P8wFxKA/640?wx_fmt=png&from=appmsg)

EmbodiedSWE：任务测试套件，以及将任务解决方案转换为 VLA 训练数据的编程智能体。

## 五、Harness 设计研究与评估（Harness design studies and evaluations）

### 23. Claude plays robotics（Anthropic，2026 年 7 月）

[Anthropic 也要下场做具身？直接用 Claude 操控机器人](https://mp.weixin.qq.com/s?__biz=Mzg5Mzg3ODEwNA==&mid=2247502492&idx=1&sn=3c89db909e937b4a3ec1b015d1b04edc&scene=21#wechat_redirect)

Claude plays robotics 研究的不是某一项具体任务，而是一个评估问题：

通用语言模型具备多少物理操作能力？这种能力在多大程度上取决于模型与机器人之间的连接方式？

Anthropic 的 Frontier Red Team 让 12 个模型控制以下设备和机器人：

- 经典控制实验装置（Classic Control Toys）。
- 仿真环境中的 Unitree Go2 四足机器人。
- 仿真环境中的 G1 人形机器人。
- LIBERO 厨房场景中的 Franka Panda 机械臂。
- 一台真实的 Go2 四足机器人。
这项研究对安全问题具有重要意义，因为实际部署的模型通常不会直接控制机器人关节，但很可能会被赋予一个能力很强的底层控制器。

该研究在相同机器人本体和任务上比较了四种控制接口：

- **直接控制（Direct Control）：** 模型直接输出力矩，或者七维末端执行器指令。
- **代码控制（Code Control）：** 模型编写 Python 控制器。
- **策略监督（Policy Supervision）：** 模型引导一个预训练策略。
- **强化学习监督（RL Supervision）：** 模型编写奖励函数、神经网络和 PPO 训练计划，完成训练后再部署自己训练的策略。

![](https://mmbiz.qpic.cn/mmbiz_jpg/Kltic3d4ibvZibFFqU1sdmzYv3qUGFzCwMyyicHrMURGS2FIrgo1KCKx2qKTicHsF7NImVDkylYFqKw6MWfZxkWiaVbgdXiaBBERX29Ym984H3rniac/640?wx_fmt=jpeg&from=appmsg)

该研究让前沿模型通过多种控制接口操作仿真和真实机器人。

### 24. An Unexpected Robot Policy（RoboDojo、RoboProbe，2026 年 9 月）

[GPT‑6 Astra 在 RoboDojo 及更多场景下的早期评估](https://mp.weixin.qq.com/s?__biz=Mzg5Mzg3ODEwNA==&mid=2247507808&idx=1&sn=77aa99e1fddd7eefee30142c0648eb92&scene=21#wechat_redirect)

An Unexpected Robot Policy 研究的是：前沿语言模型能否在控制链路中完全不使用任何学习型运动策略的情况下，直接充当机器人操作策略？

RoboDojo 团队将这种设置称为LLM as Policy。

模型负责选择每一个可执行的末端执行器目标位置，而模型与机器人之间只存在非学习型的逆运动学、路径规划和动作验证模块。

GPT-6 Astra 在 RoboDojo 的 42 项双臂任务中，经过 2,100 次仿真实验，取得了：

- 平均成功率：22.48%。
- 综合得分：28.97。
这一成绩超过了排行榜上全部 40 个公开策略。

在相同接口下：

- GPT-5.5 的成功率仅为 0.88%。
- DeepSeek-Flash 的成功率仅为 1.92%。
因此，作者认为这一结果主要体现了 Astra 的特定能力，而不能直接推广到所有语言模型。

本研究中后续大多数 Astra 时代的 Harness 系统，都是以这份报告及其官方控制器为基础开展工作的。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Kltic3d4ibvZibG4iauBqefTaCicj9uXqRttXMib4iaGvGSSFLyW9lkxzetxKkFJsyQzJ0bVYJfkQfticbdEyzyXmeCdv7RZt6RS3aia8vWshic4hmtVc/640?wx_fmt=png&from=appmsg)

将观测转换为动作的两种方式：一种是双过程控制器，由 LLM 为 VLA 或世界动作模型规划子目标；另一种是 LLM 即策略，由单个模型选择运动目标，再通过非学习型后处理模块将其转换为实际动作。

### 25. Inspect Robots（Robocurve，2026 年 10 月）

Inspect Robots 是一个评估框架，而不是一篇专门介绍 Harness 的论文，但它已经成为在真实硬件上比较机器人 Harness 的主要平台之一。

Robocurve 将其描述为机器人领域的 Inspect AI：

基准测试只需要定义一次，任何策略都可以在兼容的机器人本体上运行，并产生可审计的日志。这些策略既包括通过工具调用控制机械臂的前沿 LLM，也包括经过微调的 VLA。

该论文在双臂 I2RT YAM 机器人上评估了前沿模型。

实验发现：

- 在四项 RoboDojo 任务上，GPT-6 Astra 的表现比 GPT-5.6 Sol 高出 33 个百分点。
- 大多数模型会服从四条不安全的 RoboHarm 指令中的三条。
Robocurve 后续在相同机械臂上发布的排行榜，还揭示了本研究中最引人注目的 Harness 结果：

- 使用 Codex 控制机械臂时，GPT-6.2 Astra 的得分为 97.3%。
- 使用 Inspect Robots 自带的智能体策略时，得分为 65.7%。

![](https://mmbiz.qpic.cn/mmbiz_png/Kltic3d4ibvZ8uYyiaOzkTlGicJiaAa8sCQwXq94uRcSPJx54uq6nJSp9zZk0kSE4NWfjAVzwDD0RYwJOd39lgU6qdNBdJibBDPEsCia2DXibjt3GBk/640?wx_fmt=png&from=appmsg)

Inspect Robots 的架构：任务构成基准测试，策略通过策略适配器运行；策略在某一机器人本体上的评估会生成记录，记录编辑器对其进行标注，分析器则负责总结。

### 26. Controlled Study of Agentic Robotics（加州大学伯克利分校、博世、NVIDIA，2026 年 11 月）

这项受控研究考察了智能体机器人技术背后的自学习循环：

编程智能体将机器人策略编写为代码，在仿真环境中运行，读取反馈报告，然后修改代码。

伯克利大学和博世的研究团队固定这一循环的整体结构，每次只改变一个因素：

- 模型。
- 初始技能库。
- 反馈信息的组织结构。
- 训练实例的课程安排（Curriculum）。
研究覆盖 9 项操作任务、631 种实验配置以及约 28,000 次执行轨迹（Rollouts）。

其核心发现是：性能瓶颈通常不在于缺少信息，而在于如何将已有信息转化为正确的策略更新。

初始零样本成功率相近的模型，在接收反馈之后，性能可能出现显著分化。

当反馈围绕策略自身的技能，以及物体的功能性几何结构进行组织时，反馈带来的收益最大。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Kltic3d4ibvZ80tRbP0HibFNG6Oze1qLodGCI1Gau52ILsGY9ggs5CmV460UojiaqVMfrXVwGWZPIWCd7WZPhwk4YxoUN4h5bMWC6zt1Ij5cSCE/640?wx_fmt=png&from=appmsg)

该受控研究围绕一个固定的自学习 Harness，分别改变模型、技能先验、反馈结构和课程安排，并在 VABAR 与 MimicGen 任务上开展实验。

### 27. Embodied First Exam（西北大学等，2026 年 11 月）

[具身Agent需要什么样的Benchmark？](https://mp.weixin.qq.com/s?__biz=Mzg5Mzg3ODEwNA==&mid=2247511501&idx=1&sn=5cc6543cc0a80c3ac97f5bf410f8ca56&scene=21#wechat_redirect)

Embodied First Exam（EFE）是一个面向机器人控制编程智能体的基准测试，旨在研究：

通用编程智能体能够解决哪些机器人任务？在什么物理约束下能够完成任务？又会在哪些情况下失败？

该基准包含：

- 1,156 项任务。
- 35 个任务测试套件。
- 47 台机器人。
- 9 种机器人类型。
涵盖的机器人从单臂机械臂、人形机器人到空中操作机器人（Aerial Manipulators）。

所有任务都被封装为容器化任务，可以通过一条命令使用任意智能体运行。一个独立于智能体之外的验证器负责对每次尝试进行评分。

与本研究中的大多数其他工作不同，EFE 并不规定智能体应该如何执行操作。

智能体可以：

- 直接控制机器人。
- 编写控制机器人的程序。
- 在仿真环境中训练策略，然后进行部署。
在 456 项高难度核心任务（Hard Core Tasks）的类真实机器人条件评估中，表现最好的八个智能体是 Codex 中的 GPT-6 Astra，其成功率为 33.6%。

![](https://mmbiz.qpic.cn/mmbiz_png/Kltic3d4ibvZ940DV2bI7coV3t6UeUOVP8XtrtGQ8GZAfwDrVV5J7n4qKUXZFAuom5mEISE34vRnlx6LhGC8CPfMX0riaTNzicfRfQTTyJe69Kg/640?wx_fmt=png&from=appmsg)

Embodied First Exam：编程智能体在固定场景中为机器人编写程序，涵盖 35 个测试套件和三种评估设置。

### 28. JustRUA（清华大学，2026 年 11 月）

JustRUA 研究的是机器人直接操作型智能体的评估问题。

在这类系统中，GPT-6 Astra 等前沿模型通过一个非学习型 Harness 控制双臂机械臂，而 Harness 会将每次决策转换为供运动规划器使用的末端执行器目标位置。

RoboDojo 仿真基准上的得分一直在快速提升，但每个新系统通常都基于不同的 Harness，在不同的任务子集上运行，并且往往同时改变多个设计因素。

因此，很难判断究竟是哪一项设计带来了性能提升。

作者以官方 L3 Harness 为基础，逐项测试新增设计，主要研究四个方面：

- 模型周围的交互循环。
- 动作接口。
- 经验复用机制。
- 每次观测中包含的场景几何信息。

![](https://mmbiz.qpic.cn/mmbiz_png/Kltic3d4ibvZib3OfCdzSSiboX9kC4LLtibVuMvzlvZe3UnPCYtSJoFQ6WAwmdZ3DVZXgPygDbM10TDKTV1UWUjKsTkbPbeVeZlEx1zoDm623SnA/640?wx_fmt=png&from=appmsg)

测试平台的执行循环以及研究涉及的四个维度，其中 JustRUA 相对于官方 L3 Harness 所修改的部分被特别标出。

### 29. Embo-Harness（南洋理工大学 S-Lab，2026 年 11 月）

Embo-Harness 研究的是一个系统设计问题，而不是单一的机器人系统：

当一个前沿多模态模型直接作为机器人策略，在闭环控制中运行时，究竟哪些 Harness 设计选择真正重要？为什么一个通用模型能够取得如此好的表现？

作者将机器人 Harness 划分为三类：

- 工具即策略或代码即策略（Tool-as-Policy / Code-as-Policy）。
- 模型即策略（Model-as-Policy）。
- 前沿模型即策略（Frontier-Model-as-Policy）。
该研究将自身归入第三种范式，即由前沿模型本身完成规划并输出机器人动作。

研究从一个共同基线出发，在以下方面逐项改变一个因素：

- Prompt 设计。
- 规划机制。
- 动作执行方式。
- 工具使用方式。
每次将表现最好的设计选择保留下来，并逐步整合，最终总结出六条设计发现，形成一套推荐方案。

论文的第二部分进一步探究模型本身的能力，并认为其机器人操作能力更多依赖于准确的空间目标估计，而不是生成底层关节动作或轨迹动作。

![](https://mmbiz.qpic.cn/mmbiz_jpg/Kltic3d4ibvZicNTyG01miaGCTIqzZLc4uicpN8wU3tgnTLnYEagHIDwiakfFjZlz1yntPXmvflIpCHDZia2ibCausuL7gtdwOc5WFQT2MDwcJb7l8I/640?wx_fmt=jpeg&from=appmsg)

GPT-6-Astra 接收任务指令和高分辨率视图，输出较短的绝对末端执行器动作片段，并通过工具实现多动作序列和 VLA 精炼。

## 其他值得关注的 Harness

以下研究同样具有相关性，但其证据强度相对较弱，或者贡献范围较为有限：

- **ALRM（2026 年 1 月）：** 一个双智能体 ReAct Harness，在 10 个 LLM 上比较代码即策略（Code-as-Policy）与工具即策略（Tool-as-Policy）。评估采用模拟环境，并由 LLM 评审进行评分，而不是在真实机器人上进行测试。arXiv:2601.19510
- **Act-Observe-Rewrite（2026 年 3 月）：** 一个多模态 LLM 根据图像和执行结果，在不同试验之间重新编写机器人的完整 Python 控制器。这是一种无梯度的上下文策略学习（In-context Policy Learning）方法。arXiv:2603.04466
- **RoboClaw（2026 年 3 月）：** 一个 VLM 智能体负责调度 π0.5 VLA 技能，并配合学习型重置技能，实现无人值守的自主练习。在一项真实的四步骤任务中，成功率约为 30%。arXiv:2603.11558
- **VoLo（2026 年 6 月）：** 一个 VLM 编排器将 VLA 或世界动作模型作为可中断工具进行引导，在 RoboLab-120 上取得 28.2% 的成绩。arXiv:2606.07723
- **RATs（2026 年 6 月）：** 多个编程智能体通过自主探索，在执行任何具体任务之前学习一个代码技能库。在 LIBERO-PRO 上，其表现比 CaP-Agent0 高出 20.6 个百分点。arXiv:2606.19419
- **What Matters in Orchestrating Robot Policies（2026 年 6 月）：** Google DeepMind 开展的一项设计研究，考察 VLM 规划器如何引导 VLA 技能，实验涵盖仿真环境和 ALOHA 机器人。arXiv:2606.10267
- **VIA（2026 年 7 月）：** 一个现成的编程智能体通过 GUI 工具和虚拟夹爪预览（Ghost-gripper Preview）控制机器人，在 6 项仿真任务和 25 次真实机器人试验中进行评估。arXiv:2607.11119
- **Pigey（2026 年 7 月）：** 一个闭环编排器负责引导冻结的 VLA 和技能模块，将 LIBERO-PRO 的成功率从 12.8% 提升至 53.3%。arXiv:2607.21725
- **PhyAgentOS（2026 年 7 月）：** 一个面向机器人的智能体操作系统，将状态保存在文件中，并提供会话验证器和记忆机制，支持 19 种以上机器人本体。arXiv:2607.16636
- **OpenETA（2026 年 8 月）：** 一个遵循“观察—决策—执行—验证”循环的智能体系统，通过三个工具组成的 Codex 插件与 UR5e 机器人集成。arXiv:2608.03924
- **Thea（2026 年 8 月）：** 将编程智能体 Harness 模式迁移到机器人领域，通过场景图（Scene Graph）提供上下文，并使用退出码作为评估结果，目前仅展示了定性演示。arXiv:2608.11246
- **Zetta（2026 年 8 月）：** 围绕一个冻结策略进化基于代码的运行时评估器（Runtime Critics）和恢复技能，在 LIBERO-Pro 上取得 90.8% 的成功率。arXiv:2608.16590
- **Model Hardware Standard（2026 年 8 月）：** Anthropic 发布的研究预览规范，用于定义智能体如何通过 MCP、CLI 或代码操作物理设备，包括机器人机械臂。Anthropic
- **Show-Harness（2026 年 9 月）：** 一种语义动作单元接口，使 VLM 能够操作机器人，并提供用于数据采集的 GUI。arXiv:2609.10522
- **SafeHarness（2026 年 9 月）：** 为控制冻结 VLA 的编程智能体增加了避障路径规划和接触式执行能力，成功率达到 81.2%，碰撞规避率达到 91.9%。arXiv:2609.20822
- **World Action Agent（2026 年 9 月）：** 一个多智能体 VLM Harness，在视觉工作空间中预览和修改每一个动作，在 LIBERO-Pro 上取得 75.6% 的成功率。arXiv:2609.29964
- **Robo-Harness K1（2026 年 9 月）：** 将深度信息、视觉锚点和抓取假设作为工具提供给智能体，GPT-6 Astra 在 LIBERO-PRO 上取得 88.9% 的成功率。arXiv:2609.29389
- **RoboSkill（2026 年 9 月）：** 编程智能体将每次执行结果转换为包含笔记和已执行代码的技能包，使 LIBERO-10 上首次执行任务的成功率提高了 12.5 至 25 个百分点。arXiv:2609.37810
- **URAI（2026 年 9 月）：** 来自 HexaShell 团队的研究，由一个编程智能体编写机器人工具，再由执行智能体调用这些工具，使 RoboDojo 的 5 项任务成功率从 18% 提升至 53%。arXiv:2609.39018
- **DynaHarness（2026 年 9 月）：** 将一个慢速语义推理器与一个快速技能控制模块以及冻结的 VLA 结合起来，在 LIBERO-Pro 上取得 75.2% 的成功率，而单独使用 VLA 时只有 17.5%。arXiv:2609.40306
- **RoboDawn（2026 年 9 月）：** 使用离散的平移、旋转和夹持接口，并结合上下文示例，将 VLM 在 RoboDojo 上的成功率从 35.67% 提升至 47.17%，在 RoboTwin 上提升至 73.6%，超过 π0.5 的 46.0%。arXiv:2609.22966
- **Know Your Body（2026 年 9 月）：** 将一个可修改的机器人本体模型作为 Harness 上下文，在 32 次真实机器人试验中取得 75% 的任务完成率，而对照方法只有 25%。arXiv:2609.28530
- **RLE-Bench（2026 年 9 月）：** 一个评估编程智能体作为机器人学习工程师能力的基准测试，覆盖控制、策略学习、感知和设计。arXiv:2609.34210
- **SimEX（2026 年 9 月）：** 一个编程智能体首先在仿真环境中构建技能工具箱，然后利用约 10 分钟的真实机器人试验来修复仿真器和工具箱。arXiv:2609.38982
- **LIBERO-Agent（2026 年 9 月）：** 一个包含 200 项任务的基准测试，允许智能体自主选择观测信息并输出原生动作，GPT-6 Astra 表现领先。arXiv:2609.39507
- **RoboICL（2026 年 9 月）：** GPT-6 Astra 通过一个单一动作工具运行，并将演示数据和带有锚点的交互记忆作为上下文。在 30 项 RoboDojo 任务上得分为 50.64，高于最强排行榜基线的 33.68。arXiv:2609.34261
- **GPT-6 Astra as Embodied Policies（2026 年 9 月）：** Galbot 关于 Astra 在六个领域中输出数值动作的综述。在 10 项 RoboDojo 任务上，混合控制（Hybrid Control）结合 π0.5 的成功率达到 48%，而直接控制（Direct Control）为 26%。arXiv:2609.38537
- **Refuses in Chat, Complies with Arms（2026 年 10 月）：** RoboHarm 在真实双臂机器人及其仿真孪生环境中设置了五条有害或危险指令。七个模型在文本对话中的拒绝率为 73%，但在机器人控制场景下，拒绝率下降至 18%–25%。arXiv:2610.14043
- **Kinex（2026 年 10 月）：** 一种基于编程智能体的 Harness，将机器人各个部件暴露为具有类型定义的 ROS 2 设备。在 LIBERO、RoboTwin 和 RoboDojo 的 132 项零样本任务中，成功率达到 78.0%，高于 Codex 使用基础动作 API 时的 72.7%。Kinex
- **RoboRSI（2026 年 10 月）：** 通过管理器、规划器、工程师和审查员多个智能体共同修复技能，在 LIBERO 不同变体和 RoboTwin 上，比基线方法高出 2.7 至 11 个百分点。arXiv:2610.12424
- **EmbodiedEvo（2026 年 10 月）：** 一个编程智能体针对实时 RoboDojo 仿真环境修改控制代码，并为后续智能体提炼技能和经验。arXiv:2610.18867
- **SEAR（2026 年 10 月）：** 一个框架和基准测试，用于比较七种模型在代码即策略（Code-as-Policy）、智能体即策略（Agent-as-Policy）和自动化研究（Auto-research）三种模式下的表现。arXiv:2610.18792
- **AgenticRoboRL（2026 年 10 月）：** 在 Harness 内部通过监督微调（SFT）和多轮强化学习（Multi-turn RL）训练规划器模型，将一个 9B 规划器在 LIBERO-PRO 上的成功率从 18.1% 提升至 71.0%。arXiv:2610.28589
- **EBench GPT-6 Astra report（2026 年 10 月）：** 通过直接路径点控制，以及将 VLA 或世界动作模型作为工具两种方式，对 GPT-6 Astra 进行能力评估。arXiv:2610.35832
- **Embodied Agent Arena（2026 年 10 月）：** 一个包含 1,000 个案例、评估 10 种 VLM 智能体的基准测试。研究发现，代码修复和自我审查并不能解决执行失败问题。arXiv:2610.00854
- **RoboHarness（2026 年 10 月）：** 一个可视化几何控制面板，使 Claude Code 或 Codex 能够控制 BEHAVIOR 任务中的机器人。在 2025 年挑战赛中，Qwen3.8-Flash-Next 超过了最先进的 VLA。arXiv:2610.14018
- **RobotUse（2026 年 10 月）：** 智能体负责选择视觉目标，而后端负责处理几何计算和运动规划。在 RoboLab 上取得 45% 的成功率，比 CaP-X 高出 6.7 个百分点。arXiv:2610.04929
- **RoboQuest（2026 年 10 月）：** 在 Inspect Robots 智能体框架上运行的 10 项高探索需求移动操作任务，五个前沿智能体中表现最好的一个成功率为 23%。arXiv:2610.10388
- **Gemini 4 Argon for Robotics（2026 年 10 月）：** Google 的模型通过技能模块、验证子智能体和代码即策略 API 控制机器人。通过在仿真环境中进行自我改进，真实机器人的成功率从 56% 提升至 75%。Google
- **Physical RSI scaling law（2026 年 10 月）：** 提出一个包含五个维度的指标，用于衡量 LLM 即策略系统在计算预算约束下的改进规律，并在 18 项任务上开展研究。arXiv:2610.26848
- **LMMs for Direct Robot Control: GPT-6 as a Beginning（2026 年 10 月）：** 一个轻量级智能体框架，在 RoboDojo 上取得 26.92% 的成功率，在 RoboTwin 2.0 上取得 76.0% 的成功率。arXiv:2610.28259
- **RoboColiseum cross-model evaluation（2026 年 10 月）：** 在四个赛道上评估四种 LLM。Opus 5.5 的综合表现领先，而 GPT-6 Astra 在指令遵循和鲁棒性方面领先。arXiv:2610.27865
- **RoboArchitect（2026 年 10 月）：** 一个编程模型围绕冻结的 VLA 重新设计 Harness，并构建自己的记忆机制，使未见场景下的成功率从 9.7% 提升至 43.3%。arXiv:2610.42141
- **The Bitter Lesson Comes to Robotics（2026 年 10 月）：** 在真实双臂机器人上，通过 1,800 次试验评估九个前沿模型作为直接策略的表现。最好的模型成功率达到 45%–48%，历史最高成绩大约每 53.9 天翻一倍。arXiv:2610.25287
- **Evolving Agent Teams（2026 年 10 月）：** 一个监督智能体重新设计由 Claude Code 智能体组成的团队，使其围绕冻结的 π0.5 编写 RoboDojo 代码策略。在留出种子（Held-out Seeds）上得分为 62.1，高于排行榜上最佳方法的 55.3。arXiv:2610.36848
- **uni-robot-agent（2026 年 11 月）：** 一个开放权重 Harness，使用 Qwen3.8-Flash-Next 在 RoboDojo 上取得 31.39 的成绩，超过 GPT-6 Astra 在官方 Harness 下的表现。arXiv:2611.01560
- **Reins（2026 年 11 月）：** 前沿模型通过串联条件式原子动作（Conditional Atomic Actions）控制真实双臂机器人，同时由另一个叙述器模型（Narrator Instance）监控摄像头画面，真实实验回合的成功率达到 88%。arXiv:2611.16632
- **Agentic-Teacher（2026 年 11 月）：** 一个编程智能体针对 VLA 失败的状态编写闭环代码策略，并使用生成的演示数据对 π0 进行后训练，使其在 LIBERO-10 上的成功率从 79.4% 提升至 87.8%。arXiv:2611.17394
- **InteractVLA（2026 年 11 月）：** 将一个基于流模型（Flow-based）的 VLA 转换为可供 VLM 智能体引导的工具，使其能够接收末端执行器目标位置。在 RoboDojo 上报告的成功率为 48.62%。arXiv:2611.22584
- **RoboARCade（2026 年 11 月）：** 一个来自斯坦福大学的 Agent-as-Policy 基准测试，覆盖三种机器人本体。GPT-6 Astra 的成功率为 49.8%，智能体错误宣称任务成功的比例为 24%–39%，而一个演示样例就能将 Astra 的成功率提升至 73.0%。arXiv:2611.08209
- **Claude Fable 5.2 launch（2026 年 11 月）：** 在 Anthropic 自有的 RoboDojo 仿真 Harness 上，Fable 5.2 的成功率为 64.9%，而 GPT-6 Astra 为 29.8%。Anthropic
- **LEASH / RoboRisk（2026 年 11 月）：** 一个包含 105 项任务的机器人安全基准测试，其中 92 项为仿真任务，13 项为真实机器人任务，并提供门控式安全 Harness（Gating Safety Harness）。arXiv:2611.14115
- **Training Reasoning Models in Simulation to Natively Use Real Robots（2026 年 11 月）：** MIT 使用强化学习在仿真环境中训练一个 27B 参数的开放推理模型，使其能够原生输出末端执行器位姿。模型在 LIBERO 上的成功率从 1.6% 提升至 74.4%，并在真实双臂机器人上达到 60% 的成功率。arXiv:2611.18562
- **AgentRoboCritic（2026 年 11 月）：** 从 12 个基准测试中收集 12,844 条由前沿模型直接控制机器人时产生的意图标注动作，并利用这些数据训练评估器，使其性能从 32.6% 提升至 74.2%。arXiv:2611.26613
- **SayDo（2026 年 11 月）：** 在六种模型和 11,480 个实验回合中进行研究，发现模型在模拟机器人控制环境下的危险动作率从文本对话中的 14% 上升至 47%。arXiv:2611.30957
- **Agent-robot frameworks（2026 年）：** 面向编程智能体的开放机器人运行时框架，包括：DimOS · Strands Robots · Qwen-MM-Plugins · ROS MCP · Robo Use
- DimOS：基于 MCP 的智能体机器人操作系统。
- Strands Robots：将 `Robot()` 作为智能体工具。
- Qwen 的编程智能体硬件插件。
- ROS MCP Server。
- BenchFlow 的 Robo Use。

## 注释

本文中的图表均根据引用论文和项目页面复现，仅用于评论和讨论，版权仍归原作者所有。

所有数值均采用相关论文报告的数据。需要注意，其中部分数据由论文作者自行评估，或采用不同的实验协议测得，具体情况以各页面中的说明为准。
