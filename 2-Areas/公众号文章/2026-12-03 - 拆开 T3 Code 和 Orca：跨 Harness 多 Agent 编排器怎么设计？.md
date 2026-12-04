---
title: "拆开 T3 Code 和 Orca：跨 Harness 多 Agent 编排器怎么设计？"
author: "架构师"
publish_date: "2026-12-03 21:49:27"
saved_date: "2026-12-04"
source: "wechat"
url: "https://mp.weixin.qq.com/s/uWx1rXpNWhteuwaQ4tHDpw"
---
# 拆开 T3 Code 和 Orca：跨 Harness 多 Agent 编排器怎么设计？
架构师（JiaGouX）

我们都是架构师！
架构未来，你来不来？

把 Claude Code 和 Codex 同时拉进一个项目，开两个终端窗口就能开始。让它们一起完成一项改动，就多了不少事情：谁先写、谁来审，中途发现接口对不上怎么沟通，遇到审批怎么等，进程断了怎么接着做，最后验收的是哪一版代码。

11 月 30 日和 12 月 2 日，Erwin Wu 在 X 上连发两篇《How to Build a Multi-Agent Orchestrator from Scratch》，讨论了 T3 Code、Orca 等工具的设计。[1][2] 边读文章边查看了 T3 Code 的服务端源码和内部文档，也读了 Orca 的 CLI 编排文档。有一处区别值得展开来思考：

**编排器要管理的，是多个有状态的执行环境。**

一次调用返回了，任务却未必结束；任务已经结算，进程也可能还活着。

此前我们聊过单个 Harness 怎样管工具、权限和上下文。这次往外看一层：多个 Harness 接进来以后，编排器怎样把派发、通信、恢复和验收连起来。

下面以 T3 Code 提交 `7eba80e43120` 的局部实现，以及 12 月 3 日读取的 Orca 文档为依据。两者各有侧重：T3 Code 能让我们看到服务端怎样提交状态、适配原生协议；Orca 则把任务、worker 和协作命令的关系写得更细。它们并不是同一套架构，文中的第一版方案是基于这些机制做的设计取舍。

## 太长不看

- **适配器需要说明底层能做什么**恢复会话、运行中追加输入、回滚对话各有条件，不能有了同名方法就当作能力相同。
- **任务状态、执行结果和进程存活要分别记录**数据库可以拒收过期结果，却不能因此阻止旧进程继续写文件。
- 第一版可以从“**一写一审**”开始。把结果绑定到具体提交，跑通失败恢复和验收，再增加并行写者。

## 适配能力

Claude Code、Codex 已经有自己的工具循环、代码搜索、文件修改和上下文管理。编排器保留这些原生能力，在上面安排任务：什么时候能开始、交给谁、依据哪份输入，以及什么结果可以进入下一步。

![](https://mmbiz.qpic.cn/mmbiz_png/Fnx2G2wYdEI54eZWm1sRpnb86nzR7lAdNTdKcYic2ic2n033lWic8h2O2EwRFjnOiaNxE2qibZzqvATicbgxxrTNKD3mnJxYMp7MuLz6cODYRy1FU/640?from=appmsg)
编排全景*图 1｜编排全景。接入原生 Harness，统一派发与验收；本文方案示意。*

第一版可以放在一个常驻服务里，用 SQLite 保存状态。先确定项目由哪个执行环境管理，比急着拆服务更有用。T3 Code 把 Agent 进程、终端、Git、Checkpoint 和项目文件都交给服务端；网页端、桌面端、手机端通过鉴权 RPC 连接。[3] 从手机上点“继续”，用的仍是项目所在机器的工作目录和凭据，不会切成手机本地的环境。

接下来有**两个调用方向**需要分清。编排器通过适配器驱动 Harness，发输入、收事件、处理审批和取消；Agent 在工作途中，则通过 MCP 工具或 CLI 调用编排器，查任务、发消息、提交结果。后面讲 Orca 邮箱时，会用到第二条路径。

先看控制 Harness 的接口。只接收最终 stdout 的单向封装，很难处理审批和运行中的补充输入；原生 SDK 或双向协议能提供更明确的交互。Claude Agent SDK 的 `query()` 返回异步消息流，SDK 内部负责工具循环，宿主持续处理消息和最终结果。[7] Codex app-server 的基本过程是：

```
initialize 请求 → 收到响应 → initialized 通知thread/start → 保存 thread.idturn/start → 保存 turn.id持续读取事件，处理服务端发来的审批等请求turn/completed → 检查 turn.status
```

这里的 thread 是可继续使用的会话，turn 是其中一轮执行。`turn/start` 返回了轮次编号，不代表工作已经做完；等待过程中还可能收到审批请求。若宿主只等最终结果、不处理这些请求，Agent 就可能一直等着宿主。

Codex 还有两个容易接错的细节。[6]

运行中追加输入用 `turn/steer`，必须带上 `expectedTurnId`，并且与当前活动轮次一致。这样，一条迟到的补充指令不会悄悄进入下一轮。它不会创建新轮次，也不接受 `model`、`cwd`、`sandboxPolicy` 等轮次配置的覆盖。要换模型或执行环境，需要按相应接口另行处理。

取消用 `turn/interrupt`。收到 `{}` 是请求响应，正常完成中断还要等 `turn/completed` 的 `interrupted` 状态。宿主同时要处理 `completed` 和 `failed` 等其他结束路径，尤其不能把连接断开当作已经取消。这里结束的是轮次，也不等于整个会话进程退出。

ACP（Agent Client Protocol）提供另一套会话、输入、更新与取消协议，但同样有可选能力。例如加载已有会话需要对方声明 `loadSession`。[8] 原生协议、SDK 和 ACP 都能成为接入方式，最终要看接口能兑现哪些行为。

T3 Code 对这点的处理很具体。`ProviderAdapterV2SessionRuntime` 中，`canResumeAfterRestart?` 表示重启后恢复能力，`injectHistory?` 用于历史注入，`hasPendingBackgroundWork?` 用于查询后台工作。[4] 这些可选成员之外，编排层还会读取 Provider 声明的能力；接口上存在 `rollbackThread`，并不意味着每个 Provider 都支持回滚。

有一条注释尤其能说明区别：`backgroundTasksEndWithProcess?: true` 只有在后台任务和工具调用确实随会话进程结束时才能设置。否则，释放会话之后，线程仍可能需要保持 `Waiting`，不能顺手把后台工作也记成结束。`stopSubagent?` 的 `requestedAt` 则用于区分停止请求和后续恢复，避免迟到的停止操作影响恢复后的任务。[4]

**权限也不能靠适配器“凑齐”。** T3 Code 的 Provider 文档要求只开放原生可执行的权限模式，不通过自动回复审批来伪装缺失的模式；策略对象里的 `maxRuntimeMode` 用来传递管理员设定的上限。回滚同样有边界：Provider 不能回滚对话时，在改动文件之前就拒绝 Checkpoint 回退，避免代码退回旧版，模型上下文却还停在新版。[3][4]

这些差异会直接影响界面和调度。不支持运行中追加输入，就安排到下一轮；不支持原生恢复，就明确走新会话交接。上层知道哪里不能做，才有机会选择别的路径。

## 派发与重试

接口接通以后，先看一个常见故障。

数据库刚把任务标成“运行中”，还没启动 Agent，编排器就退出了。重启后，库里有任务，却没有对应的执行。反过来先起进程再写库，也会留下“Agent 已经在改代码，库里还没记录”的间隙。

事务发件箱（Outbox）解决的是其中的持久化问题：把状态变化和待执行动作一起写进数据库，再由后台程序执行外部动作。

T3 Code 的命令决策阶段不做外部 I/O。`EventSink` 在一笔事务里提交事件、投影、命令回执和 Outbox，提交之后再通知 Effect Worker 执行动作，并向订阅者发布事件。[3][4] 这里的“投影”，就是把事件应用成当前可查询的任务、会话等状态。

所以，命令收到成功回执，表示执行意图已提交。Agent 是否启动、检查是否完成，要看后续结果。事务也只覆盖数据库里的这些记录，不会把操作系统的进程启动一起变成原子操作。

**Outbox 还需要重复执行和恢复策略配合。** 假如进程已经启动，后台程序却在写回启动结果前退出，重试同一条动作仍可能多启动一个进程。设计启动入口时，需要关联稳定的执行编号，先查是否已有对应执行；无法确认时，把状态留作待核对，不能直接认定“没启动”。这是采用 Outbox 后仍要解决的执行问题，不是事务本身提供的保证。

T3 Code 的文档还明确说，与已丢失 Provider 进程绑定的 effect，恢复时不再执行。[3] 旧会话已经不存在，再发送一次旧指令，未必能继续原来的工作。

接着看超时重派。任务 `T` 先交给执行 `A1`，超时后又启动 `A2`。这时 `A1` 才交回结果，如果只按任务编号写回，就可能把 `A2` 的新进展覆盖掉。

![](https://mmbiz.qpic.cn/mmbiz_gif/Fnx2G2wYdELhZibzIibH6EsAK4HhSWFh8hRfhCibibdfTw7eJSKRia2Ke1EY9Os1hJZ1cAm4ib3u7qjKwwmI3Y31uRfdeOBHicwO9tXQnnp96PyDR4/640?from=appmsg)
重试与迟到*图 2｜重试与迟到。A2 接手后，A1 的旧回报不再推进任务；本文方案示意。*

T3 Code 的 `writeIfRunCurrent` 提供了一个具体参考。下面节选并简化了类型和日志，保留状态检查与写入的顺序；它是事务内部的片段，不是可独立运行的函数。[4]

```
const rows = yield* sql`  SELECT status,    json_extract(payload_json, '$.activeAttemptId') AS active_attempt_id  FROM orchestration_v2_projection_runs  WHERE run_id = ${input.runId} AND thread_id = ${input.threadId}  LIMIT 1`;const current = rows[0];if (  current === undefined ||  current.status !== input.expectedStatus ||  current.active_attempt_id !== input.activeAttemptId) {  return { committed: false, storedEvents: [] };}// An optional pending-interrupt guard runs here.// Event normalization is omitted.const storedEvents = yield* eventStore.append({ events: normalized });const outcomes = yield* applyStoredEvents(storedEvents);yield* effectOutbox.enqueue(input.effects ?? []);
```

读取当前执行编号、核对状态、追加事件和更新投影，都在 `commitThenPublish` 最终调用的 `sql.withTransaction` 内完成。过期编号或状态不匹配，就返回 `committed: false`，不追加这批事件和动作。**检查与更新不能拆到事务两边**，否则检查通过之后仍可能发生重派。

其中还有一项可选检查：调用方传入 `unlessInterruptRequested` 时，代码会按给定的 `requestId`、`resultId` 查询。如果中断请求已经保存、对应结果还没保存，本次提交也被拒绝。[4] 它保护的是启用了这项检查的写入路径，并非所有回报都会自动等待所有中断完成。

命令去重则在另一个入口 `commitCommand` 里处理：先按 `commandId` 插入回执，重复命令返回已有记录。这与 `activeAttemptId` 的作用不同——前者识别“同一条命令又来了”，后者判断“这次执行还有没有资格更新当前状态”。两者都不等于外部操作恰好执行一次。

还有一个很实用的细节：T3 Code 把 Provider 轮次结束和 Checkpoint 抓取分开。轮次结束后，Run 标记为 `completed`，模型耗时到此为止；快照随后作为 Outbox 动作执行。在快照提交之前，命令决策仍把这个 Run 视作 `waiting`，后续追加输入、排队轮次和回滚等操作要等它完成。[3] 于是界面既不必把保存快照的时间算成模型仍在思考，也不会提前开放依赖快照的操作。

## 完工与退出

**数据库能拒收旧结果，旧进程却可能仍在写文件。**把任务状态改成“已取消”，不会自动结束另一台机器上的进程。

Orca 的 CLI 编排文档正好把这一层讲得很细。这部分目前标为实验功能，命令通过正在运行的 Orca runtime 工作。[5] 它区分几类对象：

对象

在 Orca 中表示什么

Run

持久命名空间和协调者收件箱，本身不负责调度 worker

Task

带规格、依赖和状态的工作项

Dispatch

一项任务在终端上的一次执行尝试

Message

发往 Run 或 Dispatch 收件箱的消息

Decision gate

由协调者建立、未解决时阻塞任务的决策项

这里的 Run 和前面 T3 Code 的 Run 不是同一个概念。比较两个项目时，直接照搬对象名称很容易误读；对我们关心的问题，关键是 Orca 把 Task 与一次具体 Dispatch 分开了。

worker 的完工回报会同时携带 `taskId` 和 `dispatchId`，完成权限由当前有效的分派上下文确定。文档中的命令形态如下，尖括号里的编号来自实际派发结果：

```
orca orchestration send \  --type worker_done \  --task-id '<taskId>' \  --dispatch-id '<dispatchId>' \  --outcome succeeded \  --files-modified 'src/app/settings/Billing.tsx' \  --body 'Fixed footer overlap; no follow-ups.'
```

`--outcome` 表示 worker 是否完成所领的工作。比如任务是“检查移动端布局”，检查结束发现了问题，仍可以回报 `succeeded`，把问题写进结果；`failed` 则表示工作未能完成，例如无法访问仓库。[5] 因此 `succeeded` 不能直接翻译成“代码符合上线要求”。检查任务发现 bug，与实现任务通过验收，是不同的结果。

同样，“worker 结束”也有不同含义。Orca 文档用了三个词，它们描述的是**完成与清理的不同层面**，不宜画成必然依次经过的三状态流程：

用语

能说明什么

不能据此认定什么

`Settled`Dispatch 已有结果；正常 `worker_done` 还会结算对应 Task

相关进程一定退出

`Ended`会话已经休眠，记录仍保留

会话被彻底销毁、不能继续使用

`Destroyed`已取得进程退出的证据

之前的文件修改或外部动作已回滚

例如，worker 没回报就退出，Orca 会将 Dispatch 记为失败，Task 通常回到 `ready`；如果触发熔断，则 Task 也失败。`stopReason: exited` 能说明进程退出，`lost` 却可能来自连接丢失、窗格关闭或恢复时无法核实存活，不能一概当作执行结束。[5]

停止和清理命令也保留了这个区别。`worker-stop` 无法确认停止时返回非零退出码和 `stop_unknown`，需要先查 `worker-show`。`worker-release` 用于完成后的资源清理；`worker-abandon` 则只让原分派失去有效资格，不杀进程，也不证明进程已经退出。

这会影响重派策略。如果确认旧执行已经停止，可以按恢复方案接手工作目录；如果无法确认，新执行就应使用独立工作目录，并避免与旧执行共享可写的数据库、输出路径等资源。目录分开只能解决文件副本冲突，外部写操作仍需要在实际执行处检查权限、幂等键或执行有效性。

ACP 的 `session/cancel` 也只是请求取消当前处理，`cancelled` 是相应轮次的结束结果。[8] 即使收到了它，也不能据此推断所有后台进程已经销毁，更不能推断已发生的副作用被撤销。

## 消息与决策

worker 活着，还不等于它已经看见协调者的新决定。

Orca 的普通消息发送回执只证明消息已经保存。对于终端 Agent，Orca 不直接往输入框里敲消息，而是由 Agent 调用 `orca orchestration check` 取信；聊天接入则可以直接收到消息内容，大消息再提示调用 `check`。[5] 两种接法的投递方式不同，不能都按“实时插入模型上下文”来理解。

默认 `check` 按 FIFO 取最早的未读邮件，并标记已处理；`--peek` 和 `--all` 只查看，不会消费邮件。这些状态描述的是收件过程。即使邮件已经取走，也不证明 Agent 修改了代码，或修改符合新决定。

拿前后端并行为例：后端决定增加“取消中”状态，前端还按“请求成功就移除任务”实现。发一条消息能启动讨论，真正让双方继续工作的，应当是已确认的接口约定，以及使用了这版约定的任务输入。

Orca 的 Decision gate 能把“还没决定”写进依赖关系：协调者为任务创建问题，记录决议前，任务被阻塞。首次决议写入后，重复提交相同答案会成功，改成不同答案则返回 `answer_conflict`。[5] 这样不会因重试悄悄改写决定。但答案是 `yes` 还是 `no`，后续该合并、取消还是改计划，仍要由协调者或工作流解释；“决策项已解决”本身不是代码已经合并。

![](https://mmbiz.qpic.cn/mmbiz_png/Fnx2G2wYdEJuCHvQBPP49RkgpYPa1wEfhbKyOeDEbOGDS1waJ0seSLsibD0N4NFur6Zq8ZRlBNGOwLNqA8s2qLqa4WVbe0YJgxciaS7aqJUYs/640?from=appmsg)
决策落地*图 3｜决策落地。记录答案与执行动作分开处理；据 Orca 文档整理。[5]*

权限审批也不能混在普通协作问答里。Orca 默认只有人能允许 worker 的权限请求；用户显式开启“允许协调者批准 worker 权限提示”后，协调者才可以代为批准，且由 worker 所在机器的设置决定。[5] 对编排器而言，**等待审批应当单独记录**，不能因为长时间没有输出就误判失败，再启动一个相同 worker。

这类安排把模型擅长的判断和程序擅长的等待分开了。Agent 负责解释接口分歧、提出方案；程序负责保存问题、等待答案、限制重复写入，并据此决定任务何时可运行。

## 上下文交接

同一个任务也可能来回切换 Harness：前几轮用 Codex 实现，中间让 Claude Code 分析设计，再切回 Codex 修改。原生 Session ID 不能跨产品通用，单纯重放用户和助手的文字，也未必包含此前的工具结果。

Erwin 介绍的双层线程思路，是应用层用 `AppThread` 保存对话，`ProviderThread` 记录各原生会话及同步位置。切回已使用过的 Harness 时，复用会话，再补缺失的对话。[1] T3 Code 的接口中也有 `injectHistory?` 这样的可选扩展点。[4] 但具体能注入哪些内容、以什么消息形式注入，仍由适配器和原生协议决定，不能把所有 Harness 都视作无损互换。

会话能恢复，也不代表此前读过的所有文件内容仍完整保留；上下文可能压缩，代码还可能被另一个 Agent 改过。模型的提示词缓存又有独立的有效期和命中条件，**恢复会话不能承诺缓存命中。**

交接时，除了对话，还可以把下面几项信息固定下来：

交接内容

解决的问题

目标、完成条件和已确认的接口版本

这次究竟要做成什么

代码基线、候选提交、尚未提交的改动

从哪份代码继续，是否还有未提交的工作

检查命令、结果和对应提交

哪些行为已经验证，验证的是哪一版

未完成事项与待决问题

接下来做什么，哪些事还不能自行决定

这些是本文建议的交接内容，并非要求两套工具使用同一张数据表。已有可恢复会话就复用，没有就新建；无论哪种方式，接手者都能定位产物，并重读发生变化的文件。这也延续了我们此前从 Session 讨论到 Project 时的思路：约定和进度需要保存在单次会话之外。

## 合并前验收

上下文能交接之后，再增加并行写者。每个 worker 使用独立 Git worktree，可以避免直接覆盖同一份工作副本；但 worktree 仍共享仓库的部分 Git 元数据，**也不会隔离端口、数据库或凭据**。

更常见的麻烦是语义不一致：后端改了响应字段，前端按旧字段调用，两边单测各自通过，组合起来却不能工作。Erwin 下篇提出了先约定接口、分配修改范围、统一合并的思路。[2] 落到编排器里，可以把这些约定变成可检查的输入和产物。

并行任务从同一份基线和接口版本开始。共享接口要调整时，先记录新版本，暂停或重新评估受影响的任务；“接口锁定”不应理解成永远不能改。目录分工则可以减少重叠写入，但只有写进提示词，仍只是协作约定。要阻止越界写入，需要文件权限或执行环境约束；提交后的 diff 范围检查，则用于拒收越界改动。

集成时也不能只收一个分支名和一句“测试通过”。分支名会移动，**检查结果需要绑定具体提交。**比如 B 的测试是在主干 `M1` 上跑的，A 合入后主干变成 `M2`，B 在 `M1` 上的绿灯不能直接证明合入 `M2` 也没问题。合并队列通过变基或临时合并构造候选版本，再运行相关检查；候选内容发生变化，就重新判断测试和审查是否仍然适用。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Fnx2G2wYdEJmCbMXf3bywIOz8pPIJMLU42lwIxXoLq2z9atCrje6fZO29PxNZOyaIqfBhovW7PSeeWvWtCuobpNlcfleibEMRlW973OlYGsA/640?from=appmsg)
验收哪一版*图 4｜验收哪一版。主干变化后，在新的组合上重新检查；本文方案示意。*

对前面的取消功能，至少应在组合后的代码上检查一次完整过程：发起导出、请求取消、显示“取消中”、后台退出、页面显示最终结果。单独的前端和后端测试，未必覆盖这条交互。

权限也要跟随角色和资源配置。实现者需要修改源码，审查者通常可以只读源码，但运行测试仍可能写缓存和临时产物，可以给它独立的写入位置。Git worktree 本身不会禁止审查者修改其他目录，也不会阻止任一 worker 使用继承到环境中的凭据。

因此，“把审批统一显示在一个界面”与“所有执行路径都受同一套权限约束”是两件事。原生工具、Shell 和 MCP 服务要分别核对实际边界；支持代理的凭据可以留在外层，不适合代理的原生登录则按账号和执行环境隔离，避免直接继承宿主的全部权限。T3 Code 的 Provider 文档也明确要求按 Provider 实例隔离账号状态，并剔除实例未配置的环境凭据。[3]

## 从一写一审开始

看完这些实现，回到第一版的设计，我们可以先从“一写一审”开始：实现者交出候选提交，审查者根据任务目标和 diff 独立检查；发现问题就修订，候选变化后再检查受影响的部分。这样已经能验证跨 Harness 接入、产物交接和失败恢复，也便于看清第二个 Agent 到底减少了哪些工作。

Task、Attempt / Dispatch、Session、Artifact 需要在含义和标识上分开。存成独立表还是结构化记录，可以随第一版需求选择；重要的是能查清某个结果属于哪次执行、哪份输入，当前谁仍有更新权限。

日志也围绕这些关联记录：执行编号、代码基线、原生 thread/turn、审批与中断请求、候选提交和验收结果。它们能帮助恢复和排查，不意味着存了事件就能把整个系统从头重建。T3 Code 明确只保留有限的事件重放窗口，当前状态依赖持久投影，不能靠事件日志全量重建。[3]

最后还有审查的处理能力。Addy Osmani 在《The Orchestration Tax》中提醒，启动更多 Agent，并不会增加同一个人的判断时间。[9] 如果仍由一个人负责关键设计和最终审查，候选提交持续积压时，继续加 worker 往往只是拉长等待队列。**编排器可以根据待审数量和等待时间限制新任务派发**，先把已有改动消化掉。

沿着这条工作流，我们再看什么时候适合加并发：任务能否独立推进，交接是否清楚，审查和集成能否跟上。等这些条件成立，再加第二个写者；如果瓶颈已经在审查，就先改善检查和交接，让增加的 Agent 真正减少人的工作。

## 参考资料

- [1] Erwin Wu，How to Build a Multi-Agent Orchestrator from Scratch，2026-11-30（https://x.com/ErwinWu000/status/2127418399672463751）
- [2] Erwin Wu，How to Build a Multi-Agent Orchestrator from Scratch (Part 2)，2026-12-02（https://x.com/ErwinWu000/status/2128133510900883789）
- [3] T3 Code 内部架构与 Provider 文档，提交 `7eba80e43120`（https://github.com/pingdotgg/t3code/tree/7eba80e43120c8533738e7b5149f5b08b7ab0b14/docs/internals）
- [4] T3 Code 源码 `EventSink.ts` 与 `ProviderAdapter.ts`，提交 `7eba80e43120`（https://github.com/pingdotgg/t3code/blob/7eba80e43120c8533738e7b5149f5b08b7ab0b14/apps/server/src/orchestration-v2/EventSink.ts；https://github.com/pingdotgg/t3code/blob/7eba80e43120c8533738e7b5149f5b08b7ab0b14/packages/provider-core/src/server/ProviderAdapter.ts）
- [5] Orca（`stablyai/orca`），CLI Orchestration 官方文档（https://github.com/stablyai/orca/blob/main/docs/site/content/docs/cli/orchestration.mdx）
- [6] OpenAI，Codex App Server 协议文档（https://developers.openai.com/codex/app-server/）
- [7] Anthropic，Agent SDK overview 与 Quickstart（https://code.claude.com/docs/en/agent-sdk/overview；https://code.claude.com/docs/en/agent-sdk/quickstart）
- [8] Agent Client Protocol，Protocol Overview 与 Prompt Turn（https://agentclientprotocol.com/protocol/overview；https://agentclientprotocol.com/protocol/v1/prompt-turn）
- [9] Addy Osmani，The Orchestration Tax，2026-05-24（https://addyosmani.com/blog/orchestration-tax/）
如喜欢本文，请点击右上角，把文章分享到朋友圈

如有想了解学习的技术点，请留言给若飞安排分享

因公众号更改推送规则，请点“在看”并加“星标”第一时间获取精彩技术分享

·END·

**相关阅读：**

- 多 Agent 架构：任务拆开了，结果怎么合回来？
- Coding Agent 为什么正在从 Session 走向 Project？
- Codex Harness 源码拆解：Agent 控制面如何嵌进业务系统
- Codex Sandbox 完整公开，OpenAI 怎么在本机给 Agent 限权？
- Harness Engineering 也会产生技术债：为什么模型越强，部分 Agent 架构反而越应该简单？
版权申明：内容来源网络，仅供学习研究，版权归原创者所有。如有侵权烦请告知，我们会立即删除并表示歉意。谢谢!

架构师

我们都是架构师！

![](https://mmbiz.qpic.cn/mmbiz_png/Fnx2G2wYdEI3lkoUksorSy6AmJ4fibkxuia9Xcc69VIuHxVibiaJLaEP1exrZicwZOlQP8OcS8dsUYrazekJ1zciblaWPSFxgr0AZ4Yn9pAr3vVQ8/640?from=appmsg)
关注架构师(JiaGouX)，添加“星标”

获取每天技术干货，一起成为牛逼架构师

技术群请加若飞：1321113940 进架构师群

投稿、合作、版权等邮箱：**admin@137x.com**
