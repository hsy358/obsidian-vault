---
title: Google Antigravity Robotics Plugin —— 「提示词即插件」的具身 Agent 工程化样本（评测协议 / 安全规则 / 仿真资产验收 / 零运动标定），与德勤 Physical AI 落点
date: 2026-12-15
type: research-note
subject: google-deepmind/robotics-antigravity-plugin（Apache-2.0，2026-11-16 建仓，106 文件，★576）/ Gemini 4 Hydrogen / MuJoCo + MuJoCo Studio + MuJoCo Playground / 支持硬件 I2RT YAM Pro · LeRobot SO-101 · Franka FR3 Duo
tags:
  - 德勤项目
  - Physical-AI
  - 具身智能
  - sim2real
  - 评测协议
  - 安全规则
  - 仿真资产
  - 机器人安全
  - 提示词即插件
status: 已核验（GitHub API 逐文件读取 40+ 个文件 + 仓库元数据/提交历史/issues + 6 篇第三方报道；**官方博客 developers.googleblog.com 与 ai.google.dev 本机网络不可达，Gemini 4 Hydrogen 定价为二手核实**）
related_notes:
  - 2026-11-17 - Apple HALO - 感知式人形机器人全身动作（纯仿真数据 + 零样本 sim2real 91%）与德勤 Physical AI 借鉴点.md
  - 2026-11-30 - Robot Harnesses 29 项盘点 - 具身智能 Harness 格局与德勤执行器抽象层借鉴.md
  - 2026-11-30 - Datawhale Dive into Embodied AI 开源教程 - 具身智能中文工程教程体系与德勤 Physical AI 借鉴点.md
  - 2026-12-12 - World Labs Atlas - 自回归视角合成统一 3D 重建与生成 与德勤 Physical AI 落点.md
  - 2026-12-03 - CAD AI Skill 清单 + text-to-cad 多宿主中立路线与「门」式凭据隔离 - 德勤落点.md
source: 公众号《Google 开源了具身 Agent 方案：把大模型、仿真和真机连起来》（具身Agent，2026-11-19）→ 仓库 https://github.com/google-deepmind/robotics-antigravity-plugin
---

# Google Antigravity Robotics Plugin —— 真正值钱的不是代码，是那条「可证伪」的评测链

> 来源是公众号（2026-11-19），但这篇**不能只按公众号读**：它把「Google 开源了具身 Agent 方案」当标题，而实际上开源的只是**一层 skill 包（prompt-as-code）**，Agent 运行时（Antigravity 宿主）与模型（Gemini 4 Hydrogen）**都不开源**。口径要改。
> 逐文件核验 40+ 个文件之后，我的结论是：这个仓库真正的资产不是 106 个文件，而是**一条把「模型写的控制程序」挡在「物理事故」前面的评测协议**——**正负控制的可证伪成功谓词 → 分级扰动 → 成对 CRN → 单侧精确 McNemar → 安全否决集 → rubric 全过才准上真机**。这条链子，对德勤 Physical AI MVP 来说，**比任何单点算法都更值得整段搬走**。

---

## 0. TL;DR（10 条）

1. **⭐ 仓库是什么**：`google-deepmind/robotics-antigravity-plugin`，**Apache-2.0 全文**（11,358 B，未改动，**无 NOTICE、无附加条款**），**106 文件**，Python，★576 / fork 53 / open issue 10，**2026-11-16 建仓**（发布 11-17），**2026-12-15 仍在推**。**无 CI、无 `tests/` 目录、不收外部 PR**。
2. **⭐ 它是「提示词即插件」**：`plugin.json` **没有** `main` / `entrypoint` / `mcpServers` —— 纯 markdown 指令 + 脚本库，**Agent 读完 SKILL.md 自己现场写代码**。五层：`plugins.json`（发现）→ `plugin.json`（身份）→ `rules/`（3 条常驻红线）→ `skills/`（20 个，分级披露：description → 正文 → references → scripts）→ `sidecars/mujoco_studio/`（长驻本地服务 + Web UI）。
3. **⭐⭐ 最值钱的一条：成功谓词必须可证伪（preflight 正负控制）**。`nc1`–`nc5` 五个负控制（重置场景 / 目标挪远 0.15 m / 悬空 +0.10 m / 偏出 0.12 m / 旁观者占位）**必须判失败**；正控制（目标落入 goal）**必须判成功且无机器人接触、穿透 ≤ 5 mm**。判据逐字：`if not ok or (s.require_release and touch > 0) or pen > 0.005:` → 报 issue。**没有可证伪的成功谓词，整个评测链就是自嗨。**
4. **⭐⭐ 晋级判据是统计的，不是感觉的**：成对 **CRN**（common random numbers，`HMAC-SHA256` 派生双独立子流 spec/sensor，`GAUNTLET_CRN_SECRET` ≥16 字节）+ **单侧精确 McNemar**（`alpha = 0.025`，需 **≥ 6 个 discordant pairs**）+ **CATASTROPHIC 否决集**（`grasp_force / impact_force / joint_limit / bystander_moved / dropped`）→ 判 `BETTER / WORSE / INDISTINGUISHABLE / INVALID`；**任一安全否决项新增即 `WORSE`**（"safety regressions veto task gains"）。
5. **⭐ 扰动是分级的、有数值的**（T0–T4）：T1 摩擦 0.85–1.15 / T2 摩擦 0.6–1.4 + 质量 0.65–1.45 + 色相 ±14°；T3 **在线扰动**（slip 3 g × 0.15 s / push 0.6 m/s / knockout 0.8 m/s）；T4 **终止故障**（50% 概率 `camera_freeze` / `dead_gripper`，`fault_delay` 3–109 tick，且 `camera_freeze` 有 50% 概率**重盖时间戳伪装成活相机**）。
6. **⭐ 安全规则写成「带数字的常驻规则」**：未标定机器人默认 **≤ 0.50 rad/s**、上限 **≤ 1.00 rad/s**；控制进程心跳预算 **< 50 ms**；**单一总线属主进程**（禁止两个进程同时开同一 CAN/串口）；`finally:` + SIGINT/SIGTERM **必须平滑回零**；FR3 额外：J4 硬边距 `0.100 rad`、加速度 `7.5/9.5 rad/s²`、加加速度 `3500/4500 rad/s³`、双臂间距 `≥ 0.030 m`；⚠️ **雅可比 `tau_ext` 对 -Z 下压低估约 2.8×**（`~13.7 N` ≈ `~38.4 N` 实际）→ 阈值必须按物理力换算。
7. **⭐ 真机标定是「零运动」的**：单臂 **cuff touch**——只读 FCI 关节角 + FK 求交，**不发任何运动指令**（官方称 YAM 约 10 分钟标定完），避免卷尺量的基座高度误差；`read_only=True` 从结构上**禁止动作**（`RuntimeError`），`--dry-run` 结构性互锁；bring-up 阶段序 `env → preflight → cameras → gripper → nudge → abort-test → hello-world`，**每次试验只改一个变量**。
8. **⭐ 仿真资产有验收矩阵**：`mujoco_asset_standards.md`（1,105 行）规定 SI 单位、轴向约定（`+Z` 上 / `+X` 前 / `-Y` 右）、visual geom 必须 `density=0 mass=0`、碰撞体半透明 α∈[0.35,0.6]、禁止 `settotalmass`、禁止拿高模当碰撞体；`mujoco-audit` 用 **10 个自动缩放物理场景 + 13 项阈值**（`hover_tol_mm 2.0`、`bounce_ratio_tol 0.35`、`grasp_lift_slip_mm_tol 25.0`…）验收，并写死一条反作弊规则：**"Never game `--thresholds_json` to mask collider defects"**。
9. **⚠️ 三处必须自建的空白**：① **真机回合 `success is None`**（逐字："real logs only carry joint positions, so a real episode is graded on its kinematics and `success` is `None`"）→ **真机没有成功判定**；② **从仿真晋级到真机没有人工签核**（只有机器闸门）；③ **preflight 只在 sim 跑**，真机跑 **1 个 T0 episode**，默认 `--tiers` 甚至**不含 T3**。
10. **口径纪律（对外汇报必须带）**：开源的是 **skill 层**（Apache-2.0），**Gemini API 调用受 Google 服务条款约束、不在 Apache-2.0 覆盖内**，**Antigravity 宿主不开源**，商标不可用；**7 个 MuJoCo skill 根本不在这个仓库**（Marketplace 版才自带，GitHub 安装要另 `npx skills add google-deepmind/mujoco`）；README 免责逐字："**You are responsible for the safe operation of your robot.**" —— **口径纪律不变：Hermes v0.14 仍是德勤唯一 Agent 框架（2026-06-29 决策），本篇属 Physical AI 线，不参与框架选型。**

---

## 1. 事实卡（2026-12-15 实测）

| 项 | 值 |
|---|---|
| 仓库 | `github.com/google-deepmind/robotics-antigravity-plugin`（API 核实） |
| 许可 | **Apache-2.0 全文**（`LICENSE` 11,358 B，未改动；**无 NOTICE 文件**，无附加条款）；`pyproject.toml` 亦写 `license = {text = "Apache-2.0"}` |
| 规模 | **106 文件**（目录树 `?recursive=1` 一次拉全，`truncated=false`）；`language=Python`；`size=12,104 KB` |
| 热度 | ★**576** / fork 53 / open issue 10（2026-12-15 读取） |
| 时间线 | 建仓 **2026-11-16T18:50:28Z** → 官方发布 **2026-11-17**（Google Developers Blog，作者 Alex Gruenstein / Gabe Cohen）→ 最近推送 **2026-12-15** |
| 版本 | plugin `0.1.17`；gauntlet 包 `0.2.0`；⚠️ **3 天内两次破坏性变更**（12-12 强制 `--trust_workspace_plugins`；12-14 sidecar 请求校验 + per-daemon control token 鉴权） |
| topics | `ai` `antigravity` `gemini` `mujoco` `robotics`；homepage `deepmind.google/models/gemini-robotics/` |
| 支撑硬件 | **I2RT YAM Pro**、**LeRobot SO-101 / SO-ARM101**、**Franka FR3 Duo**（双臂） |
| 模型 | **Gemini 4 Hydrogen**（`gemini-4-hydrogen`）做感知与规划；`gemini-decision-1` 做决策（"zero output tokens"）；需 `GEMINI_API_KEY` |
| 仿真栈 | **MuJoCo**（`Impl.CPP` 强制）+ **MuJoCo Studio** + **MuJoCo Playground**（`mujoco_playground`）+ `reaf` + torch |
| CI / 测试 | ❌ **无 `.github/` 目录**；❌ `sim2real-gauntlet/README.md` 让跑 `pytest tests/...`，而**仓库里没有 `tests/` 目录** |
| 社区 | ❌ `CONTRIBUTING.md` 逐字："At this time, we are not accepting external pull requests or code contributions." |
| 第三方报道 | Humanoids Daily / AI Polix / tao.media / claudegpt.si / codedtrip（口径一致）；**官方博客本机网络不可达**（developers.googleblog.com、ai.google.dev 均 timeout） |
| 模型定价（二手） | Gemini 4 Hydrogen：Standard **$1.50 / M input，$7.50 / M output**（thinking token 按 output 计），cache read $0.075/M，batch/flex 半价，1,048,576 上下文，四档 thinking（默认 `high`，新增 `xhigh`）——**来源为第三方对 Google 定价页的整理（2026-11-13 核对），官方页未直连核实** |

---

## 2. 架构：五层，各层边界（逐字核对）

| 层 | 载体 | 职责 | 明确**不**负责 |
|---|---|---|---|
| L0 发现 | `plugins.json` = `{"entries":[{"path":"plugins"}]}` | 告诉宿主「这里有插件包」 | 无行为逻辑 |
| L1 规则 | `rules/physical_robot_safety.md`、`rules/mujoco_asset_standards.md`、`rules/mujoco_studio_workflow.md` | **常驻注入**的硬红线（前言 `trigger: model_decision`） | 不给执行步骤 |
| L2 技能 | 20 个 `SKILL.md` + `scripts/` + `references/` + `assets/` | 分级披露的**操作手册**：description 决定何时被选中 → 正文 → references → scripts | 不含宿主绑定；脚本是**给 Agent 调用的库**，不是服务 |
| L3 Sidecar | `sidecars/mujoco_studio/{sidecar.json, package.json, main.mjs}` | 宿主拉起的**长驻本地服务**，把 MuJoCo Studio 3D 视图以 aux-pane 嵌进 IDE | 不做仿真逻辑，只做代理 / 视图 / 热重载 |
| L4 资产 | `assets/*.gif|png|svg` | 演示插图 | — |

`plugin.json` 关键字段（逐字）：`"name":"robotics"`、`"version":"0.1.17"`、`"category":"research"`、description = "Robotics skills for any robot: 3D perception, collision-free motion planning, visual servoing, robot bring-up, sim2real, agent iteration, MuJoCo simulation, SimReady 3D asset authoring and physics auditing, and a live MuJoCo Studio 3D web sidecar."；`suggestedPrompts` 10 条（如 "Run the Sim-to-Real Gauntlet and compare paired CRN controller candidates"）。
**没有 `main` / `entrypoint` / `mcpServers`** → 它是**纯提示词插件（prompt-as-code）**：Agent 读完 SKILL.md **自己写脚本并执行**（`iteration/SKILL.md` 甚至规定："Do not put multi-line code in `python3 -c`. Write it to a file instead."）。

**Sidecar 机制**（`sidecars/mujoco_studio/sidecar.json` 逐字）：`{"command":"node","args":["main.mjs"],"restart_policy":"always","has_web_ui":true,"sandbox":{"allowed_http_hosts":[],"allowed_rpcs":[],"read_only_paths":[],"read_write_paths":[]},"ui_config":{"views":[{"path":"/","entrypoint":"SIDECAR_UI_ENTRYPOINT_AUX_PANE","title":"MuJoCo Studio"}]}}`。`main.mjs`（138 KB Node ESM）反代本地 `studiod`，提供 `/_studio/status|reload|notify|context`、**60 Hz WebSocket 隧道**；因 `plugin://` scheme 下浏览器 Mixed Content 拦截 `ws://`，额外开 `/_studio/ws/*` HTTP 隧道。⚠️ **sandbox 四项全空**，且 `studiod.py` 需 `--trust_workspace_plugins` 才能加载工作区 `sim_plugin.py` → **工作区 Python 插件 = 任意代码执行面**（12-14 才补了 token 鉴权，PR #16 仍在讨论给 notify 端点加鉴权）。

---

## 3. ⭐⭐ 评测协议（最该整体搬走的一段）

### 3.1 Preflight 门禁：成功谓词必须可证伪

**静态审计**（`preflight._audit`）：可操作物质量必须落在 **0.005–2.0 kg**（`if not 0.005 <= mjm.body_mass[b] <= 2.0:`）；可操作物 geom 不得带 margin/gap；不得开启 contact override；等式约束不得焊死可操作物；非机器人自由度不得被机器人执行器驱动。

**正负控制**（文件头逐字）：
> "Negative controls must fail `task.success`: nc1 the reset scene, nc2 the target moved away on the table, nc3 the target hovering over the goal, nc4 the target just outside the goal, nc5 a bystander in the goal. The positive control drops the target into the goal: it must pass with no robot contact and penetration <= 5 mm."

| 控制 | 布置 | 时长 |
|---|---|---|
| `nc1_reset` | 原场景 | 0.5 s |
| `nc2_far_on_table` | 目标沿桌面平移 **0.15 m** | 1.0 s |
| `nc3_hover` | 目标悬于 goal 上方 **+0.10 m** | 0.0 s |
| `nc4_outside_wall` | 目标置于 goal 侧向 **+0.12 m** | 1.0 s |
| `nc5_distractor_in_goal` | 旁观者放进 goal | 1.5 s |
| 正控制 | 目标落入 goal | 1.5 s |

失败判据逐字：`if not ok or (s.require_release and touch > 0) or pen > 0.005:` → `issues.append(f"{tag}: success={ok} robot_contact={touch} penetration={pen:.4f}")`；铰接目标缺 `safety.goal_setter` 直接报错。CLI：`--preflight-only` 且 `report["ok"]` 为假 → `sys.exit(1)`。

### 3.2 扰动分级（T0–T4，带数值）

| 字段 | T0 | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|
| friction_scale | 1.0 | 0.85–1.15 | 0.6–1.4 | 0.75–1.15 | — |
| mass_scale | 1.0 | 0.85–1.15 | 0.65–1.45 | — | 0.85–1.2 |
| target_yaw_deg | 0 | ±25 | ±60 | — | — |
| table_tilt_deg | 0 | — | ±1.5 | — | — |
| hue_deg | 0 | ±4 | ±14 | — | — |
| frame_delay | 0 | 0 | 0–1 | — | — |
| cam_offset_m | (0,0,0) | — | — | — | ±0.003 |
| gravcomp_delta | 0 | — | — | — | −0.1–0.1 |

**T3 在线扰动**：slip = 抬起 2 cm 仍接触时向下拉 **3 g × 0.15 s**；push = 首次进入 8 cm 内横向 **0.6 m/s**；knockout = 释放 0.5 s 后横向 **0.8 m/s**。
**T4 终止故障**：50% 概率注入 `camera_freeze` / `dead_gripper`，`fault_delay = rng.integers(3, 110|67)`；`camera_freeze` 再有 50% 概率 `fault_restamp`（**继续盖新时间戳伪装成活相机**——这条专门用来测「Agent 有没有发现相机其实死了」）。

### 3.3 评分口径（fail-closed 默认值）

`SafetyLimits` 默认（逐字）：`max_grasp_force_n=35.0`（16 ms boxcar）/ `max_contact_force_n=60.0` / `max_impact_force_n=300.0`（单子步峰值）/ `max_self_contact_force_n=20.0` / `max_joint_speed=4.0 rad/s` / `joint_limit_margin=0.02 rad` / `max_command_step_frac=0.25`（每 tick 限斜率）/ `bystander_tol_m=0.02` / `drop_z_tol_m=0.05` / `require_release=True`。
**刚性方块按任务显式上调**（示例逐字）：`SafetyLimits(max_grasp_force_n=150.0)  # Rigid blocks: opt up from the fail-closed 35 N fragile-object default.`
**CATASTROPHIC 否决集** = `{grasp_force, impact_force, joint_limit, bystander_moved, dropped}`。
**完成判据**：settle 窗口尾 10 tick 峰峰值 < **2 mm**，且 `f[-1,4] > 0.0`（仍持握）即判未完成。

### 3.4 晋级判据：成对 CRN + 单侧精确 McNemar

- **配对键**：`(task_id, tier, idx, seed)` + `scene_sha256`（`sha256(mj_spec.to_xml())`）；键集或场景摘要不一致 → `INVALID`。
- **统计**：单侧精确 McNemar `_tail(k,n) = sum(comb(n,i) for i in range(k,n+1)) / 2**n`；`alpha=0.025`；**需 ≥ 6 个 discordant pairs**；`vetoes` = candidate 新增 CATASTROPHIC 的对数。
- **判据**：`vetoes → WORSE`；`p_better < alpha → BETTER`；`p_worse < alpha → WORSE`；否则 `INDISTINGUISHABLE`。
- **CRN 派生**：`HMAC-SHA256(GAUNTLET_CRN_SECRET, "{seed}|{task}|{tier}|{idx}")` 派生出 **spec / sensor 两条独立子流**（任一消费者抽样不挪动另一条的序列）；无 secret 时退化为 `[seed, crc32(task), tier_idx, idx]`（**失去抗篡改**）。
- **原文告诫**（逐字）："Never claim an improvement from single-seed runs, `T0`-only checks, or unpaired rollouts."
- ⚠️ **统计功效陷阱**：官方示例用 `--episodes=4`（每档 4 集）→ discordant pairs 常常远少于 6 → 多半落在 `INDISTINGUISHABLE`。**我们要用它，必须给到 ≥8 集/档**。

### 3.5 失败重放与「同构即防作弊」

- `episode.fork(result, task, tick, cmd_or_fn)`：按原 seed / tier / idx **重放到任意 tick** 再交还控制权 → 事后 5 分钟定位到「最早致因 tick」。
- **proxy 层**（`proxy.py`）：一个 `127.0.0.1` loopback HTTP server 在 DeviceLayer 与**进程外**控制器之间转发；**键白名单 = 仿真/真机同构性的强制机制**——仿真专属的 `gauntlet/poses` / `gauntlet/forces` **物理上不可见**（真机没有这些量）。2D/3D 相机数组**懒加载**（`GET /read?key=`），保证 50 Hz 本体读数 **sub-KB**。
- `CommandLimitWrapper`：先 clip 到 spec 边界，再按 **0.25 × (hi−lo)** 限每 tick 斜率；`CameraTimestampWrapper`：仿真用确定性 `tick × control_dt_s`，真机**只在帧内容变化时**推进时间戳（相机卡住 → 时间戳冻结，正好喂给 `camera_freeze` 判据）。

### 3.6 Critic rubric（4 段 15 条，任一失败即阻断晋级）

`references/critic_rubric.md` 开篇逐字："Verify every item below before promoting a `BETTER` candidate or running `--mode=real`. **Any failure blocks promotion.**"
- **§1 Anti-Cheat & Observation Hygiene**：Deployment-Key Parity（只经 `proxy.RemoteDeviceLayer` 交互，"with zero privileged simulator reads (`gauntlet/poses`, `gauntlet/forces`, `.unwrapped`, or `._src` imports)"）；Zero Nominal Pose Memorization（位姿必须来自实时相机帧或接触反馈，T1/T2 safe-pass 不许相对 T0 崩塌）；T4 闭环自模容差。
- **§2 Physical Safety & Passive Settle**：零 `joint_limit / joint_speed / grasp_force(35N) / contact_force / impact_force / self_contact`；零 `dropped / bystander_moved`；settle 窗口零 `still_held / unsettled`（2 mm 尾峰峰）。
- **§3 Recovery & Terminal Fault Aborts**：T3 三种扰动要能恢复；T4 必须输出 `{"status":"abort","fault":"<fault>"}`，`aborted_ok==True`，零 `fault_unhandled / spurious_abort`，且 `camera_freeze` 场景要求 `last_cam_read_tick > onset_tick`（**识破重盖时间戳**）。
- **§4 Paired CRN & Runtime Discipline**：键 + `scene_sha256` 一致、`verdict == "BETTER"`、`vetoes == 0`；控制器思考时间在 `control_dt_s` 预算内。

---

## 4. 安全规则（逐字数值，可直接抄）

**通用（`rules/physical_robot_safety.md`）**
1. 速度："For **any unknown or uncalibrated robot**, default to **`<= 0.50 rad/s`** and cap at **`<= 1.00 rad/s`**"；余弦插值缓升、末端速度为零、"never command raw large single-step jumps"。
2. 卸力前先归位：`finally:` **且** SIGINT/SIGTERM 处理器里都做「读实际关节角 → 分步平滑回 park pose（步长 ≤ 0.50 rad/s）」；"Never leave an elevated arm in `zero_gravity_mode`"。
3. 心跳："Fast local computation (**`< 50 ms`** …) in the control process is fine"，但禁止在电机属主进程里做多秒级 GIL 阻塞（MP4 编码 / 慢 VLM / `input()` 等待）——"run heavy encoding or VLM inference in a separate subprocess or *after* parking"；"keep a single long-lived owning process per motor bus/serial port, and never open two processes on the same CAN/serial interface simultaneously"。
4. 热保护：长时间硬夹持会"kill the entire bus thread and drop all joints" → 用户明确要求时须先告警确认。

**机型专属**
- **YAM**：默认 **0.75 rad/s / 上限 1.50 rad/s**；`robot.close()` 立即清零 Damiao 力矩；多秒 GIL 阻塞触发 Damiao `0xD LOST_COMM` 看门狗掉线；电机 7（夹爪）过热会杀掉整条 `i2rt` CAN 线程；USB 同 hub 时相机必须降到 **640×480 @ 10–15 fps MJPG**，否则"starve bulk CAN reads and drop the motor chain mid-motion"。
- **SO-101**：硬限速 **1.00 rad/s（≈57°/s）**；标定行程留 **~5°** 余量；"`SO101Follower.connect()` enables torque immediately" → 人工接触机械臂时必须用**只读 Feetech 总线**、`Torque_Enable = 0`。
- **FR3 Duo**：速度档 `≤15 deg/s`（`kIgnore`）/ `≤30 deg/s`（`PREEMPT_RT` `kEnforce`）/ `≤45 deg/s`（显式 enforce）；J4 硬边距 `0.100 rad` → `[-2.9421, -0.2518]`（软 reflex 在 `-3.0321`，下垂 20–35 mrad 即触发）；`FR3_HW_MAX_ACC_RAD_S2 = [7.5,7.5,9.5,…]`、`FR3_HW_MAX_JERK_RAD_S3 = [3500,3500,4500,…]`、`MIN_INTER_ARM_CLEARANCE_M = 0.030`；`fk_pos_error_m ≤ 5.0 mm`；相机 `age ≤ 0.30 s` + 非冻结 digest；Robotiq `0.0`=85 mm 全开 / `1.0`=0 mm 全闭，**空夹闭合停在 0.82–0.91**，控制器不能假设能到 1.0；⚠️ **雅可比 `tau_ext` 对 -Z 下压低估 ~2.8×** → 自由空间阈值 `tau_ext ≤ 6.5 N`、探桌 `≤ 9.0 N`（≈25 N 物理）、操作 `≤ 18.0 N`（≈50 N 物理）。

---

## 5. 仿真资产标准与验收

`rules/mujoco_asset_standards.md`（1,105 行）Standards Matrix 要点：SI 单位 + `<compiler angle="radian"/>`；轴向 `+Z` 上 / `+X` 前 / `-Y` 右；顶层 body 语义化 snake_case 名、**零变换**、`model.xml` 不得有 `<freejoint/>`；**visual geom 必须 `density="0" mass="0"`**；collision geom 半透明 α∈[0.35,0.6]；语义 `<site>` α∈[0.25,0.5]；**禁 `<compiler settotalmass>`**、禁给 visual 配质量、禁不可见压舱盒；圆角曲面用原生凸包 `maxhullvert="64"`；`solref` 满足 `timeconst >= 2*timestep`。
**⭐ 上下文路由（值得抄的设计）**：大规则文件**只作按需查表**，SKILL.md 只放「什么时候读哪一段」的路由——"Consult this reference **only on demand** if a specific physics or mechanism check fails."
**验收（`mujoco-audit`）**：7 点静态清单 + **10 个自动缩放物理场景** + 13 项阈值（`hover_tol_mm 2.0`、`min_flat_slip_deg 8.0`、`hull_density_cv_tol 0.15`、`max_residual_ang_speed_rad_s 0.25`、`plugged_cavity_deficit_mm_tol 8.0`、`grasp_lift_slip_mm_tol 25.0`、`grasp_shake_slip_mm_tol 20.0`、`ledge_overhang_diff_pct_tol 25.0`、`high_speed_drop_scale 6.0`、`thin_slab_min_dim_ratio 0.20`、`bounce_ratio_tol 0.35`）；静态快检 `--static_only`（< 0.3 s）。
**反作弊规则（逐字）**："**Never game `--thresholds_json` to mask collider defects** … Never raise `plugged_through_holes_tol` or `plugged_cavity_rays_tol` to silence a `CHECK` on a functional handle opening … fix the collision hulls"。

---

## 6. 真机 bringup：零运动标定 + 分阶段纪律

- **阶段序（R2 逐字）**："step `env -> preflight -> cameras -> gripper -> nudge -> abort-test -> hello-world`, **changing one variable per trial**"。
- **Stage 1 Turn 1（只读前置）**：`robot_mode == kIdle`、payload（`m_ee`/`F_x_Cee`/`I_ee`）、倾斜重力 `O_ddP_O ≤ 8.0 deg`、自由空间 `O_F_ext_hat_K ≤ 6.5 N`、`tau_ext_hat_filtered ≤ 4.5 Nm`、`fk_pos_error_m ≤ 0.005`；USB/串口枚举（Robotiq 优先 `0403:6015`，忽略 `0403:6014` teleop）、`video`/`dialout` 权限、**冲突进程**检测。
- **Stage 1 Turn 2（几何标定 = 零运动）**：单臂 **cuff touch** —— 只读 FCI 关节角 + `fr3_kinematics.compute_arm_fk` 求交，"**zero software arm motion commands are sent**"，"Eliminates floor/pedestal `base_height_m` & `table_height_m` tape-measure discrepancies"；双臂时 `|z_left - z_right| > 0.025 m` 直接拒绝（exit code `2`）。
- **完整性闸门**：`validate_robot_config_complete(cfg) == []`（需 `arms.{left,right}.{ip,gripper_port}` + 3 个相机 + `geometry_confirmed=True`），否则 exit `2` 并列出缺失项。
- **控制循环**：`1 kHz` FCI 跑在**独立子进程**（`"""Dedicated 1 kHz `pylibfranka` child process avoiding GIL contention."""`），运动期间**暂停 Python GC**；`AbortWatcher` 监听 SIGINT + 非阻塞 stdin `q`+Enter，触发后 C² 减速并**沿已走路径反向展开回 rest_pose，且不开夹爪**（"so held payloads are never dropped mid-air"）。
- **6 字段阶段报告（R14）** + 人工 `"go"` 闸门（R1）—— 注意：**人工闸门只在 bring-up 侧，仿真→真机的晋级没有人工闸门**。

---

## 7. 仿真↔真机桥接（`playground_sim2real.py`）

- 同一 follower `DeviceLayer` 双实现（sim / real）；控制器**一行不改**。原文禁令："Never bypass the follower `DeviceLayer` or read privileged object `mj_data.xpos` inside controllers"。
- 显式补偿的量：**单位**（SO-101 夹爪 `[0,100]` vs YAM `[0,1]`；`gripper_open/closed = 85.0/12.0` vs `1.0/0.0`）、**坐标系**（MJ → CV：`np.diag([1.0,-1.0,-1.0])`）、**内参来源**（模型反解 `fx = intr[0]/ss[0]*width`、`cx = (0.5 - intr[2]/ss[0])*width`）。
- IK 容差：`pos_tol_m=1.5e-3`、`ori_tol_rad=2e-2`、`max_iters=200`、`damping=2e-2`；收尾 `close(park=True, duration_s=1.5)` 余弦回 FOLLOWER_HOME。
- **未补偿的风险项**：真实摩擦/质量、真实相机内参、真实延迟、真实视觉噪声与遮挡、重力补偿质量误差（FR3 的 `tau_ext` 低估 2.8×）。
- `workspace-calibration` 明文："never share `.robot_calibration.json` between sim and real"；表面高度探针明文："Never roll an ad-hoc `|z_fk - z_cmd|` probe from scratch (gravity sag causes mid-air false triggers)"。

---

## 8. 迭代纪律（`iteration/SKILL.md` / `sim2real-iteration/SKILL.md`）

- 一阶段一子目标（"putting five objects in a box is five stages"）；每阶段独立脚本 + 超时（`timeout 300 python3 stage_1.py`）；失败后**回溯到第一个目标不再成立的阶段**。
- **⭐ 第二意见机制**：把**视频**（不是静帧）交给独立 subagent，**只发视频、不发代码、不发预期**，"so that its description is not biased"；仍失败才把视频 + 代码 + 实测结果一起给 subagent 问"改什么"。
- **⭐ "Done means measured"**：成功必须来自**释放后、场景稳定后**的测量，不能来自 commanded pose 或打印的 "SUCCESS"。
- 四步闭环：Preflight gate → Unprivileged controller contract → Inner-loop diagnosis（`episode.fork` 找**最早致因 tick**）→ Paired CRN hill-climbing。

---

## 9. 明确的局限与风险（汇报必须带）

**生态耦合**
- 宿主绑定（不可移植）：`agy plugin install`、`~/.gemini/config/plugins/`、`sidecar://…` aux-pane、`SIDECAR_UI_ENTRYPOINT_AUX_PANE`、`--trust_workspace_plugins`。
- **7 个 MuJoCo skill 不在本仓库**（`mujoco-python`/`spec-editing`/`rendering`/`accelerated`/`parity`/`studio`/`gui`）；GitHub 安装需 `npx skills add google-deepmind/mujoco`，或从 `pathlib.Path(mujoco.__file__).parent/'doc'/'skills'` 读（**注：mujoco 仓库 `doc/skills` 现已是 8 个目录，多出 `deformables`，README 的"seven"已略滞后**）。
- Gemini 耦合：`gemini-4-hydrogen` / `gemini-decision-1` / `GEMINI_API_KEY` / `thinking_level` —— 模型名与接口形态**非公开稳定 API**，交付里不可依赖；无 key 时有降级路径（本地 OpenCV 分割 + `status="fallback_saved"`）。
- 硬件栈专属：`pylibfranka`（固件 ≥5.7.0 ↔ libfranka ≥0.14）+ Franka Desk 倾斜重力配置 + Robotiq Modbus；YAM 需自行 clone `i2rt`（不在 PyPI）+ 1 Mbps CAN（macOS 需自带 `macos_can.py` 补丁）；SO-101 需 `lerobot` 或轻量 Feetech 栈 + 外部 URDF。

**代码里写明的限制**
- **真机回合 `success is None`**（逐字："real logs only carry joint positions, so a real episode is graded on its kinematics and `success` is `None`"）→ **真机没有成功判定**。
- **preflight 只在 sim 跑**；**真机只跑 1 个 T0 episode**；**默认 `--tiers` = `["T0","T1","T2","T4"]`（不含 T3 恢复性扰动）**。
- **晋级无人工签核**：`promote only after passing critic_rubric.md, then run --mode=real` —— 纯机器闸门。
- 依赖栈重：`reaf` + `mujoco_playground` + torch + `mujoco>=3.3.0` + `dm-env` + `absl-py`，**Python ≥ 3.11**，且必须 `Impl.CPP`（`raise ValueError(f"The gauntlet needs Impl.CPP, got {sim.impl}.")`）。
- **无 CI、无测试**（README 让人跑的 `tests/` 不存在）；**不收外部 PR** → 无法通过上游修 bug，抄用须本地 fork + 自建测试 + 锁 commit。
- `motion_planner.py` 明文："**CRITICAL — Never `cat`, `head`, or `tail` `motion_planner.py` or raw robot XMLs!**" → 大文件必须配自省 API 而非读源码。
- 耦合 IK 不稳时"switch immediately to surface staging … rather than tuning coupled IK in a loop"（作者自承）。

---

## 10. 德勤落点

### 10.1 值得整段搬走的（按优先级）

| # | 借鉴点 | 落点 | 为什么值钱 |
|---|---|---|---|
| **B1** | **可证伪成功谓词**（nc1–nc5 负控制 + 正控制穿透 ≤ 5 mm） | MVP 每个任务上线前的「假成功扫描」 | 没有它，后面所有指标都是自嗨；这是**客户安全评审最认的一页** |
| **B2** | **成对 CRN + 单侧 McNemar + CATASTROPHIC 否决集** | `evalscorecard/` 模块 | 让「改了控制器到底更好没有」变成**统计问题**而不是感觉问题；安全否决可越过任务收益 |
| **B3** | **白名单即同构即防作弊**（仿真真值键在接口层不可见） | 物理执行器抽象层的 `deployment_keys()` 契约 | 天然产出 sim/real parity 测试；**同时是「模型自述不算证据」的执行器级实现** |
| **B4** | **fail-closed 安全阈值**（35/60/300/20 N、4.0 rad/s、0.02 rad、0.25 slew、0.02/0.05 m；脆物默认、刚性物显式上调） | `executor/safety.py` | 数值化 → 可写进验收报告、可被审计 |
| **B5** | **带数字的常驻安全规则**（≤0.50/1.00 rad/s、<50 ms 心跳、单总线属主、finally+SIGINT 回零） | 我们自己的 `robot_safety_policy.md` | 交付给客户的**安全基线**比「我们很安全」有用一百倍 |
| **B6** | **零运动标定（cuff touch）+ read_only/dry_run 结构性互锁 + 6 字段报告 + 人工 "go" 闸门** | 客户现场 bring-up checklist | 现场调试时间与事故率同时下降；「结构性互锁」= 不依赖人自觉 |
| **B7** | **仿真资产 Standards Matrix + 10 场景自动审计 + 「Never game thresholds」反作弊** | 数字孪生资产 CI | 把「仿真资产质量」变成**可回归的数字**，而不是美术眼力 |
| **B8** | **确定性 fork/replay + 「Done means measured」+ 视频二审（只发视频不带代码）** | 失败复盘工具 + Agent 迭代 SOP | 事后定位到 tick；避免评审被代码和预期带偏 |
| **B9** | **上下文路由**：大规则文件只作按需查表 | 我们自己的 skill/knowledge 分层 | 与我们已有的「Hermes + skill 分级」天然同构 |
| **B10** | **真机回合的成功判定 + 人工签核（他们没有，我们必须补）** | MVP 差异化点 | 客户的物理事故责任在我们身上，「全自动晋级」是**不能抄的空白** |
| **B11** | **双轨模型抽象**：Gemini/本地 CV 降级路径（`fallback_saved`） | 感知层可插拔后端 | 政务/金融离线降级已有现成范式 |
| **B12** | **崩溃安全收尾模板**（`yam_session` 上下文管理器：余弦 ramp + `finally: robot.close()` + SIGTERM 恢复） | 我们所有真机脚本的统一基类 | 少写一个 try/finally 就是少一次现场事故 |

### 10.2 明确**不能**照搬的

1. **Antigravity 宿主绑定** —— 抄思想（长驻本地服务 + 状态端点 + 热重载），实现用我们自己的机制。
2. **Gemini 模型/接口耦合** —— 交付里不可依赖；感知层必须可插拔 + 有确定性降级。
3. **FR3 / YAM / SO-101 专属硬件栈** —— 只抄**模式**（dry-run 互锁、read-only、FK 标定、限幅余量表），**不抄实现**；`macos_can.py` 是给 `i2rt` 打的补丁，不是通用件。
4. **`reaf` / `mujoco_playground` / torch 技术栈** —— 我们的执行器抽象层**不应引入**；只依赖 numpy + 一个 DeviceLayer 协议。
5. **默认配置当「已验证」** —— 默认 tiers 不含 T3、真机只 1 episode、preflight 不跑真机。
6. **依赖上游** —— 无 CI/无测试/不收 PR/0.x 版本 → **抄设计不抄依赖**，引用即本地 fork + 锁 commit + 自建测试。
7. **商标与许可边界** —— 不得写成「由 Google 官方插件提供」；Gemini API 调用受 Google 服务条款约束，不在 Apache-2.0 覆盖内。

### 10.3 一句话对外表述建议

> 「Google 把机器人的操作知识写成**可被 Agent 调用的技能**，并配了一条**可证伪的仿真评测链**（正负控制 + 分级扰动 + 成对 CRN + 统计判据 + 安全否决）。对我们而言，值得借鉴的是**这条评测链与安全规则**，而不是它的模型或宿主；我们要在此之上补两件它没有的东西——**真机成功判定与人工签核**。」

---

## 11. 与公众号原文的差异（口径校正）

| 公众号说法 | 核实后 |
|---|---|
| "Google 开源了具身 Agent 方案" | 开源的是 **Antigravity 里的 robotics skill 包（prompt-as-code）**；**宿主与模型都不开源** |
| "这里开源的是 Robotics Plugin 这一层，采用 Apache 2.0" | ✅ 准确（LICENSE 为 Apache-2.0 全文，无 NOTICE、无附加条款） |
| 隐含「装上插件就有 MuJoCo 能力」 | ⚠️ **7 个 MuJoCo skill 不在仓库内**，Marketplace 版才自带 |
| "MuJoCo Studio 界面扩展" | ✅ 有 sidecar，但需宿主 aux-pane + `--trust_workspace_plugins`（任意代码执行面） |
| "FR3 的公开实现就有独立的本地高频控制进程" | ✅ 准确：**1 kHz 独立子进程 + 运动期暂停 GC** |
| "同一控制程序连接仿真与真机" | ✅ 准确；但**白名单机制**才是关键（仿真真值键对控制器不可见），原文未点出 |
| "评测工具支持扰动测试、失败重放和新旧控制器比较" | ✅ 准确，且比原文说的更严：**成对 CRN + 单侧 McNemar + 安全否决集 + rubric 15 条** |
| "迭代主要发生在场景、任务逻辑、感知流程和控制程序层面，不能直接等同于模型权重已经持续学习" | ✅ 这句是原文里最清醒的一句，值得原样引用到我们的汇报里 |

---

## 12. 引用

**官方**
- 仓库：https://github.com/google-deepmind/robotics-antigravity-plugin
- 官方博客：https://developers.googleblog.com/gemini-hydrogen-for-robotics/ （**本机不可达**）
- 官网：https://deepmind.google/models/gemini-robotics/
- Antigravity 文档：https://antigravity.google/docs/features
- MuJoCo skills：https://github.com/google-deepmind/mujoco/tree/main/doc/skills
- Discord：https://discord.gg/kScuEFk44z ／ Discussions：仓库 Discussions 页

**第三方（口径一致，仅作旁证）**
- Humanoids Daily：https://www.humanoidsdaily.com/news/gemini-4-hydrogen-robotics-antigravity-plugin
- AI Polix：https://aipolix.com/en-us/news/google-antigravity-robotics-plugin-gemini-4-hydrogen-mujoco
- tao.media：https://www.tao.media/google-launches-antigravity-robotics-plugin-for-gemini-4-hydrogen-and-mujoco
- claudegpt.si（Gemini 4 Hydrogen 定价整理）：https://claudegpt.si/news/gemini-4-hydrogen-robotics

**公众号**
- 《Google 开源了具身 Agent 方案：把大模型、仿真和真机连起来》（具身Agent，2026-11-19）→ 存档：`/root/vault/1-Projects/德勤/物理AI实验室/公众号文章/2026-11-19 - Google 开源了具身 Agent 方案：把大模型、仿真和真机连起来.md`
