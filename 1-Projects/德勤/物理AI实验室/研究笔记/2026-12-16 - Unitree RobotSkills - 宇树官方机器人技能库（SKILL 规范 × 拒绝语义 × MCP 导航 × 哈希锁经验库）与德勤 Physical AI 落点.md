---
title: "Unitree RobotSkills —— 宇树官方机器人技能库（SKILL 规范 × 拒绝语义 × MCP 导航 × 哈希锁经验库）与德勤 Physical AI 落点"
type: research-note
created: 2026-12-16
source_article: "https://mp.weixin.qq.com/s/N-b3BkP0IyQTA8yRdX_pCg"
source_article_file: "1-Projects/德勤/物理AI实验室/公众号文章/2026-12-13 - 宇树开源机器人 Skills：让 Codex、Claude Code 直接控制机器人.md"
repo: "https://github.com/unitreerobotics/unitree_robotskills"
license: "Apache-2.0"
tags: [物理智能, Physical-AI, 具身智能, Agent-Skills, MCP, 安全边界, 可证伪验收, 德勤落点]
---

# Unitree RobotSkills —— 宇树官方机器人技能库与德勤 Physical AI 落点

> **一句话**：宇树官方开源的机器人技能库（13 技能 / 10 类任务），用 `SKILL.md` 把「机器人调试经验」变成 Agent 可读的可执行规范；**最有价值的不是机器人能力本身，而是它把「拒绝语义 / 安全边界 / 可证伪成功谓词 / 哈希锁经验库」四件事写进了交付物**——这四样恰是德勤执行器抽象层最缺的东西。
> **口径**：本篇属 **Physical AI 线**，不参与 Agent 框架选型（Hermes v0.14 仍是德勤唯一框架，2026-06-29 决策不变）。

---

## 0. 核实基线（GitHub API + 仓库实读，2026-12-16）

| 项 | 值 | 核实方式 |
|---|---|---|
| 仓库 | `unitreerobotics/unitree_robotskills` | GitHub API |
| 建仓 / 最后推送 | 2026-10-28 / 2026-12-15 | API `created_at` / `pushed_at` |
| ⭐ / fork | **297 / 35** | API |
| 许可 | **Apache-2.0** | API `license.spdx_id` + README 第 7 节 + LICENSE 文件 |
| 体积 | **1884 个文件**（py 1087 / md 292 / STL 197 / json 90 / urdf 11 / ts 9） | `git/trees?recursive=1`（未截断） |
| 技能 | **13 个**（10 类任务） | 目录实读 + README 第 3 节 |
| 支持机型 | R1-D / R1-7a / G1-D | README |
| 支持模型 | GPT-6 Astra / Claude Fable 5.2 / Gemini 4 Neon / DeepSeek 4.1 Flash / GPT-6.1 Terra / Qwen 3.8 | README 表格 + repo 描述 |
| 支持宿主 | **DeepSeek-Harness（DSH，默认）** / Claude Code / Codex | README 第 4 节 + 导航 README 第 1 节 |
| 规范 | 遵循 **agentskills.io** 开放 Agent Skills 标准 | README 第 5 节脚注 |

**技能清单（13）**：自主导航 `g1d-r1d-navigation`；绘画 `r1d-draw` / `g1d-draw`；中国象棋 `r1d-chess` / `g1d-chess`；五子棋 `g1d-gomoku`；叠衣 `r1d-fold-clothes` / `g1d-fold-cloth`；三明治 `r1d-sandwich`；整理卧室 `r1d-tidy-bedroom`；微波炉加热面包 `r1d-microwave-bread`；马克笔整理 `r17a-marker-sort`；洗漱台整理 `r17a-bathroom-tidy`。

⚠️ **公众号口径 vs 官方口径**：文章写「覆盖约 15 类任务」，官方 README 写「13 个技能、10 类任务」→ 汇报时以**官方 README 为准**，文章数字不引用。

---

## 1. 技能规范：把「经验」固化成目录契约

`docs/skill-conventions.zh.md`（全文实读）规定每个技能是 `skills/<机器人>-<任务>/` 独立目录，含五类成分：

| 组成 | 作用 |
|---|---|
| `SKILL.md` | 告诉 Agent 任务如何执行、每一步检查什么、何时停止 |
| 工具 | 脚本 / CLI / 本机服务 / MCP：取图、运动、开合夹爪、归位，**带边界约束** |
| 配置与标定 | 机器人、相机、场景参数 |
| 文档 | 给人看的 README：安装、标定、使用、**已知限制** |
| 测试 | **不依赖硬件和网络的离线检查** |

**三条硬规范**：① 目录下必须有 `SKILL.md`；② `SKILL.md` 以 YAML 头开场，`name` 与目录名完全一致，`description` ≤ 1024 字符，可选字段只有 `license` / `compatibility` / `metadata` / `allowed-tools`；③ shell 脚本语法正确。
**通用约定**：单位米 / 弧度且坐标系必须写明；**随包标定来自参考设备，只能作起点，换机器或换场地必须重标**；密钥走本地环境不进 Git；运行记录（图像/决策/结果）必须留档可复盘；**文档必须双语成对**；所有技能共同遵守 README 的安全章节。
**关键工程纪律**：「技能之间互不依赖，各自管理依赖、配置和代码；新增或修改一个技能，不影响其他技能。」

---

## 2. SKILL.md 的写法：分工边界 + 硬规则 + 报告纪律

以 `skills/r1d-sandwich/SKILL.md` 为样本（全文实读），这是本篇**最值得抄的模板**：

**① 分工边界写死在第一屏**
> 「The agent reads the images, estimates positions, chooses the route, emits waypoints, and judges the result of each observation. **The local service owns IK, joint and self-collision checks, table and obstacle-box checks, motion execution, the watchdog, and the stop state. The agent never bypasses a refusal.**」

→ 大模型只做「感知→估计→决策→判定」，**IK / 碰撞 / 障碍盒 / 看门狗 / 停止态一律归本地服务**；Agent **永不绕过拒绝**。

**② 按需读取（渐进披露）**
`references/` 五件套：`TASK_SANDWICH`（路线）/ `PLAYBOOK`（命令与 payload）/ `API`（服务字段与端点）/ `EXPERIENCE`（某条限制为何存在）/ `RESULTS`（历史路线与实测）。SKILL.md 只给「什么时候该读哪一份」→ 避免整包灌进上下文。

**③ 11 条 Hard rules（每条带数字/阈值）**——摘录：
1. **授权**：任何运动都要用户对**本次运行**的明确授权，不能因为文档说做就做；
2. **先起始位姿再固定升降**：每次运行先 `prepare`，确认 `lift_m == 0.522`、`head_pitch ≈ 0.5` 之后才允许第一段手臂运动，且此后不再改升降/头部；
3. **阶段之间只能用关节空间 `home`**，不得用末端位姿当「准备位姿」（否则选中肘部朝外的 IK 分支）；
4. **拒绝即停**：依赖命令用 `&&` 串联；带管道时先 `set -o pipefail`（`exec … | tail` 会吞掉拒绝状态）；
5. **只搬运手里有的东西**：抓取后读并报开度，搬运面包要求开度 ≥ `0.1`，并把 `"min_opening": 0.1` 写进拉取后的第一个路点；
6. **直线被拒不退避就重试**：改 `linear: false` 退回上一个悬停点，换已走过的路线接近，**不重试同一段**；
7. **烤面包机挪动后必须重画并核对障碍盒**，TCP `0.790` 是抓取下界；
8. **盘子上方一次只能动一只手**；
9. **盘子中心必须 `x ≥ 0.33`**，否则请操作员挪盘；
10. **推盘前**，图像必须能看到手指与盘沿之间的桌面（挡住盘沿 = 在盘沿上方）；
11. **服务进入 `stopped` 不得清除**，只报告原因给操作员。

**④ 报告纪律（末尾一节，独立标题）**
> 「Report only actions that actually ran. … **If an image, temperature sample, or metric is missing, state the gap rather than inferring success.**」

→ 与德勤「模型自述不算证据」完全同源。

**⑤ YAML metadata 自带溯源**：`robot` / `source: r1d-sandwich direct-EEF sandwich runs 2026-11-17..25` / `version: 0.1.0` / `language`，`compatibility` 里写明「仿真与离线预演不需硬件，真机需在 R1-D 网段（192.168.123.x）且现场有人」。

---

## 3. 安全边界：`safety.md` + 明确的能力否定

每个技能有独立 `safety.md`（中英成对）。`r1d-sandwich/safety.zh.md` 全文只有一段，但写得极硬：
> 服务以固定升降 `0.522 m` 启动，**每一次运动都需要用户明确授权**；阶段之间只用关节空间 `home`；夹爪开度至少 `0.1` 才能搬运；烤面包机挪动后要重新核对障碍盒。
> 「服务会检查 IK、碰撞、桌面和已登记障碍约束，**但不能识别人、食物、松散物体，也不能确认物体是否附着**。」

README 顶层安全章节是 `[!WARNING]` 块：机器人可能伤人/损坏设备；运行时**人在旁边、硬件急停伸手可及、工作区清空**；「**你对机器人的安全运行负责**」。
`r17a-marker-sort/SKILL.md` 的两条硬安全纪律尤其值得抄：
- 「**绝不调用会释放力矩的 stop 或 disconnect，也不要建议用户随意重启控制程序**——这些都会释放力矩，手臂会掉下去。异常时保持当前指令并上报。」（即：**不通过「重启」来掩盖异常**）
- 「在链式步骤中，任何失败必须终止整条链；继续之前必须读中间检查结果。」
- 「**杀脚本不会停掉已经下发的轨迹**，可能让手臂停在半路、笔还在夹爪里；中断后先读夹爪状态再决定下一步。」

⚠️ 能力否定写得比能力声明更详细——**这正是客户安全评审最认的一页**。

---

## 4. 导航模块（`g1d-r1d-navigation`）：五层架构 + 边走边推理

`skills/g1d-r1d-navigation/README.zh.md`（55 KB，实读）是最有工程含量的一份 README。

**① 分层（原文表格，逐层写明「不做什么」）**

| 层 | 职责 | 明确不做什么 |
|---|---|---|
| 系统提示词 `navi-persona-<g1d\|r1d>.txt` | 告知安全约束、工具适用时机、序列规划方法 | **不提供强制安全保障** |
| 工具层 `navi_mcp_server.py` | 参数校验、模式互斥、帧登记、延迟统计、结果整形 | **不做视觉理解** |
| 执行器 `core/sequence.py` `core/motion.py` | 速度段→指令流（**G1D 20 Hz / R1D 50 Hz**），平滑合并 + **看门狗停车** | **不读取画面** |
| 雷达反射层 `services/lidar.py` | 每控制周期按雷达净空**钳制前进分量** | **不钳制转向、不规划绕行** |
| 驱动 `services/robots/` | 机型识别、底盘速度流、指令看门狗、**零速释放伺服** | **不做定位** |

**② 边走边推理**：`submit_sequence(segments, frame_id, observe_after_s, alignment)` 一次提交未来数秒速度序列（`vx/vyaw/duration`），**立即返回**，服务端平滑衔接，模型在机器人执行当前序列时用新画面思考下一段 → 无需每步停车。
**③ 数值上限**：线速度上限取 `capabilities.max_vx`（**G1D 0.5 / R1D 1.0 m/s**）；角速度上限取 `max_vyaw`（**G1D 0.6 / R1D 0.4 rad/s**）与 `navi.sequence.max_vyaw`（默认 **0.5**）中的**较小值**；首次真机默认速度 **0.3 m/s**。
**④ 工具规模**：`navi_mcp_server.py` 注册 **17 个工具**，另由 `topo_memory` 注册 **7 个 `memory_*` 工具**；宿主侧名为 `mcp__robot__<名称>`（serverName `robot`）。
**⑤ 离线 stub 同构**：`stub_mcp_server.py` 无需连机器人即可跑通「宿主接 MCP → 图像进模型上下文 → 模型调工具」全流程，**工具名、参数、返回字段与真机一致**，合成画面替代相机画面，`memory_*` 数据落临时目录不写真机记忆库。
**⑥ 雷达安全独立于大模型**：激光雷达避障独立运行，不等模型判断；运动/观察工具返回附带 `clearance`（抓帧时刻四向净空，单位米）→ 模型判断距离不必另调 `get_status`。
**⑦ R1D 无里程计的诚实定位**：R1D 速度反馈与 IMU 偏航**均不可用** → 定位**不依赖里程计**，用 Mid-360 点云取离地 `0.15~2.2 m` 的竖直结构投影二维，与行驶中逐步构建的 **5 cm 占据栅格地图**做扫描匹配；状态 `tracking/degraded/lost/relocalizing`；地图每 60 s 自动保存 + 正常退出再存一次（**被强杀则丢失最近一次之后的更新**）。
**⑧ 离线回放**：`NAVI_LIDAR_RECORD=1` 录原始点云 → `lidar_slam_replay` 离线回放看轨迹/匹配质量/单帧耗时/地图图；**绕行一圈回到出发点，用终点与起点距离衡量累积误差**。
**⑨ 巡检前置**：`navigation_preflight` 逐项检查 `errors`，`frame` 必须与 `rt/robot_pose` 的 `header.frame_id` 一致；刚启动可能 `*_stale` / `lidar_not_ready` → 等数秒重查。
**⑩ 上机 checklist**：急停触手可及、场地清空、人员位于机器人**侧后方**、`get_status` 里 `lidar.ok == true` 且 `front_m` 与实测一致（**放遮挡物核对读数**）。

---

## 5. 可证伪成功谓词 + 诚实报数（`references/RESULTS.md`）

`r1d-sandwich/references/RESULTS.zh.md` 全文实读，**三次真机运行都完成 3/3 份三明治**，并给出**成本 / 时间 / 调用次数 / 夹取尝试 / 放置偏差 / 电机最高温度**：

| 运行 | 时间 | 模型调用 | 成本 | 夹取尝试（面包/生菜/面包2） | 上层面包片偏差 | 电机最高温 |
|---|---:|---:|---:|---|---|---:|
| 1 | 55.7 min | 99 | $32.02 | 1/1/1 | ~6 cm | 76 ℃ |
| 2 | 69.0 min | 96 | $29.66 | 3/3/1 | 2–3 cm | 84 ℃ |
| 3 | 33.8 min | 62 | $8.07 | 1/1/3 | ~1.3 cm | 79 ℃ |

- 运行 1：用末端位姿当准备位姿 → 选中肘部朝外的 IK 分支，肩偏航电机 76 ℃；搬运生菜时高度太低，把两个盘子都推向机器人 ~5 cm。
- 运行 2：改用关节空间 home → 叠放基本对齐；但转腰伸入烤面包机使右肩 **84 ℃**（固定升降下肘部仍必须接近肩高）。
- 运行 3：改用**右腕视角**（而非倾斜头部）定位烤面包机；**七个路点被拒绝 → 换成离线预演过的候选**；最快、最便宜。
- 后续 `20261125-162207-real-eef-cc`：34.5 min / 38 次调用 / $12.50 / **被拒指令 0** / 机器人运动 178 s / 72 ℃；夹取开度 面包 0.181、0.166，生菜 0.033。
- 后续 `20261126-153825-real-eef-cc`（首次自包含代码，不依赖 unitree-deploy）：**26.9 min / 41 次调用 / $10.11 / 运动 327 s / 69 ℃**；夹取 2/1/1（首次面包夹空，因手指滑块压在面包片上）；顶层面包片偏 **3.5 cm 且转 ~45°**。
- 诚实度样本：另一次 `20261126-121835-real-eef-cc` **另有四次面包夹空，未计入这些数字**（明示而非隐藏）。

> ⭐ **这在具身开源项目里罕见**：有可证伪的成功谓词（3/3）、有量化指标、有**失败样本主动披露**、有成本账。这正好补上此前多个笔记里反复出现的缺口（「真机没有成功判定」「模型自述不算证据」）。

---

## 6. 经验沉淀：文档 + 哈希锁经验库

**① 文档级经验**：`references/EXPERIENCE.md`（为什么有这条限制、以前的路线与实测）、`docs/experience.md`（五子棋）、`docs/white_desk.md`（马克笔整理的「白桌白笔」专题）、`skills/r1d-chess/docs/xy_error_learning.md`（象棋落点误差学习）、`docs/tip_grasp_policy.md`（夹取策略）、`docs/round_report.template.md`（回合报告模板）。

**② 结构化经验库（⭐ 本篇最值钱的技术细节）**：`skills/g1d-gomoku/experience/schema.json` 定义 **「Gomoku verified experience store」**，JSON Schema 强制每条记录携带**上下文哈希**：

```
robot_id, scene_id,
config_sha256, calibration_sha256, model_sha256, reset_sha256   ← 四把哈希锁
```

即：**一条经验只有在「机器人 + 场景 + 配置 + 标定 + 模型 + 重置」六者都对得上时才可复用**，否则它就是过期知识。这与何大人 2026-12-10《Visualize》笔记里的「双盲独立审查 + 三份哈希绑定（htmlSha256/modelSha256/shotSha256s）」是**同一范式的第四次独立印证**——而且这次是机器人厂商在真机交付里自发用的。

**③ 失败经验本身也被写死**（马克笔整理）：取走一支笔常把邻居拖走，**有时拖出 40 cm 远**导致够不着 → 「每取走一支就重新看图并重标记」；「若同一支笔以相同症状被恢复过两次，停下来换根因思考（槽位对不对？夹爪是不是抓在大帽端？），不要再试第三个变体」。

---

## 7. 工程完备度：测试、第三方运行时、离线检查

- `skills/r1d-chess/tests/` **20 个测试文件**：`test_joint_limits` / `test_ik_dls` / `test_ik_fallback` / `test_handover` / `test_pipeline` / `test_fen_check` / `test_grip_pose` / `test_board_guard_floors` / `test_torque_ff` / `test_retract` / `test_tracking_diagnostics` / `test_motion_subdivision` / `test_profile_model` …（含 fixtures 图像与 `horse7_ik_stall.json`）
- `skills/r1d-chess/third_party/robot_runtime/`：**宇树自己的部署运行时**（YAML 机器人/关节组/传感器组合 + `LICENSE` + README）→ 技能与底层运行时**解耦、可独立替换**。
- 规范层明确要求每个技能带「**不依赖硬件和网络的离线检查**」，`scripts/verify_package.py` / `check_environment.py` 属此类。
- 共享资产：`skills/g1d-gomoku/models/g1/assets/g1_body29_hand14.urdf` + 29 个 STL 网格 → **机器人本体模型作为资产随技能分发**（换机型即换 assets）。
- `skills/r1d-chess/board_position/`、`config/`、`prompts/`（`board_and_move_conventions.md`、`round_plan.md`）→ **棋局约定与走子计划也以提示词形式随包分发**。

---

## 8. 对德勤的落点（Physical AI 线，可直接进提案）

> 编号沿用既有笔记的 B-series 体例。

| # | 落点 | 依据 |
|---|---|---|
| **B1** | **Skill 目录契约**（`SKILL.md` + 工具 + 配置标定 + 文档 + 离线测试 五件套；YAML 头 `name/description/license/compatibility/metadata/allowed-tools`；`description ≤ 1024`；技能互不依赖）→ 直接写进德勤「物理执行器交付物清单」 | `docs/skill-conventions.zh.md` |
| **B2** | **分工边界 + 硬规则模板**：Agent 只做感知/估计/决策/判定；IK/碰撞/障碍盒/看门狗/停止态归本地服务；「Agent 永不绕过拒绝」；11 条带数字的 Hard rules（阈值型硬规则优先于散文型安全说教） | `r1d-sandwich/SKILL.md` |
| **B3** | **拒绝语义进入执行器契约**：`refusal` 是**一等返回**而非错误；`&&` 串链 + `pipefail`；「拒绝即停链、不重试同一段、退回上一个悬停点换路线」；`stopped` 态不可清除只上报 | 同上 + `safety.md` |
| **B4** | **能力否定清单**：每技能显式写「服务**不能**识别人/食物/松散物体，**不能**确认物体是否附着」→ 客户安全评审的「这不能保证什么」段模板 | `r1d-sandwich/safety.zh.md` |
| **B5** | **可证伪成功谓词 + 量化指标表**：成功谓词（3/3）、耗时/调用次数/**成本($)**/夹取尝试/放置偏差/电机温度；**失败样本主动披露**（同日另四次夹空被明写）→ 德勤 NemoClaw 交付报告的指标面板 | `references/RESULTS.md` |
| **B6** | **哈希锁经验库**：`robot_id + scene_id + config/calibration/model/reset 四把 sha256` → 经验可复用性由哈希判定而非叙述判定；第四例独立印证德勤「哈希锁验收」范式 | `g1d-gomoku/experience/schema.json` |
| **B7** | **分层执行器 + 每层「不做什么」**：提示词层(不给强制安全) / 工具层(不做视觉理解) / 执行器层(不读画面) / 雷达反射层(不钳转向、不规划绕行) / 驱动层(不做定位) → 与德勤物理执行器抽象层**一一对位** | 导航 README 架构表 |
| **B8** | **边走边推理 = 指令序列接口**：`submit_sequence` 提交未来数秒速度序列并立即返回 + 服务端平滑衔接 + 底层安全反射层独立钳制 → 德勤「上层规划 / 中层序列 / 下层反射」三层接口 | 导航 README 第 4/5 节 |
| **B9** | **离线 stub 与真机同构**：工具名/参数/返回字段一致，合成画面替相机帧 → 客户现场「无硬件先跑通全链路」；同时是**可复现的 CI 载体** | `stub_mcp_server.py` |
| **B10** | **数值化安全上限**（可直接抄进客户基线）：`max_vx` G1D 0.5 / R1D 1.0 m/s；`max_vyaw` 0.6 / 0.4 rad/s 且与全局 0.5 取小；首次上机默认 0.3 m/s；底盘指令 20 Hz/50 Hz；命令看门狗 + 零速释放伺服；固定升降 0.522 m；夹爪开度阈值 0.1；TCP 0.790 | 导航 README + sandwich SKILL.md |
| **B11** | **降级与诚实状态机**：定位状态 `tracking/degraded/lost/relocalizing` + `hint`；`lidar_not_ready` / `*_stale` 预检；**R1D 速度反馈与 IMU 偏航不可用 → 定位不依赖里程计**（改走扫描匹配 + 5 cm 占据栅格）→ 政务/金融离线降级的诚实版本 | 导航 README |
| **B12** | **按需读取的文档分层**：`references/` 五件套 + SKILL.md 只给「何时读哪份」→ 与 DSH 的 context steward、Sculta 的能力声明同源，可作德勤执行器知识库的检索路由 | 多个 SKILL.md |
| **B13** | **文档双语成对 + 标定只作起点**：随包标定来自参考设备，换机/换场地必须重标 → 写进交付边界与现场 bring-up checklist | `docs/skill-conventions.zh.md` |
| **B14** | **上游运行时解耦**：技能自带 `third_party/robot_runtime`（宇树部署运行时 + LICENSE）→ 德勤物理执行器也应有「厂商运行时作为可替换资产」的分层 | `r1d-chess/third_party/` |
| **B15** | **⚠️ 不能照搬**：机型绑定（R1-D/R1-7a/G1-D 专属 URDF/网格/标定）、内网 `192.168.123.x` 假设、演示视频**加速并剪去推理与网络等待**、宇树自有部署运行时不可商用外链、⭐ 项目页域名 README 徽章指向 `hengguo-boop.github.io/…` 而文章写 `unitreerobotics.github.io/…`（**引用时以仓库 README 为准**） | README + 实读 |

---

## 9. 与既有研究的关系（口径一致性）

- **DeepSeek Harness（DSH）**：⭐ **宇树默认宿主就是 DSH**（导航 README 第 1 节明写）→ 这是 DSH 在**真机物理域**的第一次公开落地背书（此前 2026-10-28 笔记只见过其作为组织级派活调度框架）。**我们的框架决策不变**：德勤仍用 Hermes v0.14；本篇提供的是「harness 可换、技能资产不变」的正向证据。
- **Robot Harnesses 29 项盘点（2026-11-30）**：那篇的核心结论是「同一模型换 Harness 差 31 个百分点」；本篇从另一侧印证——**技能资产与 Harness 解耦**（技能互不依赖、各自管依赖），这让「换 Harness 不重做资产」成为可能。
- **Apple HALO（2026-11-17）**：HALO 胜在**生成数据**（300 h 合成），宇树胜在**沉淀经验**（13 技能 + 哈希锁经验库）→ 两条互补路线：前者造「会不会」，后者造「怎么把已会的固定下来并可复用」。
- **Datawhale Dive into Embodied AI（2026-11-30）**：那篇的**数值合同门禁 + 五阶段安全上机 SOP**在宇树这里以「固定升降 + 起始位姿 + 拒绝即停 + 每步读中间态」的形式再现 → 德勤现场 bring-up checklist 可以合并两套。

---

## 10. 风险 / 红线

- ✅ **Apache-2.0**（与 HALO 的 Apple 专有、Datawhale 的 CC BY-NC-SA、LobeHub 的社区许可**同类坑不同**）→ **方法可借鉴、可商用、可进客户交付物**（但技能内附第三方组件保留原许可，如 `third_party/robot_runtime/LICENSE`）。
- ⚠️ **整套卧室整理流程的端到端真机验证尚未完成**（README 第 3 节表格下方明写）→ 汇报时不得说「13 个技能全部真机验证通过」。
- ⚠️ **演示视频加速 + 剪去推理与网络等待**（官方自己标注）→ 不能用视频时长论证实时性。
- ⚠️ **硬件绑定**：R1-D/R1-7a/G1-D 专属 URDF/网格/标定/内网网段/宇树部署运行时 → 只能借模式，不能直接复用资产。
- ⚠️ **模型名与数字为官方自述**：成本（$32.02 等）、耗时、温度、偏差**未经第三方复核**；引用时写「厂商自测」。

---

## 11. 复现命令（供内部复核）

```bash
# 仓库元信息
curl -s https://api.github.com/repos/unitreerobotics/unitree_robotskills \
 | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['stargazers_count'],(d.get('license') or {}).get('spdx_id'),d['created_at'],d['pushed_at'])"

# 全量文件树（1884 文件，含 197 个 STL / 1087 个 py）
curl -s "https://api.github.com/repos/unitreerobotics/unitree_robotskills/git/trees/HEAD?recursive=1"

# 关键文件（contents API，注意 GitHub API 对双许可仓库 license 字段一律 NOASSERTION → 逐仓库读 LICENSE 正文）
#   docs/skill-conventions.zh.md
#   skills/r1d-sandwich/SKILL.md · safety.zh.md · references/{RESULTS,PLAYBOOK,EXPERIENCE,TASK_SANDWICH,API}.zh.md
#   skills/g1d-r1d-navigation/README.zh.md
#   skills/g1d-gomoku/experience/schema.json
#   skills/r17a-marker-sort/SKILL.md · docs/white_desk.zh.md
```

---

## 相关

- 公众号原文（已归档）：`1-Projects/德勤/物理AI实验室/公众号文章/2026-12-13 - 宇树开源机器人 Skills：让 Codex、Claude Code 直接控制机器人.md`
- 姊妹篇：《2026-11-30 - Robot Harnesses 29 项盘点》《2026-11-17 - Apple HALO》《2026-11-30 - Datawhale Dive into Embodied AI》《2026-10-28 - DeepSeek Harness + DS Bot》《2026-12-15 - Google Antigravity Robotics Plugin》
