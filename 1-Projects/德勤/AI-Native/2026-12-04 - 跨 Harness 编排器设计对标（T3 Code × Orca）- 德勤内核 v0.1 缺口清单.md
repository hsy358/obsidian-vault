---
title: 跨 Harness 编排器设计对标（T3 Code × Orca）—— 德勤内核 v0.1 缺口清单
date: 2026-12-04
type: analysis-note
project: 德勤 / AI-Native
status: 已完成源码级核验 · 7 处缺口定位到文件行号
owner: 何大人
source_article: 2-Areas/公众号文章/2026-12-03 - 拆开 T3 Code 和 Orca：跨 Harness 多 Agent 编排器怎么设计？.md
related_notes:
  - 2026-11-05 - 德勤 Agent 调度内核原型 v0.1 - 实现与验收.md
  - 2026-11-05 - 德勤 Agent 平台借鉴清单 v1（Autoloop×Super-agent×DSH）.md
  - 2026-10-02 - T3Code 远程Agent控制面.md
  - 2026-07-19 - Orca：1.4万+Stars的开源AI编码神器.md
tags: [德勤项目, 调度内核, T3Code, Orca, 跨Harness, 对标分析, v0.2规划]
---

# 跨 Harness 编排器设计对标（T3 Code × Orca）—— 德勤内核 v0.1 缺口清单

> **来源**：公众号「架构师（JiaGouX）」2026-12-03《拆开 T3 Code 和 Orca：跨 Harness 多 Agent 编排器怎么设计？》
> **本文不是转述**：文章的全部关键技术主张，我已逐条拉取 **T3 Code 提交 `7eba80e43120`** 与 **Orca `main` 分支 orchestration.mdx** 原文核对，
> 下文每个「已核实」标记都附了文件与行号。**文章的技术主张基本全部成立**，可以直接采信。
> **本文目的**：把这篇文章翻译成**德勤内核 v0.1 的具体改法**——不是"借鉴清单再加一条"，而是定位到现有代码的哪一行。

---

## 0. 一句话结论

文章的核心论断是：**「编排器要管理的是多个有状态的执行环境」**——
一次调用返回了，任务却未必结束；任务已经结算，进程也可能还活着。

**这个论断正好命中德勤内核 v0.1 的两个真实缺口**：

| 缺口 | v0.1 现状 | 出处 |
|---|---|---|
| **A. 写回没有 attempt 级 fencing** | `_finish` 只按 `run_id` 更新，迟到回报会覆盖新一轮进展 | `dispatch.py:290` |
| **B. `running` 态永不回收，会楔死组限** | 只捡 `queued`；`running` 行永远不释放，却一直计入组限 | `dispatch.py:241` / `store.py:179` |

v0.1 已经踩过一次「链级 vs 轮次级」的坑（2026-11-05 缺陷 1）。**这次是同一个坑的另一半**：不是熔断计数错位，而是**执行权归属错位**——谁有资格更新当前状态，没被编码进 schema。

---

## 1. 已核实的 T3 Code 机制（源码级）

> 仓库 `pingdotgg/t3code`，commit `7eba80e43120c8533738e7b5149f5b08b7ab0b14`，MIT 许可。

### 1.1 适配器能力声明：同名方法 ≠ 同等能力

`packages/provider-core/src/server/ProviderAdapter.ts`（35.8 KB）

| 行号 | 声明 | 语义 |
|---|---|---|
| 780 | `canResumeAfterRestart?: boolean` | 重启后能否恢复会话；注释：「False keeps conversations alive when the provider cannot restore them after a restart.」 |
| 784 | `hasPendingBackgroundWork?: Effect.Effect<boolean>` | 查询后台工作 |
| 795 | `backgroundTasksEndWithProcess?: true` | **仅当后台任务与工具调用确实随进程结束时才可置 true**；否则「threads must keep Waiting」 |
| 823 | `injectHistory?` | 历史注入（可选扩展点） |
| 837 | `steerTurn` | 运行中追加输入 |
| 866–871 | `stopSubagent?` + `requestedAt?` | 注释：「A delayed Stop must not interrupt a task resumed after this request.」→ **迟到的停止不能影响恢复后的任务** |
| 893 | `rollbackThread`（**非可选**） | 接口存在 ≠ 每个 Provider 支持；回滚要 Provider 层兜住 |
| 75 | `maxRuntimeMode: Schema.optional(RuntimeMode)` | 管理员设定的权限上限，由 Provider 透传 |

**附带发现（文章没写、但更值钱）**：`ProviderAdapter.ts:164–172` 有 `steer.updated` 事件，
`status: pending | completed | cancelled`，带 `atPromptStart` 标记。
> 原文：「A steer the provider queued stays `pending` until the agent reads it; `cancelled` if dropped unread.」

即：**追加输入本身有独立生命周期**，不是"发出去就没了"。这条对德勤的 ask/answer 卡片回路直接适用。

### 1.2 `writeIfRunCurrent`：执行权 fencing 的标准写法

`apps/server/src/orchestration-v2/EventSink.ts`（54.6 KB）

- **L141–152** 输入契约：
  ```ts
  readonly writeIfRunCurrent: (input: {
    readonly commandId?: CommandId;
    readonly threadId: ThreadId;
    readonly runId: RunId;
    readonly activeAttemptId: RunAttemptId;   // ← 执行权归属
    readonly expectedStatus: OrchestrationV2Run["status"];
    readonly unlessInterruptRequested?: { requestId; resultId };
  }) => ...
  ```
- **L572–590** 判定：
  ```sql
  SELECT status, json_extract(payload_json, '$.activeAttemptId') AS active_attempt_id
  FROM orchestration_v2_projection_runs
  WHERE run_id = ${input.runId} AND thread_id = ${input.threadId} LIMIT 1
  ```
  → `current.status !== input.expectedStatus || current.active_attempt_id !== input.activeAttemptId` 则 `committed: false`，
  **不追加事件、不入队动作**。
- **L593–606** 可选的中断守卫：中断请求已存、对应结果未存 → 本次提交也被拒。
- **L645 / L669** 另一个入口还多一道 `expectedLastRunOrdinal` 顺序守卫。

**三条要点（德勤可直接照抄）**：
1. **检查与更新必须在同一事务内**——文章原话：「检查与更新不能拆到事务两边，否则检查通过之后仍可能发生重派。」
2. `activeAttemptId` 判的是「**这次执行还有没有资格更新当前状态**」；
   `commandId` 判的是「**同一条命令又来了**」。两者都不等于外部操作恰好执行一次。
3. 拒绝时返回 `committed: false` + 空 `storedEvents`，**不是抛错**——迟到回报是正常业务流，不是异常。

### 1.3 Outbox 的边界（文章讲得很克制，值得抄这个态度）

- 命令决策阶段**不做外部 I/O**；一笔事务提交事件、投影、命令回执与 Outbox，**提交后**才通知 Effect Worker 执行动作。
- **事务只覆盖数据库，不覆盖"启动操作系统进程"**——进程启动永远不是原子的。
- **重复执行策略必须自己写**：重试同一条动作可能多启动一个进程 → 需关联**稳定的执行编号**，先查是否已有对应执行；**无法确认时把状态留作"待核对"，不能直接认定"没启动"**。
- 与已丢失 Provider 进程绑定的 effect，恢复时**不再执行**。

> 📌 这段正是德勤基线 1「唯一写入点 + 单事务 + Outbox」的实现细则来源，
> 借鉴清单 v1 只写了「所有状态变更走一个事务；外部副作用提交后才执行」，**没写"事务管不到进程启动"这一层**。

---

## 2. 已核实的 Orca 机制

> 仓库 `stablyai/orca`，`docs/site/content/docs/cli/orchestration.mdx`（16.3 KB），MIT 许可。
> 与 vault 内 2026-07-19 那篇 Orca 笔记**是同一个项目**（stablyai/orca），无歧义。

### 2.1 Task 与 Dispatch 分离（核心）

- **L31**：「**Dispatch** — one attempt of a task on a terminal; **lifecycle authority for `worker_done`**」
- **L35**：「Completion authority comes from the active dispatch context.
  Worker completion messages should include **both `taskId` and `dispatchId`**」

即：**完成事件必须携带"哪一次尝试"的标识**，否则无法判断回报是否有资格结算任务。

### 2.2 `worker_done` 的 `succeeded` 不等于"可上线"

- **L72** 原文：「`worker_done` requires `--outcome succeeded|failed`. `failed` means only that the worker could not finish
  (e.g. no access to the repo). **Finished work is `succeeded` even when results are bad** (e.g. tests found bugs);
  list the problems in the body.」

> 📌 **对德勤汇报口径的直接价值**：「任务成功」与「结果达标」是两个字段，不能共用一个 succeeded。
> 德勤内核基线 3「指令数据分离」的同类原则应扩展到**结果语义分离**。

### 2.3 Settled / Ended / Destroyed：三层，不是一条流程

- **L203 Settled**：Dispatch 已有结果。worker 未回报就退出 → Orca 把 Dispatch 记为失败，Task 回到 `ready`；
  触发熔断则 Task 也失败。`stopReason: exited` 能确认进程退出；**`lost` 不能**（可能是窗格关闭、连接丢失、恢复时无法核实）。
- **L204 Ended**：会话已休眠、记录保留，**不等于销毁、仍可继续用**。
- **L205 Destroyed**：**已取得进程退出的证据**。`worker-stop` 无法确认时退出码非零 + `stop_unknown`；`worker-release` 做完成后清理，
  `release_pending` / `release_unknown` 三态。
- **L207 关键句**：「Silence, a timeout, or `unverifiable` liveness supplies **no proof of exit**;
  a settled Task can still have live or unverifiable resources. **`worker-abandon` fences the assignment
  without killing the process or proving exit**.」

> 📌 **`worker-abandon` 就是 fencing 的一个具体形态**：作废"这次尝试的完成权"，但不杀进程、不假装进程已死。
> 这正好回答了何大人在内核里最难的那个问题（见 §4 缺口 B）。

### 2.4 决策门与幂等

- **L180**：「The first resolution is kept. Repeating it succeeds; **a different resolution fails with `answer_conflict`**.」
  → 决策项不因重试被悄悄改写。

### 2.5 消息投递 ≠ 上下文已更新

- 普通消息发送回执**只证明消息已保存**；终端 Agent 靠 `orca orchestration check` **主动取信**（FIFO 取最早未读），
  `--peek` / `--all` 只看不消费。
- 「即使邮件已经取走，也不证明 Agent 修改了代码，或修改符合新决定。」
- **权限审批单独处理**：默认只有人能批准 worker 的权限请求；开启「允许协调者批准」后协调者才可代批，
  **且由 worker 所在机器的设置决定**。
- → 「**等待审批应当单独记录**，不能因为长时间没有输出就误判失败，再启动一个相同 worker。」

---

## 3. 德勤内核 v0.1 的 7 处缺口（已定位到行号）

> 审阅对象：`/root/vault/1-Projects/德勤/AI-Native/kernel/agent_kernel/`（1357 行，Python 3.12，仅标准库）

### 缺口 A｜写回没有 attempt 级 fencing ★★★★★ P0

**现状**（`dispatch.py:290`）：
```python
"UPDATE runs SET state=?, finished_at=?, result=?, failure_reason=? WHERE id=?",
(state, iso_now(), output[:4000], reason, run_id),
```
只按 `run_id` 更新，**无状态校验、无执行编号校验**。

**后果**：任务 T 交给执行 A1，超时后重派 A2；A1 迟到的回报会把 A2 的新进展覆盖成 A1 的旧结果。
这就是文章图 2「重试与迟到」描述的场景。

**改法**（照抄 T3 Code）：
1. `runs` 表加 `active_attempt_id` 列；每次派发生成 `attempt_id` 并写入。
2. `_finish` 改成 CAS 写回：
   ```sql
   UPDATE runs SET state=?, ... WHERE id=? AND state=? AND active_attempt_id=?
   ```
   命中 0 行 = 过期回报 → 记 `late_result_discarded` 事实，**不报错、不覆盖**。
3. 状态检查与更新**必须同事务**（`Store.apply()` 已经是单事务，天然满足）。

**新增验收用例**：`test_late_attempt_result_does_not_overwrite` —— A1 结果在 A2 之后到达，断言 A2 的 state/result 不变。

**第三例证据（2026-12-06 追加）**：Forma 的 goal planner 给出**服务端侧**的等价三件套（详见《2026-12-06 - Forma ... 落点》）：
1. **服务端 `revision` 比对拒绝陈旧写回**（客户端须带上次看到的 `revision`，不一致即拒）——比 `attempt_id` 更轻的等价实现；
2. **失败原子丢弃**（staged outputs / definitions / cache updates 全退）——补上「不回滚也会留半成品」的漏洞；
3. **产物 SHA-256 receipt**（`ran` + 绝对路径 + 摘要）。
> ⚠️ 三者**必须一起上**：单独 CAS 不够（仍留半成品）；单独回滚不够（仍会被陈旧写回覆盖）。

---

### 缺口 B｜`running` 态永不回收 + 进程存活维度缺失 ★★★★★ P0

**现状**：
- `dispatch.py:264`：**先**把 state 置 `running`，**再**调 `executor.run(task)`。
- `dispatch.py:241`：`dispatch_pending` **只** `SELECT * FROM runs WHERE state = 'queued'`。
- `store.py:179`：`count_active_in_group` 统计 `state IN ('queued','running')`。

**后果（两个叠加故障）**：
1. 内核在「已标 running、未起进程」时崩溃 → 该行**永远停在 running**，重启后既不重派也不回收 → 孤儿行。
2. 内核在「进程已起、`_finish` 未跑」时崩溃 → 进程可能仍在跑、仍在写文件，而库里停在 running
   → **文章的核心论断：「数据库能拒收旧结果，旧进程却可能仍在写文件。」**

**更糟的耦合**：因为 `running` 行永不释放，`count_active_in_group` 会**单调增长**，
`deferred_by_group_limit` 会把整组**永久楔死**——所有新事件无限期被拒派，且无告警。

**改法**（照抄 Orca 三层 + T3 Code 注释）：
1. `runs` 拆成两个维度：
   - `task_state`：`queued / running / settled / failed / cancelled`（任务结算维度）
   - `process_state`：`unknown / alive / exited / unverifiable`（进程存活维度）
2. **不要用二值判断替代三值**——Orca 的 `stop_unknown` / `release_pending` / `release_unknown` / `lost`
   说明「**无法确认**」必须是一等状态，不能塞进 `failed` 或 `alive`。
3. 加 **Watchdog 回收扫描**（正好命中借鉴清单 v1 的 P1-4，v0.1 已知限制 #4）：
   - `running` 且 `started_at` 超过 TTL → 标 `process_state='unverifiable'`，**不自动重派**，
     转人工核对（对齐 Orca「Silence, a timeout... supplies no proof of exit」）。
   - 只有确认 `exited` 才允许重派；`unverifiable` 时**新执行必须用独立 cwd**，不与旧执行共享可写资源
     （Orca `worker-abandon` 语义）。

**新增验收用例**：`test_running_state_recovered_by_watchdog`、`test_unverifiable_process_not_auto_retried`。

---

### 缺口 C｜审批等待没有独立状态 ★★★★☆ P0（v0.2 已在计划内）

**现状**：`rules.py:205` 的提示词模板里有 ask 卡片格式（`{"ask":[{"title","text","options","key"}]}`），
但 runs 的状态机里**没有 `waiting_approval`**——v0.1 已知限制 #1、P0 项「ask/answer 卡片回路」。

**文章依据**：Orca 把权限审批与普通协作问答**分开**；「等待审批应当单独记录，不能因为长时间没有输出就误判失败，
再启动一个相同 worker。」

**改法**：
1. 状态机加 `waiting_approval`（与 `queued/running/settled` 并列，**计入 active 计数**）。
2. 审批事件带 `requestId`；回答事件带同一 `requestId` → 与 T3 Code 的 `unlessInterruptRequested`
   守卫同构：**请求已存、结果未存 → 拒收后续写回**。
3. 借 Orca 的 `answer_conflict` 语义：同一 `requestId` 的**首个答案生效**，重复同答案成功、
   改答案报冲突——**决策不被重试悄悄改写**。

**顺带**：T3 Code 的 `steer.updated`（pending/completed/cancelled）说明**追加输入本身有生命周期**，
德勤的 ask/answer 也应有「已投递 / 已读 / 已丢弃」三态。

---

### 缺口 D｜没有命令级幂等键 ★★★★☆ P0

**现状**：只有 `events.fingerprint` 做**事件级**去重（`events.py:89`），**没有 command 级幂等**。
借鉴清单 v1 的 P1-2「Ticket/Assignment 生命周期内可多个 → 天然支持换执行器/重试」在**概念上**有了，
但**落地上没有幂等键承载重试**。

**文章依据**：T3 Code `commitCommand` 先按 `commandId` 插入回执，重复命令返回已有记录；
`writeIfRunCurrent` 的输入里也**可选带 `commandId`**（`EventSink.ts:143`）。

**改法**：`commands` 表（`command_id` 主键 + `run_id` + `receipt_json`），
派活前先插回执；重复 `command_id` 直接返回已有回执，**不再触发外部动作**。

---

### 缺口 E｜适配器没有能力声明层 ★★★☆☆ P1

**现状**：内核 `AgentSpec{name, use, access, command}` 是**厂商中立**的（基线 7，验收友好），
但也**只有"厂商中立"没有"能力声明"**——`use` 的取值（`hermes-chat` / `dryrun`）不告诉调用方"这个执行器能做什么"。

**文章依据**：T3 Code 的 `ProviderAdapterV2SessionRuntime` 用**可选成员 + 布尔声明**表达能力边界；
文章结论：「**适配器需要说明底层能做什么**。恢复会话、运行中追加输入、回滚对话各有条件，
不能有了同名方法就当作能力相同。」

**改法**：在 `AgentSpec` 旁加一张 `capabilities` 声明（**不破坏厂商中立**——只描述能力，不提厂商名）：

```python
@dataclass(frozen=True)
class AgentCapabilities:
    can_resume_after_restart: bool = False
    can_steer_active_turn: bool = False
    can_rollback_thread: bool = False
    background_tasks_end_with_process: bool = False
    supports_approval_pause: bool = False
```
> 这样"上层知道哪里不能做，才有机会选择别的路径"（文章原话）——
> 例如不支持 `can_steer_active_turn` 的执行器，就**安排到下一轮**而不是假装能中途插话。

**第三例证据 + 升级建议（2026-12-06 追加）**：Forma 的 goal planner 用的是**类型化依赖声明**，不是布尔堆：
producer 声明 `kind: "cad"`，consumer 声明 `requires: {"source":"cad"}`，编排器自动匹配。
→ **布尔堆 → 类型化产物契约**：`produces: [...]` + `consumes: [...]` + `rollback: <粒度/边界>`。
→ 布尔只能答「能不能」，类型化能答「能不能接上我的产物」；布尔也表达不了「能回滚，但只能回滚到上一次快照」。
→ 三例交叉验证：DSH Capability Seam（结构）→ brep-conformance（一致性）→ Forma（类型化内容）。

**第四例 + 最完整的一例（2026-12-06 追加）**：Pascal Editor 对 **106 个 MCP 工具逐个标注** `readOnlyHint` / `destructiveHint` / `openWorldHint`，且**每条注解都要写非空理由**（有 live `tools/list` 回归测试守住，仓库内 `plugin-evals/tool-annotation-justifications.json` 61 KB）。
→ 升级建议：德勤 `AgentCapabilities` 改为「**逐操作的三元注解 + 书面理由**」，而非一张布尔字段表。
→ ⚠️ 用 **MCP 标准字段名**（否则接 MCP 生态要翻译）。
→ 附内核硬约束（Pascal 原文）：「the host still decides what it offers, but **never lets a key exceed its classes**」→ **凭据能力 ⊆ 操作类别要求**。
→ 这比 Cua/Forma 的**进程级**档位精确一个数量级：一个执行器可同时暴露「只读 + 一个 write + 一个 act」，宿主只放行前两类。

**与 DSH 的交叉验证**：借鉴清单 v1 的 P1-7「Capability Seam 三角色」是**结构**（加能力=设计三角色），
本文的**可选成员声明**是**内容**（同结构下具体填什么）。两者同构，可合并成一份接口定义。

---

### 缺口 F｜验收没有绑定具体提交 ★★★☆☆ P1

**现状**：内核 v0.1 无"验收产物"概念（没有 artifact / candidate commit）。

**文章依据**：
- 「并行任务从同一份基线和接口版本开始」；
- 「**检查结果需要绑定具体提交**」——B 的测试在主干 `M1` 上跑，A 合入后主干变 `M2`，
  B 在 `M1` 上的绿灯不能证明合入 `M2` 也没问题；
- Orca 的 `worker_done --files-modified 'src/app/settings/Billing.tsx'` 携带**具体文件路径**。

**改法**：`artifacts` 表（`run_id` / `artifact_type` / `commit_sha` / `baseline_sha` / `files` / `verified_by`），
`worker_done` 类回执必须带 `commit_sha`；验收事实绑定到 sha 而非 run_id。

---

### 缺口 G｜没有背压（编排税）★★★☆☆ P1

**现状**：`count_active_in_group` + `deferred_by_group_limit`（`dispatch.py:173`）**已有雏形**，
但缺口 B 未修之前，这个限流器会被卡死的 `running` 行**永久楔死**（见缺口 B 后果 3）。

**文章依据**：Addy Osmani《The Orchestration Tax》——「启动更多 Agent，并不会增加同一个人的判断时间」；
「**编排器可以根据待审数量和等待时间限制新任务派发**，先把已有改动消化掉。」

**改法**：
1. 限流维度从「组内活跃轮次」升级为「**组内活跃 + 待审数量**」双阈值。
2. `deferred_by_group_limit` 升级为**可观测事件**（带积压时长），供看板告警——
   现在的它只是一条静默 fact，楔死时没人知道。

---

## 4. 与既有资产的关系（避免重复劳动）

| 既有资产 | 本篇是否已覆盖 | 增量 |
|---|---|---|
| 基线 1「唯一写入点 + 单事务 + Outbox」 | 部分 | 补「**事务管不到进程启动**」+ 重复执行需稳定执行编号 |
| 基线 4「跳数熔断」 | 是 | —— |
| 基线 7「厂商中立接口」 | 部分 | 补「**能力声明**」（§3 缺口 E） |
| 基线 8「observe 首投灰度」 | 是 | —— |
| P0-9「事件合并 + lane 分线」 | 部分 | 补「**合并维度 lane 与执行权 attempt 必须正交**」——与 2026-11-05 缺陷 2 同源，但这次多一层 |
| P1-2「Ticket/Assignment 生命周期」 | 部分 | 补「**完成权必须带 dispatchId**」+ **command 级幂等** |
| P1-4「Watchdog 独立 session」 | **升级** | 从「停滞检测」升级为「**进程存活三态 + 回收**」——原定义不够 |
| 2026-11-05 缺陷 1「熔断要链级」 | **升级** | 从链级扩展到 **attempt 级**：`lane`（合并）× `chain_key`（派生链）× `attempt_id`（执行权）**三维正交** |
| v0.2 P0「ask/answer 卡片回路」 | **升级** | 需带 `waiting_approval` 状态 + 三值语义 + `answer_conflict` |
| v0.2 P0「包装 hermes-chat adapter」 | 是 | 借缺口 E 的能力声明先写清"这个 adapter 能做什么" |

---

## 5. 建议动作

### P0（进 v0.2，与已有 P0 并列）
1. **缺口 A**：attempt 级 fencing —— `runs.active_attempt_id` + CAS 写回 + `test_late_attempt_result_does_not_overwrite`
2. **缺口 B**：`task_state` / `process_state` 拆维度 + Watchdog 回收 + `unverifiable` 不自动重派
3. **缺口 C**：`waiting_approval` 状态 + `requestId` 守卫 + `answer_conflict` 语义
4. **缺口 D**：`commands` 表 + `command_id` 幂等

### P1
5. **缺口 E**：`AgentCapabilities` 声明（并入 executor 抽象层，与 DSH Capability Seam 合并成一份接口定义）
6. **缺口 F**：`artifacts` 表 + 验收绑定 `commit_sha`
7. **缺口 G**：限流升级为「活跃 + 待审」双阈值，`deferred_by_group_limit` 可观测化

### 汇报口径可直接引用的一句话
> 「德勤内核在 2026-11-05 已修掉**熔断计数错位**（链级熔断）；本篇对标后确认还需修掉**执行权归属错位**
> （attempt 级 fencing）——两者都是同一个设计原则的两面：
> **状态必须记住'谁还有资格更新我'，而不是只记住'我现在是什么'。**」

---

## 6. 来源与核验记录

| 对象 | 地址 | 核验方式 |
|---|---|---|
| 公众号原文 | `mp.weixin.qq.com/s/uWx1rXpNWhteuwaQ4tHDpw` | 抓取 26.3 KB Markdown（含 4 张图 URL） |
| T3 Code | `github.com/pingdotgg/t3code` @ `7eba80e43120` | `docs/internals/03_providers.md` + `packages/provider-core/src/server/ProviderAdapter.ts`（35.8 KB）+ `apps/server/src/orchestration-v2/EventSink.ts`（54.6 KB）逐行核对 |
| Orca | `github.com/stablyai/orca` @ `main` | `docs/site/content/docs/cli/orchestration.mdx`（16.3 KB）逐行核对 |
| 参考 | Addy Osmani, The Orchestration Tax, 2026-05-24 | 文章引用，未独立核验 |

**许可**：T3 Code **MIT**、Orca **MIT** → 可读方法、可商用参考。
但沿用既定口径：**借鉴不拷贝**（不同于 HALO 的 All Rights Reserved、Datawhale 的 CC BY-NC-SA）。
本篇所有引用均只取**机制与语义**，未复制实现代码。

---

*生成时间：2026-12-04。核验方式：GitHub contents API 取原文 → grep 行号 → 逐条比对文章主张。*
