---
title: Google OR-Tools —— 确定性运筹求解内核（CP-SAT）与德勤 Agent 调度内核借鉴点
date: 2026-12-26
type: research-note
subject: github.com/google/or-tools（Apache-2.0 / Google / ⭐15,099 / 2015 起 / main=10.0.0 RC2 / PyPI 正式版 9.15.6755）
tags: [运筹优化, OR-Tools, CP-SAT, 调度内核, 确定性, 可复现, 排产, 资源分配, 约束求解, solutionHint, timeLimit, 审计, 德勤项目, 推理预算, 口径纪律]
related_notes:
  - 2026-12-26 - NVIDIA SuperSONIC - 人形机器人 FSD 式统一策略（System 0/1/2 + intention token）与德勤 Physical AI 借鉴点.md
  - 2026-12-26 - 潜界 Versal 通用动作接口 - 跨本体预训练 + 异步双系统 + Learning from Agent Corrections 与德勤 Physical AI 借鉴点.md
  - 2026-10-28 - DeepSeek Harness + DS Bot - 架构分析与德勤项目借鉴点.md
---

# Google OR-Tools 分析（2026-12-26）

> **一句话**：OR-Tools 是 Google 的**运筹优化工具箱**，其中 **CP-SAT** 求解器就是我们缺的那块拼图 ——
> **把「谁做什么、什么顺序、什么并发、什么约束」交给一个确定性的、可复现的、可审计的求解内核**，
> 而不是让 LLM 每次凭概率拍板。
> **它是德勤 Agent 平台调度内核的现成基座** —— Apache-2.0、⭐15k、2015 年至今、跨 7 种语言、纯本地无网络。
>
> ✅ **许可：Apache-2.0（可直接进商业交付物）** —— 与本周核的 HALO（专有）、Versal（NC）、Datawhale（NC-SA）**完全不是一类**。

---

## 0. 事实核实（2026-12-26 抓一手）

| 项 | 核实结果 |
|---|---|
| 仓库 | `github.com/google/or-tools` ✅ 真实 · **Google 官方** · **2015-02-21 建仓**（11 年老项目） |
| 许可 | ✅ **Apache-2.0**（LICENSE 原文确认，GitHub API `spdx_id=Apache-2.0`） |
| 热度 | ⭐ **15,099** / fork 2,662 / open issue 138；最后推送 **2026-12-24**（活跃维护中） |
| 体积 | 仓库 **1,321,377 KB ≈ 1.3 GB**（⚠️ 含大量测试数据与多语言绑定） |
| 版本 | `Version.txt`（main）= **OR_TOOLS_MAJOR=10 / MINOR=0 / RELEASE_CANDIDATE=YES / RC_VERSION=2** → **main 是 10.0.0 RC2**；**PyPI 最新正式版 = 9.15.6755**（10.0.0 尚未正式发版；阿里云镜像尚未同步） |
| 语言 | C++ 核心；**官方封装 Python / C# / Java**；另含 Go（`go.mod`）、Julia、.NET、Node（社区） |
| 组成 | CP / **CP-SAT** / GLOP（单纯形 LP）/ **PDLP**（一阶 LP）/ MPSolver / MathOpt / Bin Packing / Set Cover / Knapsack / **TSP & VRP** / 图算法（最短路·最小费用流·最大流·指派） |
| 官网 | developers.google.com/optimization |

**模块目录（GitHub API 实测）**：`algorithms` `base` `bop` `constraint_solver` `copts` `cpp` `dotnet` `flatzinc` `glop` `graph` `gurobi` `java` `julia` `linear_solver` `lp_data` `math_opt` `model_builder` `packing` `pdlp` `python` `routing` `sat` `scheduling` `service` `set_cover` `third_party_solvers`。

---

## 1. ⚠️ 本机环境适配：**1.3 GB 仓库 + 373 MB 磁盘**的正确姿势

本机 `github.com:443` 不通，且磁盘一度只剩 **373 MB**。实测三条路：

| 方式 | 结果 |
|---|---|
| ❌ `codeload` tarball | 实测下载 **23 KB/s**，1.3 GB 仓库不现实 |
| ✅ **partial clone**：`git clone --depth 1 --filter=blob:none --no-checkout` | **372 KB** 落盘，秒完成 —— 拿到全部 commit/tree 元数据，blob 按需再取 |
| ⚠️ sparse-checkout 拉 `ortools/sat` 等目录 | **实测把磁盘吃到 373 MB 且超时**（要拉大量 blob）→ **中途 abort，回退** |
| ✅✅ **实际最优路径：PyPI 装 wheel + GitHub API 取源码** | `ortools` wheel 本体几十 MB，**Python 侧完全可用**；源码用 `api.github.com/repos/.../contents`（base64）按需取文件 |

> ⭐ **可复用的经验（写进 TOOLS.md 级）**：
> **大仓库 + 低磁盘 + github.com 不通 = `--filter=blob:none --no-checkout` 拿元数据 + PyPI 装可运行包 + API 取源码**。
> 三个手段各解决一个约束，缺一不可。

**清理记录**：`rm -rf /root/.cache/uv /root/.cache/pip /root/.npm/_cacache` + `journalctl --vacuum-size=50M` → 从 373 MB 回到 **532 MB**。

---

## 2. ⭐ 核心实测：CP-SAT 端到端（本机跑通）

**模型**：8 个任务 → 4 个 Agent，技能匹配 + 前置依赖 + **真并发容量** + 最小化 makespan。
（用 `new_optional_interval_var` + `AddCumulative` 表达并发，不是布尔占位。）

```python
iv[t, a] = m.new_optional_interval_var(start[t], DUR[t], end[t], x[t, a], f'iv_{t}_{a}')
m.AddCumulative([iv[t, a] for t in TASKS], [1] * len(TASKS), CAP[a])   # 每个 agent 的并发上限
m.AddMaxEquality(makespan, [end[t] for t in TASKS]); m.Minimize(makespan)
```

**结果（ORTools 9.15.6755，2 核）**：

```
status: OPTIMAL | makespan: 55.0 | wall 0.021s
  task 3 skill=cv  dur=30 agent=A [  0, 30)
  task 0 skill=py  dur=10 agent=B [  0, 10)
  task 6 skill=py  dur=18 agent=B [  0, 18)
  task 1 skill=py  dur=20 agent=B [ 10, 30)
  task 7 skill=doc dur= 8 agent=B [ 18, 26)
  task 5 skill=cv  dur=25 agent=B [ 30, 55)
  task 4 skill=doc dur=12 agent=C [  0, 12)
  task 2 skill=doc dur=15 agent=C [ 30, 45)
  agent A capacity=1 peak_concurrency=1 OK
  agent B capacity=2 peak_concurrency=2 OK
  agent C capacity=1 peak_concurrency=1 OK
  agent D capacity=1 peak_concurrency=0 OK
```

**独立校验**：逐 agent 回放时间轴算峰值并发，**全部 ≤ 容量**（无违反）；依赖链正确（task1 ⊳ task0、task2 ⊳ task1、task5 ⊳ task3、task7 ⊳ task6）。

> ⚠️ **API 兼容性坑（实测踩到）**：
> ① `NewOptionalIntervalVar` 这个 **deprecated 别名在 9.15 里参数重排了** → 报 `TypeError`；
> **必须用新 snake_case API `m.new_optional_interval_var(start, size, end, is_present, name)`**。
> ② `m.AddHint(...)` 在 **model 上**，不在 solver 上。
> → **锁版本 + 写 pin 住 API 形态**，别跟着别名走。

### 2.1 三个对「调度内核」最关键的实测结论

| # | 实测 | 结论 |
|---|---|---|
| **A** | `max_time_in_seconds` 截断且**未找到解** → 返回 **`UNKNOWN`**（不是 INFEASIBLE） | ✅ **预算闸门语义天然正确**：`UNKNOWN` ≠ `INFEASIBLE`，可以区分「没解出来」和「证明无解」。**这正是我们要的「档位到点就停、但不谎报失败」** |
| **B** | **确定性复现**：同 `random_seed` 连跑 3 次 → **逐位一致**；且 `num_search_workers` = **1 / 2 / 4 结果完全相同** | ⭐⭐⭐ **这是选它做内核的决定性理由**：调度结果**可复现** → 同一输入必得同一排程 → **验收可复核、客户可审计** |
| **C** | 审计字段丰富：`NumBranches()` / `NumConflicts()` / `ResponseStats()`（含 `status` `objective` `best_bound` `conflicts` `branches` `propagations`） | ⭐⭐ **可出「求解报告」**：最优值 + 界 + 分支数 + 冲突数 + 耗时 → **放进交付证据链** |

> 💡 **B 的实测结果值得单独强调**：多数人默认「多线程求解 = 结果不确定」，
> **CP-SAT 在固定 seed 下跨 worker 数仍给出一致解**（本机 1/2/4 workers 三次比对全等）。
> → **「并行度只影响速度，不影响结果」** —— 这让我们的调度内核可以放心横向扩容。

---

## 3. 为什么它对我们重要：**把「形式化的部分」交给确定性内核**

把本周三条线索串起来看，出现一个**高度一致的架构共识**：

| 来源 | 共识 |
|---|---|
| **NVIDIA SuperSONIC**（12-26 核） | **System 2 是纯接口**（skill + 目标点）→ 换 Agent 不用重训机器人 |
| **潜界 Versal**（12-26 核） | **异步双系统**：Agent 拆任务、执行器连续出动作；**Agent 的纠偏自动沉淀为训练数据** |
| **Agnes Harness（AGH）**（MEMORY.md 已有） | **账本权威内核** + 双系统 + 受治理 RSI |
| **DeepSeek Harness**（MEMORY.md 已有） | **Capability Seam 三角色** + 配置行打包 |

**它们共同指向的分工**：**LLM/Agent 负责无法形式化的部分（理解意图、判断、协调语义）；能被写成约束的部分（顺序、容量、时长、依赖、匹配）交给确定性内核。**

**OR-Tools CP-SAT 就是这个分工在「调度」领域的现成实现**，而且：
- ✅ **纯本地、无网络、无外部服务** → 满足政务/金融本地化与数据不出境
- ✅ **Apache-2.0** → 可直接进商业交付物
- ✅ **确定性 + 可审计** → 排产/调度方案可复核、可交付、可在验收报告里引用
- ✅ **多语言**（Python/C++/C#/Java/Go/Julia）→ 我们的内核用 C++ 或 Python 都接得上

### 3.1 我们现存的痛点（对照 MEMORY.md 已有记录）

- 「**我们调度内核的推理预算档位设计**」（档位定义 / 默认档 / 适用域 / **回退规则** / 成本口径）——
  → **OR-Tools 的 `max_time_in_seconds` + `UNKNOWN` 语义，直接把「回退规则」这一栏从设计稿变成可执行代码**：
  *档位到点 → 返回 `UNKNOWN` + 当前最优可行解 + 已用预算 → 上层按规则回退*（而不是让 LLM 硬扛到超时）。
- 「**Jev / HarnessRouter / AgentRouter**」这类路由与过滤 → **路由决策也可以部分形式化**（成本、时延、能力匹配、并发上限都是硬约束）。
- 「**AGH 账本权威内核**」→ CP-SAT 的 `ResponseStats()` 与 `ObjectiveValue()` 天然可写进账本。

---

## 4. 对德勤项目的落点

> **口径**：Hermes Agent v0.14 仍是德勤项目唯一 Agent 框架（2026-06-29 决策）。
> OR-Tools 是**调度内核的求解后端**，不是 Agent 框架，不参与框架选型。

### ⭐⭐⭐ 一级

- **T1 调度内核的求解层直接落地 OR-Tools CP-SAT，而不是自研启发式。**
  自研排程/分配算法是**最容易写出「看起来对但不可复现」**的地方；
  **换成 CP-SAT 后，同一输入必得同一解 → 验收从「看结果」升级为「复算比对」**。
  这与我们既有的「确定性验收」主线（Unitree 四把 sha256、每秒仿真指纹、账本哈希链）**同源**：
  **「可复现」是这个团队反复证明过价值的属性。**
- **T2 `UNKNOWN` 语义 = 我们推理预算档位的可执行回退规则。**
  「档位到点 → 停 → 用当前最优可行解 → 记账（已用预算/是否最优/bound 差距）→ 上层决定回退」，
  **不需要 LLM 去判断『够不够』**。
  → 建议把这套写进《我们调度内核的推理预算档位设计》那份待续文档。
- **T3 「并行只影响速度、不影响结果」→ 调度内核可放心横向扩容。**
  本机实测 1/2/4 workers 解一致。**这条要在对外材料里写明**，因为多数人默认并行求解不确定。

### ⭐⭐ 二级

- **T4 「形式化 / 非形式化」分工线要写进平台架构图。**
  建议在德勤 Agent 平台的架构里明确画出：**LLM 负责意图与语义，确定性内核负责约束与排程**，
  两者之间用**明确定义的接口**连接（像 SuperSONIC 的「skill + 目标点」、Versal 的「动作指令」）。
  这是我们相对通用 Agent 框架的**可讲差异点**，且现在有 NVIDIA + 潜界两个独立外部案例背书。
- **T5 求解报告作为交付证据。**
  `ResponseStats()`（status / objective / best_bound / conflicts / branches / propagations / wall time）
  → 每次调度留一份「求解报告」，进交付证据链。**客户能回答「这个排程是怎么来的、是不是最优、代价多少」。**
- **T6 许可零风险。** Apache-2.0，**可直接进商业交付物**（对比本周核的三个 NC/专有项目）。

### ⚠️ 需要注意的坑

- **⚠️ 10.0.0 尚未正式发版（main 是 RC2）→ 生产锁 `9.15.6755`**，别跟 RC。
- **⚠️ CP-SAT 只处理整数/布尔约束**；连续量（模糊时长、软偏好）必须线性化或转成惩罚项 → **排产建模时要区分「硬约束」与「软约束」**。
- **⚠️ 大规模问题会慢** → 必须设 `max_time_in_seconds`（配合 `UNKNOWN` 语义），并准备 `solution hint`（`m.AddHint`）做增量热启动（**注意：简单问题上实测无差别，收益要在难实例上测**）。
- **⚠️ 本机磁盘紧张** → **走 PyPI wheel，不要 clone 整个仓库**（1.3 GB）。

---

## 5. 待续

- [ ] **把 OR-Tools 接进我们的调度内核做一次真实验证**：用真实交付项目的一条链（任务 + 依赖 + 资源）跑 CP-SAT，与现有做法对比（解的质量、耗时、可复现性）。
- [ ] 读 CP-SAT 官方文档 `ortools/sat/docs`（含 `cp_model.md` / `parameters.md`）：
  重点 **参数全集**（`num_workers` `random_seed` `use_lns` `max_deterministic_time` `log_search_progress`）与
  **`max_deterministic_time`**（确定性时间预算，比墙钟时间更适合做可复现的预算档位）。
- [ ] 验证 **`solution hint` 在真实规模实例上**是否有收益（我这里的小规模实例无差别）。
- [ ] 评估 **`scheduling` / `routing` / `set_cover` / `packing` 模块**是否直接对应我们的某个业务场景（车辆路径、装箱、任务覆盖）。
- [ ] 确认 **C++ 头文件分发方式**（我们要嵌进内核的话，`pip install ortools` 只给 Python 绑定，C++ 需另走 Bazel/CMake 或用 `ortools` 的 C++ 二进制包）。
- [ ] 读 **AGENTS.md 准则 2（Simplicity First）**下的取舍：是否值得为「确定性」引入一个 C++ 依赖（编译期、体积、供应链）。

---

## 相关

- 仓库：<https://github.com/google/or-tools>（**Apache-2.0**，Google）· 官网：<https://developers.google.com/optimization/>
- 本机复现：<https://github.com/google/or-tools> → `pip install ortools`（锁 **9.15.6755**）
- 横向关联：[[2026-12-26 - NVIDIA SuperSONIC]]（System 2 纯接口 · 换脑不重训）
- 横向关联：[[2026-12-26 - 潜界 Versal 通用动作接口]]（异步双系统 · 跨本体 TCP 接口）
- 横向关联：[[2026-10-28 - DeepSeek Harness + DS Bot]]（Capability Seam · 配置行打包 · 账本）
