---
title: 德勤 物理 AI 实验室 —— 资料库总索引
type: project-index
created: 2026-12-29
updated: 2026-12-30
tags: [德勤, 物理AI, physical-ai, 具身智能, 仿真, 数字人, 索引]
scope: /root/vault/1-Projects/德勤/物理AI实验室/
total: 62
---

# 🧪 德勤 物理 AI 实验室 —— 资料库总索引

> **建立背景**：德勤已成立 **物理 AI 实验室**（何大人 2026-12-29 告知）。此前物理 AI 相关内容散落在 `2-Areas/公众号文章/` 与 `2-Areas/AI-Agent-研究/`，现已**统一归口**本目录，便于后续持续归类与检索。
> **本次动作**：真迁移（`git mv`，保留文件历史），全库引用同步修正（87 个文件），**未留副本**。

## 目录结构

```
德勤/物理AI实验室/
├── README.md            # 本页（总索引 + 收录标准 + 归档规则）
├── 公众号文章/           # 29 篇原始文章存档（原文 + 本地化图片）
├── 研究笔记/             # 33 篇核实笔记（事实卡 + 德勤落点 + 口径纪律）
└── 报告/                 # 交付物（预留；现有 NemoClaw Physical AI 提案见 ../NemoClaw-Physical-AI/报告/）
```

## 收录标准（什么算物理 AI）

| ✅ 收 | ❌ 不收（留在 `2-Areas`） |
|---|---|
| 具身智能 / 机器人本体 / 机械臂 / 灵巧手 | 纯 Agent / Harness / 记忆 / Skill / 提示词 |
| 物理引擎 / 仿真 / sim2real / 域随机化 / 训练场 | 纯软件工程 / 编程语言 / 文档处理 |
| 数字人 / 3D 资产生成 / 3DGS / 物理世界重建 | 通用知识库 / 本体 / 办公自动化 |
| CAD / 工业设计 / 数字孪生 / 场景包 | PPT / 简历 / 求职 / 股票 |
| **Agent 驱动的专业软件自动化**（CAD / Blender / 仿真器） | 纯 Agent 框架选型（除非直接服务物理 AI 落地） |

> **判定优先级**：命中"物理世界"（物体 / 空间 / 力 / 传感器）即收；纯"信息世界"不收。
> **边界案例**：3D 引擎/渲染类（Vork、Forma、Sculta）虽非机器人，但它们是**物理世界资产的生成与验证底座** → 收。

---

# 📂 分类索引（64 篇）

## A · 具身智能与机器人本体（6 篇）

| 文件 | 一句话 |
|---|---|
| [Google 具身 Agent 方案](公众号文章/2026-11-19 - Google 开源了具身 Agent 方案：把大模型、仿真和真机连起来.md) | 大模型 + 仿真 + 真机三段打通 |
| [Robot Harnesses 29 项盘点](公众号文章/2026-11-28 - Robot Harnesses：盘点 29 项前沿探索.md) | 具身 Harness 全景 |
| [具身智能入门（Datawhale）](公众号文章/2026-11-30 - 具身智能入门！Datawhale出品从零到部署.md) | 中文工程教程体系 |
| [宇树 RobotSkills](公众号文章/2026-12-13 - 宇树开源机器人 Skills：让 Codex、Claude Code 直接控制机器人.md) | 官方机器人技能库 |
| [机器人训练为何又卷仿真](公众号文章/2026-12-16 - 机器人训练，为什么又开始卷仿真了？｜甲子光年.md) | 仿真路线回潮的行业判断 |
| [潜界 Versal](公众号文章/2026-12-25 - 仅用开源数据打穿具身预训练，潜界开源Versal，给Agent一双听话的「手」.md) | 跨本体预训练 + 通用动作接口 |

**研究笔记**：[Robot Harnesses 29 项盘点](研究笔记/2026-11-30 - Robot Harnesses 29 项盘点 - 具身智能 Harness 格局与德勤执行器抽象层借鉴.md) · [Datawhale 具身教程](研究笔记/2026-11-30 - Datawhale Dive into Embodied AI 开源教程 - 具身智能中文工程教程体系与德勤 Physical AI 借鉴点.md) · [Antigravity Robotics Plugin](研究笔记/2026-12-15 - Google Antigravity Robotics Plugin - 具身 Agent 的技能化封装与德勤 Physical AI 落点.md) · [Unitree RobotSkills](研究笔记/2026-12-16 - Unitree RobotSkills - 宇树官方机器人技能库（SKILL 规范 × 拒绝语义 × MCP 导航 × 哈希锁经验库）与德勤 Physical AI 落点.md) · [Versal 通用动作接口](研究笔记/2026-12-26 - 潜界 Versal 通用动作接口 - 跨本体预训练 + 异步双系统 + Learning from Agent Corrections 与德勤 Physical AI 借鉴点.md)
## B · 物理引擎与仿真（7 篇）

| 文件 | 一句话 |
|---|---|
| [Isaac Sim 6.2 仿真农场](公众号文章/2026-12-14 - 用 NVIDIA Isaac Sim 6.2 创建面向智能农机模型训练的仿真农场.md) | 智能农机训练场 |
| [开源虚拟工厂](公众号文章/2026-12-24 - 开源虚拟工厂，让工业 AI 提前完成仿真测试.md) | 工艺因果仿真 + 故障注入 |
| [MotrixSim 1.1](公众号文章/2026-12-25 - 拧灯泡、摸盲文、挤海绵...MotrixSim 1.1 超能进化：刚柔泥都能训.md) | 刚体 + 柔性体 + 视触觉三件套 |
| [WorkBuddy + SupOS](公众号文章/2026-11-30 - WorkBuddy + SupOS：一句话生成 3D 工厂，还能接上现场数据.md) | 3D 工厂接真数据 |
| [Vork](公众号文章/2026-12-04 - Vork，一个专门为 AI Agent 打造的 3D 引擎，用 Rust 和 GPU 让 AI 自己做动画、渲染视频.md) | Rust + GPU 的 Agent 专用 3D/VFX 引擎 |
| [NVIDIA Narcissus](公众号文章/2026-12-18 - NVIDIA开源Narcissus：从任意视频为任意机器人构建仿真环境，让智能体在从仿真到现实的迁移中演进.md) | 视频→可执行数字孪生；真机日志回灌校准 |
| [OpenAI Astra 3D 空间音频](公众号文章/2026-12-31 - 刚刚，OpenAI曝光新玩法：一段描述让GPT-6.3 Astra包揽3D全套音效.md) | 干声分离 × HRTF 双耳渲染；Astra 自己听自己返工 |

**研究笔记**：[OpenAI Astra 3D 空间音频](研究笔记/2026-12-31 - OpenAI GPT-6.3 Astra 3D 空间音频生成（干声分离 × HRTF 双耳渲染 × 卷积混响 × 感知返工闭环）与德勤 Physical AI 落点.md) · [Narcissus](研究笔记/2026-12-30 - NVIDIA Narcissus - 任意视频到任意机器人的可执行数字孪生（五阶段门禁 × 九类硬件扰动 × 真机反馈双循环）与德勤 Physical AI 落点.md) · [MotrixSim 1.1](研究笔记/2026-12-29 - MotrixSim 1.1（Motphys）- 刚柔泥三件套齐活的物理引擎与德勤 Physical AI 落点.md) · [SimFactory 虚拟工厂](研究笔记/2026-12-24 - SimFactory（HoneyMeta）开源虚拟工厂 - 工艺因果仿真 × 真协议 × 五级故障注入 × ground-truth 标签与德勤落点.md) · [Talos Engine](研究笔记/2026-12-22 - Talos Engine（Cadarn）- Rust 写的 AI 原生游戏与训练仿真引擎（Argus 可见性层 × 确定性验收 × 数字孪生插件）与德勤落点.md) · [WorkBuddy + supOS](研究笔记/2026-12-02 - WorkBuddy + supOS - AI 生成 3D 工厂如何接上真数据（场景包契约 + UNS 统一寻址）.md) · [Vork](研究笔记/2026-12-22 - Vork（Voyager）- Rust 写的 AI Agent 专用 3D VFX 渲染引擎（可证伪验收 × 场景即代码 × 基准诚实披露）与德勤落点.md)
## C · 数字人与 3D 资产（10 篇）

| 文件 | 一句话 |
|---|---|
| [Blueprint 草图→3D 房子](公众号文章/2026-11-27 - 我如何把任何草图变成一个你可以走进去的3D房子.md) | 草图到可参数化空间 |
| [AI 工作室进 Blender](公众号文章/2026-12-02 - 1.5K Star！把整个 AI 工作室塞进 Blender：这个开源插件彻底重做了 3D 工作流！.md) | Blender 内 AI 工作流重做 |
| [Agent 专用 3D 建模引擎](公众号文章/2026-12-04 - Agent 专用的 3D 建模引擎！开源不到 24 小时就斩获 3.2K Star！.md) | 面向 Agent 的建模引擎 |
| [Forma 无头 3D 引擎](公众号文章/2026-12-05 - Forma：1.7 MB Rust 无头 3D 引擎，让 AI 建模不再瞎猜边编号.md) | 1.7MB Rust 无头 3D |
| [AI 3D 复盘](公众号文章/2026-12-18 - 烧了几十亿 Token，我才搞懂 AI 3D。.md) | 3D 生成的成本与边界 |
| [GNM 数字人头部引擎](公众号文章/2026-12-23 - 谷歌扔出王炸：3D 数字人头部引擎开源，第一天冲顶 GitHub 热榜.md) | 谷歌参数化数字人 |
| [Gameable 3DGS 数字人编辑](公众号文章/2026-12-28 - Gameable 动态高斯数字人编辑系统 - 把 3DGS 数字人像传统 CG 模型一样在浏览器里直接编辑.md) | 浏览器里像传统 CG 一样编辑 3DGS |
| [DM1-Flash](公众号文章/2026-12-28 - 原力灵机推出新一代具身智能模型 DM1-Flash：推理与灵巧操作融合于同一个模型.md) | 推理 + 灵巧操作统一进 5B |
| [Rust + WebGPU 工业级 3D](公众号文章/2026-11-11 - 网页直接跑工业级建模？Rust与WebGPU重构3D.md) | 浏览器内工业级 3D |
| [Visualize 3D 原理图](公众号文章/2026-12-10 - Codex + Visualize，画3D原理图真的猛.md) | 3D/2D 原理可视化课件 |

**研究笔记**：[Apple HALO](研究笔记/2026-11-17 - Apple HALO - 感知式人形机器人全身动作（纯仿真数据 + 零样本 sim2real 91%）与德勤 Physical AI 借鉴点.md) · [GNM 数字人](研究笔记/2026-12-21 - GNM（Google）- 生成式人体参数化模型生态（GNM Head × GNM Prediction）与德勤 Physical AI 落点.md) · [GNM Body 更新](研究笔记/2026-12-23 - GNM 更新（Google）- GNM Body (Preview) 已上线（37,105 顶点 × 352 身份维 × 195 DoF）+ 热度翻倍 + 量化口径补齐（FLAME 0.748 vs 0.971 mm）与德勤落点修订.md) · [Gameable](研究笔记/2026-12-28 - Gameable 动态高斯数字人浏览器端编辑 - fork 治理 与空间分离 ADR 与德勤落点.md) · [Tripo H3.5](研究笔记/2026-12-23 - Tripo H3.5（VAST）- AI 3D 基座模型（素模真实几何 × Disciplined Detail × MCP 与成本规则全公开 × 生成即推断）与德勤落点.md) · [ActionMeshV2](研究笔记/2026-12-28 - Meta ActionMeshV2 - 视频到 4D（身份-姿态因子分解 + 128 形变节点稀疏运动空间 + 结构性防漂移）与德勤 Physical AI 借鉴点.md) · [DM1-Flash](研究笔记/2026-12-28 - 原力灵机 DM1-Flash - 推理与灵巧操作统一进 5B 单策略 与德勤 Physical AI 落点.md) · [World Labs Atlas](研究笔记/2026-12-12 - World Labs Atlas - 自回归视角合成统一 3D 重建与生成 与德勤 Physical AI 落点.md) · [Blueprint](研究笔记/2026-12-02 - Blueprint（Claude Code Skill）- 草图到可参数化 3D 房子 + Skills 生态的官方入口 npx skills.md) · [Forma](研究笔记/2026-12-06 - Forma - Rust 无头 3D 引擎（1.7MB）与德勤执行器契约 能力声明 产物 receipt 的落点.md) · [Visualize](研究笔记/2026-12-10 - Visualize - 3D-2D 原理可视化课件与德勤双盲独立审查 哈希锁验收范式.md) · [Anyone3D 三选一](研究笔记/2026-12-29 - Anyone3D、pixelcore、blender-anything 三选一 - Agent Skill 三件套的先装顺序与本机离线自测.md) · [PyRoki](研究笔记/2026-09-23 - PyRoki - UC Berkeley 机器人运动学优化工具包.md)
## D · 工程设计、CAD 与执行器契约（7 篇）

| 文件 | 一句话 |
|---|---|
| [AI Agent 画机械零件](公众号文章/2026-09-26 - AI Agent 开始画机械零件.md) | 文本 → 机械零件 |
| [CADCraft](公众号文章/2026-10-20 - CADCraft - 纯Rust开源CAD设计工具.md) | 纯 Rust CAD |
| [CAD 快速看图 Skill](公众号文章/2026-10-23 - 把CAD交给Agent，全新的CAD快速看图Skill来了.md) | 图纸理解 |
| [杨梅工业实践：图纸理解](公众号文章/2026-11-09 - 杨梅工业实践：图纸理解难题拆解和应对思路.md) | 工业图纸落地难点 |
| [solidworks-automation-skill](公众号文章/2026-11-25 - 2.7K Star！solidworks-automation-skill：机械工程师说句人话，SolidWorks 自己建模出工程图，做完还自己量尺寸挑错.md) | 桌面 CAD 自动化五件套验收法 |
| [AI CAD 图纸进 AutoCAD](公众号文章/2026-11-29 - AI 画的 CAD 图纸，终于能拿进 AutoCAD 改了.md) | 闭环到 CAD |
| [10 个 CAD AI Skill](公众号文章/2026-12-03 - 吃透这10个CAD AI skill，大神非你莫属.md) | CAD Skill 清单与凭据隔离 |

**研究笔记**：[solidworks-automation-skill](研究笔记/2026-12-03 - solidworks-automation-skill - Agent 驱动桌面 CAD 自动化与「工具成功≠任务成功」验收范式.md) · [10 个 CAD AI Skill](研究笔记/2026-12-04 - 10 个 CAD AI Skill 清单 + text-to-cad 多宿主中立路线与「门」式凭据隔离 - 德勤落点.md) · [CadAgent](研究笔记/2026-12-04 - CadAgent（FreeCAD 插件）分析 - ReAct 循环 × 快照回滚 × 分级质量门禁与德勤内核的同构与分歧.md) · [OmniCAD-Skill](研究笔记/2026-12-16 - OmniCAD-Skill - 证据驱动二维 CAD 制图与验收（OQA 三层证据 × 哈希绑定复核 × 交付物泄漏扫描）与德勤落点.md) · [SolidCraft](研究笔记/2026-10-28 - SolidCraft - 纯 Rust 参数化 3D CAD 与 MCP Agent 接入.md) · [Sculta 更新](研究笔记/2026-12-11 - Sculta 更新（改名 + B-rep + 数据刷新）与德勤落点修订.md) · [Pascal Editor](研究笔记/2026-12-06 - Pascal Editor - AI 原生建筑设计软件与德勤执行器契约落点.md) · [Scenario for Blender](研究笔记/2026-12-02 - Scenario for Blender - MCP 把生成式 AI 嵌进专业软件的范式（附 GitHub 核实与德勤借鉴点）.md) · [Scenario 源码拆解](研究笔记/2026-12-02 - Scenario for Blender 源码级拆解 - 本地 MCP Server 的六层工程实现.md)

---

# 📐 归档规则（以后我按这个执行）

1. **何大人转来的公众号链接** → 先判定是否物理 AI：
   - 是 → 抓取 → 存 `公众号文章/YYYY-MM-DD - 标题.md` → **在本页登记** → 视重要度再写一篇「研究笔记」到 `研究笔记/`（含事实卡 + 许可 + 德勤落点 + 口径纪律）
   - 否 → 存 `2-Areas/公众号文章/`
2. **研究笔记** → 一律进 `研究笔记/`，并在 frontmatter 保留 `article:` 指回对应原文。
3. **任何物理 AI 相关的交付物**（报告、PPT、截图）→ `报告/`。
4. **每条物理 AI 内容的落点摘要**写进本页「速查表」，保证老板问"这块我们抄了什么"时一页答完。
5. **口径纪律**：物理 AI 线不参与 Agent 框架选型（Hermes v0.14 仍是唯一框架，2026-06-29 决策）；引用厂商数字必标「自报值 + 口径条件」；许可问题一律先查 `6-System/standards/2026-12-04 - 开源许可红线查表（德勤商业交付前必查）.md`。

---

# ⚡ 速查表：每篇研究笔记的「德勤落点」（一句话）

| 笔记 | 落点 |
|---|---|
| Apple HALO | 仿真即数据引擎；训练时前缀条件化；环境数量边际曲线；**专有许可不可 fork** |
| Robot Harnesses 29 项 | 具身 Harness 格局 → 我们的执行器抽象层 |
| Datawhale 具身教程 | Sim2Sim 六大掉点根因 + 数值合同门禁（max_diff<1e-5） |
| Antigravity Robotics Plugin | 具身 Agent 技能化封装；**宿主绑定不可照搬** |
| Unitree RobotSkills | SKILL 规范 + 拒绝语义 + MCP 导航 + 哈希锁经验库 |
| Versal 通用动作接口 | 跨本体预训练 + 异步双系统 + 从 Agent 纠错中学习 |
| MotrixSim 1.1 | **接触精度 p95 = 仿真可信度分级模板**；域随机化覆盖表；故障归因手册 |
| NVIDIA Narcissus | **harness = playbook + 工具包 + 自动门禁**（消融 0/5→5/5）；九类硬件扰动 × 共享 guard；真机日志回灌 110mm→4.1mm；⚠️ **代码尚未发布** |
| OpenAI Astra 3D 空间音频 | **听觉 = 物理 AI 第二双眼**；干声纪律=资产分层契约（新增「声学作弊」红线）；**感知返工闭环 = harness 感知侧**；参数化声学资产包 + 声学规格模板 |
| SimFactory 虚拟工厂 | 工艺因果仿真 + 五级故障注入 + ground-truth 标签 |
| Talos Engine | Argus 可见性层 + 确定性验收 + 数字孪生插件 |
| Vork | 可证伪验收 + 场景即代码 + 基准诚实披露 |
| WorkBuddy + SupOS | 场景包契约 + UNS 统一寻址（3D 工厂接真数据） |
| GNM / GNM Body | 数字人底座扩到全身+手+表情同一 rig；FLAME 非商用 → GNM 可商用 |
| Gameable | fork 治理 + 空间分离 ADR（3DGS 编辑器） |
| Tripo H3.5 | 生成即推断 → 观测区 vs 推断区；MCP 接入范式 |
| ActionMeshV2 | 视频到 4D 的因子分解 + 防漂移 |
| DM1-Flash | 推理与灵巧操作统一进 5B 单策略 |
| World Labs Atlas | 自回归视角合成；**covisibility = 观测区 vs 推断区** |
| Anyone3D 三选一 | 审批闸门 + revision 绑定；可编辑 blend + 建模口腔 |
| PyRoki | 机器人运动学优化工具包 |
| Blueprint / Forma / Sculta / Pascal Editor | 执行器契约：能力声明 / 产物 receipt / 快照回滚 / 确定性验收 |
| solidworks-skill / 10 个 CAD Skill / CadAgent / OmniCAD / SolidCraft | 「工具成功≠任务成功」五件套；证据分层；凭据隔离；门禁 |
| Scenario for Blender ×2 | MCP 嵌专业软件的六层工程实现 |
| Visualize | 双盲独立审查 + 哈希锁验收（范式第五例） |

---

# 🔗 关联

- 上级索引：[[1-Projects/德勤/README|德勤项目资料库]]
- 交付物：[[1-Projects/德勤/NemoClaw-Physical-AI/报告/2026-06-26_pptx_NemoClaw Physical AI Consulting Proposal|NemoClaw Physical AI 咨询提案]]
- 许可红线：[[6-System/standards/2026-12-04 - 开源许可红线查表（德勤商业交付前必查）|开源许可红线查表]]
- 通用研究（留在 Areas）：[[2-Areas/AI-Agent-研究/index|AI-Agent 研究索引]]

**维护者**：何大人 + 小助
**建立时间**：2026-12-29
