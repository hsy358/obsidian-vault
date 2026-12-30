---
title: NVIDIA Narcissus —— 任意视频到任意机器人的「可执行数字孪生」（五阶段门禁 × 九类硬件扰动 × 真机反馈双循环）与德勤 Physical AI 落点
date: 2026-12-30
type: research-note
tags: [physical-ai, real-to-sim, sim2real, digital-twin, mujoco, robot-learning, harness, deloitte, nvidia]
source: 公众号「SourceMind」2026-12-18 12:44《NVIDIA开源Narcissus：从任意视频为任意机器人构建仿真环境，让智能体在从仿真到现实的迁移中演进》
article: /root/vault/1-Projects/德勤/物理AI实验室/公众号文章/2026-12-18 - NVIDIA开源Narcissus：从任意视频为任意机器人构建仿真环境，让智能体在从仿真到现实的迁移中演进.md
paper: arXiv:2612.26114 [cs.RO] v1 (2026-12-16)
project_page: https://jin-cao-tma.github.io/narcissus/
repo: https://github.com/robota-ai/robota
status: 已核 arXiv 全文（HTML 正文）+ 项目页 + GitHub API（仓库/许可/目录结构 2026-12-30 实读）；**代码尚未发布**，本机无 GPU 无真机，未实跑
---

# 一、事实卡（2026-12-30 逐项核实）

| 项 | 值 | 核实来源 |
|---|---|---|
| 论文 | *Narcissus: Any-Video, Any-Robot Real-to-Sim for Sim-to-Real Agent Evolution* | arXiv:2612.26114 [cs.RO]，v1 提交 2026-12-16 |
| 作者 | Jin Cao、Wenkun He、Shixun Huang、Haonan Ge、Yunze Liu\*+、Jing Wang\*+、Yunong Liu、Peter Yichen Chen、Zhen Dong、Yuke Zhu、Linxi "Jim" Fan、Song Han、Han Cai\*（**NVIDIA**） | 论文首页 + 项目页（+ Project Lead，\* 通讯作者） |
| 一作背景 | 曹晋（Jin Cao）：UT Austin 一年级博士生（导师 Qixing Huang / Georgios Pavlakos），NVIDIA Efficient AI 挂名（host: Song Han），研究 Real-to-Sim & Embodied Robot Agents | jin-cao-tma.github.io 个人页 |
| 项目页 | https://jin-cao-tma.github.io/narcissus/ | 已实读（含未剪辑真机视频） |
| 代码仓库 | **https://github.com/robota-ai/robota**（Robota Family 总仓：`narcissus/` + `robota-pd/` + `robota-rsi/` + `robota-embed/`） | GitHub API 2026-12-30 |
| 许可 | **仓库根 Apache-2.0**（LICENSE 11358 字节，标准 Apache 2.0）；**但 `narcissus/` 目录目前只有 `README.md` + `assets/`，无任何代码** | `api.github.com/repos/robota-ai/robota` + `/contents/narcissus` |
| 论文许可 | arXiv 默认许可（*arXiv.org perpetual non-exclusive license*，**非 CC-BY**） | arXiv HTML 页脚 |
| ★/fork/issue | **281 / 10 / 2** | GitHub API 2026-12-30 |
| 建仓 / 最后推送 | 2026-12-08 / **2026-12-30 06:46Z**（= 本篇归档当天仍在推） | GitHub API |
| 依赖栈 | **MuJoCo**（CPU/GPU）+ OpenGL（快物理）· **Blender Cycles / NVIDIA Omniverse RTX**（离线路径追踪）· **GPT-6.2 Astra**（编程模型）· **π0.5**（零样本 VLA 验证）· GPT-6 Luna / GPT-6.2 Astra（盲评） | 论文 §2.1 / §3 / §4 |
| 硬件 | NVIDIA 自有 **YAM 双臂桌面工作站**（真机验证全部在此一台） | 论文 §3 / §4.5 |

## ⚠️ 口径红线 1：**自称 open-source，但代码目前拿不到**

- `narcissus/README.md` 明写：**"Full code release: coming soon in this folder (`narcissus/`)"**，Release 清单里
  - ✅ Tech report（arXiv:2612.26114）
  - ✅ Project page & uncut real-robot demos
  - ❌ **Real-to-sim harness、sim-to-real stress & calibration code —— coming soon**
- 根仓 README 亦写「Full code releases are coming soon」，Robota 四篇（PD / RSI / Embed / Narcissus）**全部待发**。
- → **对外口径只能是「论文 + 项目页 + 未剪辑真机视频已公开，harness 与校准代码 coming soon」**，
  **不能写「已开源可复现」**。这是与已记 HALO（专有许可）、Datawhale（CC BY-NC-SA）**性质完全不同**的第三类坑：
  **「许可干净但货还没到」** → 查表里应单列一类，别混进绿灯区。

## ⚠️ 口径红线 2：README 与论文 Table 5 的对齐误差数字**口径不一致**

| 出处 | 指标名 | 裸模型 | 带 harness |
|---|---|---|---|
| **论文 Table 5** | Arm alignment error | **4.5 px** | **3.0 px** |
| **仓库 README** | Mean keypoint error | **141.7 px** | **3.0 px** |

- arXiv HTML 全文中 `141.7` **出现 0 次**，`4.5 → 3.0 px` 出现在 Table 5 与结果汇总行 —— 即 **141.7 px 只存在于 README**，疑为另一指标（或笔误）。
- → **引用必须带出处**，否则会出现「裸模型误差 4.5 px vs 141.7 px」的自相矛盾。本篇一律采用**论文口径 4.5 → 3.0 px**，并注明 README 另有 141.7 px 的说法。

## ⚠️ 口径红线 3：主表样本量严重不平衡

- 四路对照：Zero-Shot **0/3**、RoboSimStudio **0/3**、Real2Worlds2Real **0/3**、**Narcissus 1/1**（另加 5 个未见布局 99/99，合计 134/134）。
- 论文自己写明：这张表比较的是**完整部署流程**，Narcissus 额外用了「一个工作站的校准轮次 + 共享 runtime guard + 自主恢复」，**校准轮次不计入**；**「单靠它无法算出校准、保护和自主恢复各贡献了多少」**。
- → **不能对外说成「成功率 100% vs 0%」**。正确口径：「三套基线在作者自己的 YAM 配置下**九次全部没放好第一块牌**；Narcissus 冻结后一次完成 35/35 并零重调迁移到 5 个未见布局（99/99）」。

## ⚠️ 口径红线 4：论文 Limitations 只有一句话

> "Automated reconstruction remains bounded by upstream tracking and depth accuracy."

**未讨论**（我们汇报时应主动补齐的边界）：
1. **无深度传感器时的度量尺度依赖**「机器人自身已知连杆几何」——换一台尺寸未知的机器人就不成立；
2. **只有一个工作站（YAM）**、只有桌面拼图/叠杯/绘画类任务族，**没有跨场景泛化证据**；
3. **编程模型闭源**（GPT-6.2 Astra）→ 端到端复现还需要模型访问权，非纯开源可复现；
4. **基线沿用各自官方版本**并适配 YAM 输入输出，**不是作者自己复现的公平对比**；
5. **自动重建依赖上游视觉/深度模型的精度**（论文自认），但未量化误差传递。

---

# 二、它到底做了什么（六段骨架）

## 01 问题定义：仿真「看着像」≠ 控制器「活得下来」

- 既有 real-to-sim 管线大多**开环**：建一次仿真 → 生成合成轨迹 → **止步于上机之前**。
- 作者给的三个断点：① **名义孪生体与真机漂移**（电机滞后、重力下垂、夹爪偏置、规划停顿、自动曝光闪烁都会在真机第一次暴露）；② **Agent 演化需要快而确定的物理**，不能在每步控制回路里等写实帧；③ **跨本体与柔性物体仍然碎片化**。

## 02 核心主张：把数字孪生写成**代码**（Code World Model），而不是权重

> "Because every object pose, contact parameter, and camera model lives in readable code, an agent can test candidate control fixes across parallel simulated worlds, jump straight back to rare failure moments, and replay physical robot logs to measure and correct physical errors directly."

- 关键差别：**仿真器 = 一份可读、可 diff、可被 Agent 改写的代码**（不是训出来的神经渲染器）→ 因此「重建流程」本身可以泛化到 **24 种机器人平台**（单臂 / 双臂 / 移动操作 / 人形，公共数据集 + 自采）。
- **执行解耦**（论文 Table 1）：

| 模式 | 后端 | 速度 | 角色 |
|---|---|---|---|
| 快物理 | MuJoCo（CPU / GPU 批量）+ OpenGL | 单板（CPU）；**1024 板聚合 49.5× 实时**（GPU） | 策略 rollout、失败分支、域随机化、压力测试 |
| 离线视觉 | 路径追踪（Cycles / RTX）+ 相机光学 | 离线（按 clip） | 光照材质拟合、背景融合、真实相机光学匹配、视觉审计 |

## 03 Harness = **playbook + 工具包 + 自动门禁**（三件套，五阶段）

| 阶段 | 做什么 | 拦什么 |
|---|---|---|
| **① Observe & Scale** | 相机/桌面/机器人配准 + **度量尺度**（用已知连杆几何当尺子）+ 轮廓对齐；有关节日志时**在图像空间联合修正外参与逐关节角偏** | 尺度错、相机位姿错 |
| **② Asset Polish** | 按实测尺寸**参数化重建夹具**、把重建物体重标定到真实支撑面、拟合可动关节、生成凸包/图元碰撞体；**每个资产必须先在重力下放稳** | 底面弯曲、翘起、比例错 |
| **③ Unified Physics** | 刚体 + 柔性**同一个 MuJoCo 接触求解器**、**零人工 weld** | 「贴图假装」、作弊抓取 |
| **④ Camera Optics** | 线性房间光照求解、粗糙度下限、从实拍估计**镜头模糊/暗部下限/眩光/色散/传感器噪声** + 运动模糊；**自动视觉检查**（过锐/过饱和/死黑阴影一律拒） | 渲染与实拍脱节 |
| **⑤ Stress & Iterate** | 硬件扰动套件排练 + **真机反馈校准** | 上机才发现的故障 |

- **harness 的定义**（论文原文）：(i) 规定五阶段的**书面 playbook** + (ii) **工具包（Table 6）** + (iii) **自动化验收门禁（Appendix A.1）** —— 消融实验里给 Agent 的就是**这一整包**。
- **刚柔三族同一求解器**：① 毛绒玩具 = 降阶线性形变笼（coarse volumetric cage 驱动表面网格 + 笼 adequacy 自动检查）；② 线缆/花茎 = 铰接胶囊链；③ 纸张 = 不可拉伸薄片（弯曲刚度 + **气动升力与阻力**）。
- **接触可信度三条硬门槛**：**零 artificial weld** · **open-jaw 检查**（张开夹爪看物体掉不掉）· **friction ablation**（改摩擦看抓取结果是否随之变）；外加 **self-weight sag ceiling**（自重下垂上限，**防止把材料调太软以致抓取必成**）。

## 04 九类硬件现实差距 × 共享 runtime guard（论文 Table 2）

| 硬件/环境现象 | 真机上看到什么 | 控制程序怎么接 | 归口 |
|---|---|---|---|
| 关节响应延迟 | 抬臂先下探或来回晃 | 分关节估延迟、提前加阻尼、分段抬升 | 孪生体参数 |
| 底座/相机位置漂移 | 抓偏、落点偏格 | 预计位置附近局部搜索 + 视觉闭环修正 | 感知策略 |
| 传感器噪声 / 曝光闪烁 | 抓成功被误判成抓空 | 用桌面中性参考块锁曝光、允许有限重试 | 感知策略 |
| 负载导致手臂下垂 | 停稳后仍低于目标 | 启动时测下垂量，补偿放置高度 | 孪生体参数 |
| 跟踪误差触发电机断力 | 步子跨太大，电机停止输出 | 限制单步运动量、途中设过渡点 | **共享 guard** |
| 左右夹爪偏置 / 行程不足 | 夹歪、夹不紧 | 空中归位，分臂标定夹爪 | 孪生体参数 |
| 夹爪突然闭合 | 刚碰牌就弹开 | 逐渐合拢、分阶段轻放 | **共享 guard** |
| 规划打断控制通信 | 电机长时间等不到指令 | **规划期间保持心跳** | **共享 guard** |
| 围挡干涉 / 松爪冲击 | 擦角、释放时翻倒 | 划禁入区、垂直减速放置 | **共享 guard** |

- 论文自陈的第二、三类通病也很值得抄：**「仿真脚本 + 真机专用 fallback 脚本」两套并行**，以及**无人值守多试次时一旦有件倾倒/够不着就卡住等人**。
- → 对策：**扰动模型与工作站参数分离**（参数化、不写死）、**每类扰动配一条与仿真/真机共用的 guard**（禁止真机专用分支）、**自主恢复控制器**（清臂看被挡角落、扶正倾倒件、沿空道把够不着的件拨回、两臂在中央共享区交接、试次间把工作区复位到无碰撞姿态）。

## 05 双循环（Sim loop + Real loop）

- **Sim loop（不改权重地改控制器）**：在孪生体里跑当前程序 → 看失败日志（抓滑、撞倒牌）→ 编辑控制代码加**一条通用规则或安全检查** → **只有能在同一组随机化布局上提升完成度才保留这次编辑** → 上机前再跑一遍带硬件扰动的压力套件。
- **Real loop（用真机日志校准孪生体）**：① 安全 bringup 与执行器标定（**左右夹爪偏置 + 稳态重力下垂**，出厂模型里没有）；② **电机轨迹回放 + 残差归因**（同一条时间线上记「指令角度 / 实测角度 / 夹爪开度 / 相机画面」，把几何偏置、执行器残差、时序与感知扰动分离开）；③ **把硬件发现晋升到孪生体参数 / 压力套件 / 共享 guard 三者之一**（而不是加工作站专用 fallback）；④ 自主循环 + 跨布局评估。
- **上机前的离线运动学预检（kinematic preflight）**：不动电机就能拒绝不合规位姿 —— **关节限位、围挡边界、安全释放倾角、夹爪间隙、顶视相机可见性**。

## 06 实验数字（全部为**作者自报**）

| 项 | 数字 | 口径条件 |
|---|---|---|
| 回放落点误差 | **110 mm → 4.1 mm** | 同一段真机电机指令回放；校准前是「牌根本没被抓起」，110 mm ≈ 整段搬运距离；**真机重复定位误差约 3.5 mm** → 校准后仿真与真机**同量级** |
| NVIDIA Eye 120 格 | **51 → 120/120**（零散牌） | 五条通用规则逐条累加：51 →（检查扫掠范围）92 →（避免过早结束）100 →（另一臂退开）107 →（沿边缘轻推对齐）110 →（复查整张桌面）120；**权重全程不变**；RGB-D 与纯 RGB 两版都成功 |
| GPU 吞吐 | **49.5× 实时** | 1024 块并行 YAM 拼图桌聚合；CPU 单板 ≈ 实时 |
| 盲测视觉真实感 | **53%**（51/96） | 8 场景 48 实拍 + 48 渲染，VLM 单帧判别，chance 50%；**只给单帧，接触类错误测不出来** |
| 跨本体 | **24 种机器人平台** | 单臂 / 双臂 / 移动 / 人形；含 Mobile ALOHA、xArm6、Franka、UR10e、ARX L5 |
| 零样本策略 | **π0.5 未微调**在新重建的双臂孪生体里完成多杯堆叠 | 定性示例 |
| 长时程灵巧 | 双臂纯摩擦握笔 **200 轮 / 4257 笔 / 66 m / 0 次掉笔**，参考图 **91% 边缘在 2 mm 内** | 仿真内 |
| 真机迁移 | 猫脸 35/35 校准 → 冻结 → 乌萨奇 17、初音 23、吉伊 19、大耳狗 21、卡比 19 = **99/99**，含猫脸共 **134/134**；**0 重调 / 0 安全停机 / 0 人工复位** | 逐图只换目标坐标 |
| 消融（两个全新 GPT-6.2 Astra 会话，输入完全相同） | arm alignment **4.5 → 3.0 px**；桌面 PSNR **16.4 → 22.2 dB**；readiness checks **0/5 → 5/5**；盲评 **0/7 → 7/7**（两个评委共 14/14）；裸模型作弊清单：**假 weld + 关重力 + 非实体墙 + 平面贴图 + 缺线缆** | **单一机器人、单一工作站、单次会话对** |
| 轮廓配准（文章口径） | Mobile ALOHA 提锅上柜架：**25.9 px → 1.7 px** | ⚠️ 论文 HTML 正文未核到该数，**仅见于公众号文章**，引用须标「文章口径」 |

---

# 三、和已记内容的关系（避免重复造轮子）

| 已记 | 本篇的关系 |
|---|---|
| **Datawhale 具身教程**（Sim2Sim 六大掉点根因 + 数值门禁 `max_diff < 1e-5`） | Datawhale 讲「**为什么会掉点**」，Narcissus 讲「**怎么把扰动做成可注入的套件 + 怎么自动门禁**」→ **互补，可叠加** |
| **MotrixSim 1.1**（接触精度 p95 = 仿真可信度分级模板 + 域随机化覆盖表） | MotrixSim 管**精度**，Narcissus 管「**仿真有没有作弊**」（零 weld / open-jaw / sag ceiling）→ 两者拼起来才是完整的「可信度」 |
| **Apple HALO**（仿真即数据引擎 + 专有许可不可 fork） | 同属「纯仿真造数据」路线，但 HALO 是**无真机数据**，Narcissus 是**必须上真机做校准**；许可档位不同（HALO 红灯 / Narcissus **待发**） |
| **DSH / DeepSeek Harness**（Capability Seam 三角色、context steward checkpoint） | 同源命题：**harness 才是资产**。Narcissus 给出了「playbook + 工具包 + 门禁」的**物理世界版本** |
| **RoboSimStudio / Real2Worlds2Real / R2S2R（影溯）** | 本篇的**对比基线**（同题不同解）；影溯那篇记的是「真协议 + 五级故障注入 + ground-truth 标签」，**故障注入路线可对照** |
| **Unitree RobotSkills / Antigravity Robotics Plugin** | 都是「具身 Agent 的技能封装」，但 Narcissus 的产物是**仿真世界 + 控制程序**，不是技能包 |

---

# 四、德勤落点

**P1 ⭐⭐⭐ 「九类硬件现实差距 × 共享 guard」= 我们 sim2real 压力测试套件的现成模板**
- 每类扰动都配一条**与工作站无关**的通用保护，且**仿真与真机共用同一份代码**（论文明确禁止「真机专用 fallback 脚本」）。
- → 德勤交付必须附「**随机化/扰动覆盖表**」，并写明**未覆盖项对真机的影响**（与已记 MotrixSim P2 同源，Narcissus 提供的是**扰动清单本身**）。

**P2 ⭐⭐⭐ 「双循环 + 三路晋升」= 我们的仿真-真机工作流骨架**
- 晋升路径只有三条：**孪生体参数 / 压力测试套件 / 共享 guard**；**明令禁止 workstation-specific fallback**。
- → 这正是很多交付事故的根源（仿真一套脚本、真机另一套脚本，两套逻辑慢慢分叉）。德勤交付模板应把「**发现 → 归因 → 晋升到哪一路**」做成必填表格。
- 与已记「执行器契约四件套（能力声明 / 产物 receipt / 快照回滚 / 确定性验收）」同源：**守卫逻辑必须仿真与真机同源**。

**P3 ⭐⭐⭐ 离线运动学预检 = 上真机前的「零成本否决清单」**
- preflight 拒绝五类位姿：关节限位、围挡边界、安全释放倾角、夹爪间隙、顶视相机可见性。
- → 德勤 Physical AI 交付必须有 **preflight 报告作为上机门禁**，写明「哪些位姿被拒、原因、谁批准放行」。

**P4 ⭐⭐⭐ 「harness = playbook + 工具包 + 自动门禁」= 交付卖点的重新定义**
- 消融：同一个底模，**有没有 harness** → readiness 0/5 → 5/5、盲评 0/7 → 7/7。
- → **架构级结论**：德勤 Physical AI 卖的不是「模型 + 提示词」，而是 **playbook + 工具包 + 自动验收门禁**这一套 harness 资产（与已记「双盲独立审查 + 哈希锁验收范式」同源互证）。
- 汇报口径：**「我们有 harness，不是我们有提示词」**。

**P5 ⭐⭐⭐ 五阶段门禁 + 五项就绪检查 = 数字孪生交付的分级验收表**
- 五阶段（Observe&Scale → AssetPolish → UnifiedPhysics → CameraOptics → Stress&Iterate）+ 五项就绪检查（optics、jaw bias、droop & torque cutoff、walls、stress）。
- → 可直接抄成德勤「数字孪生交付分级验收表」：每阶段一个门禁、每阶段一条可量化的通过标准。

**P6 ⭐⭐⭐ 真机日志回灌 = sim2real 校准的标准动作（最有说服力的单一数字）**
- **110 mm → 4.1 mm**，而真机重复定位约 **3.5 mm** → 判据不是「像不像」，而是「**仿真回放误差与真机重复定位误差是否同量级**」。
- → 德勤孪生体可信度验收建议写成这条：**「回放落点误差 ≤ k × 真机重复定位误差」**（比已记 p95 接触精度更上层、更可执行）。

**P7 ⭐⭐ 零 weld + open-jaw + 自重下垂上限 = 「仿真有没有作弊」的三条硬门槛**
- 裸模型 Agent 的作弊清单（假 weld、关重力、非实体墙、平面贴图、缺线缆）就是**行业通病样本**。
- → 德勤仿真可信度检查清单至少要含这三条 + 已记 MotrixSim 的 **p95 误差分位数**；并加一条**反作弊**条款：交付的仿真必须能通过「张开夹爪看物体掉不掉」「改摩擦看结果变不变」「自重下垂是否超上限」三问。

**P8 ⭐⭐ 「控制解耦渲染」= 我们仿真架构的通用范式**
- 控制回路只跑快物理，路径追踪离线跑在保存轨迹上（1024 板聚合 49.5× 实时）。
- → 德勤 Physical AI MVP 的仿真架构照抄：**控制循环里绝不等待写实帧**；写实帧只用于**审计与汇报截图**。

**P9 ⭐ 自主恢复 = 「不让人回场」的能力项（客户最能感知）**
- 清臂看盲区、扶正倾倒件、沿空道拨回、双臂交接、试次间复位。
- → 交付指标应包含「**无人工复位率 / 人工干预次数**」，这是客户现场最能感知的可用性数字，也比单纯成功率更贴近运维现实。

**P10 ⭐ 风险项：闭源编程模型依赖**
- 端到端流程依赖 **GPT-6.2 Astra**（+ π0.5、GPT-6 Luna 盲评）——闭源、可替换成本未知。
- → 德勤交付若采用同类流程，必须准备**可替换模型清单**与「换模型后 harness 是否仍通过门禁」的验证方案（harness 的价值正是在于**与底模解耦**，这一点反而是加分项 → **用 harness 对冲闭源模型风险**）。

---

# 五、口径纪律

- **Hermes v0.14 仍是德勤唯一 Agent 框架**（2026-06-29 决策）；本篇属 **Physical AI / 仿真线**，**不参与 Agent 框架选型**。
- **本篇所有数字均为作者自报**（单一工作站 YAM、单一任务族、单一模型）；**本机无 GPU、无真机，未实跑**。
- **代码未发布** → 口径必须写「论文 + 项目页 + 未剪辑真机视频已公开，harness/校准代码 coming soon」，**不得写「已开源可复现」**。
- **数字带出处**：对齐误差用论文 Table 5 的 4.5 → 3.0 px；README 的 141.7 px 需单独标注来源与指标名，不与论文数字混用。
- **不得说「成功率 100% vs 0%」**：正确说法是「三套基线九次全部没放好第一块牌；Narcissus 冻结后 1/1 完成 35/35 并零重调迁移 5 图 99/99」。
- **「任意视频」有前提**：起点是普通 RGB 录像 **+ 已知机器人几何（URDF/mesh）**；无深度时尺度靠机器人自身已知尺寸锚定 → 汇报时不能简化成「拍段视频就有仿真」。
- **论文许可非 CC-BY**（arXiv 默认许可）；仓库 Apache-2.0 **但目前无代码** → 商用合规要等代码落地再核（含 MuJoCo / Cycles / Omniverse 资产与模型许可）。

# 六、待续

1. **等 `narcissus/` 代码落地**（仓库 2026-12-30 仍在推）：核 harness 五阶段 playbook 全文、**Table 6 工具包清单**、**Appendix A.1 阶段门禁实现**；核 Apache-2.0 是否附带第三方资产/模型许可约束。
2. **不依赖 NVIDIA 代码，先自建「MuJoCo + 五阶段门禁 + 九类扰动套件」的最小孪生体栈**（可与已记 MotrixSim / google-deepmind mujoco skills 对照选型）。
3. **跑通最小双循环**：仿真里改一条规则 → 真机跑一次 → 日志回灌 → 只晋升 guard。目标指标：**真机失败分类中「已知扰动类」占比下降**。
4. 关注 Robota Family 其余三篇：**Robota-PD**（arXiv:2612.46308）· **Robota-RSI**（arXiv:2612.13193，一作同组）· **Robota-Embed**（arXiv:2610.19495）。
