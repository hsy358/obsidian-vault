---
title: HF Harness Adapters（Qwen4-35B-A3B-pi-adapted）——「按 harness 特调模型」这条新轴（基线降档检查 × 限时依赖 × 特调不向下迁移 × checkpoint soup × 95% 区间全含 0）与德勤落点
date: 2026-12-23
type: research-note
subject: huggingface/blog「Harness Adapters for All, Now!」（作者 burtenshaw / ybelkada / SaylorTwift / lysandre）+ harness-hub 组织（huggingface.co/harness-hub）+ trl-lib/trl-recipes（7 份配方）+ OpenEnv 修复 PR（#1781/#1790/#1796）+ Qwen4-35B-A3B-pi-adapted（Apache-2.0 / 13.8 MB LoRA / 60 GB 合并 Q8_0）
tags:
  - 德勤项目
  - AI-Agent
  - Harness
  - LoRA
  - GRPO
  - 基准诚实性
  - 成本模型
  - 私有化部署
status: 已核验（公众号原文 + **huggingface/blog 官方博文全文（41 KB，GitHub 源可读，本机 huggingface.co 不可达）** + 官方模型卡内容（经第三方镜像交叉）+ 官方配方站 TRL Recipes 摘要 + 社区打包仓与基准工作台 + 原图 2 张逐张转录）
related_notes:
  - 2026-12-23 - Pi Roam（Earendil）- 开源 Coding Agent 变成多人 Agent 操作系统（Chord 能力刻度 × Durable 持久执行 × 插件热重载）与德勤落点.md
  - 2026-10-28 - DeepSeek Harness + DS Bot - 架构分析与德勤项目借鉴点.md
  - 2026-11-30 - Agnes Harness (AGH) 分析 - 账本权威内核 + 双系统 + 受治理 RSI 与德勤调度内核对照.md
  - 2026-11-05 - Agent Autoloop 本机实跑结论
  - 2026-12-10 - T3 Code - 多 Agent 统一控制面（MIT）与遥测风波核验 及德勤编排层借鉴点.md
source_article: /root/vault/2-Areas/公众号文章/2026-12-21 - Qwen4-35B-A3B Pi 特调版来了，Token 省 28%.md2026-12-21 - Qwen4-35B-A3B Pi 特调版来了，Token 省 28%.md
---

# HF Harness Adapters —— 「把模型特调给某个 harness」这条新轴

> **一句话**：Hugging Face 开了一条此前少有人走的新路 —— **不是「让模型适配 harness」（DSH 的路线），而是「让 harness 反过来特调模型」**：冻结基座权重，只用 RL 在**真实 harness 循环里**训练一个小 LoRA，产出「**每个 harness 一个适配器**」。
> ⭐⭐⭐ **本篇最值钱的不是那个 13.8 MB 的补丁，而是官方博文里三处自我打脸的诚实披露**：① 「**限时会改变结论**」（给 4 小时，基座追平）；② 「**把基线降档试试**」（base@high/low 直接反超 xhigh 适配器）；③ 「**xhigh 适配器不向下迁移**」（降档推理反而比基座差 10–17 分）。**这三条应该写进我们自己的对外材料规范。**
> ⭐⭐⭐ **对我们的框架决策是直接的外部背书**：HF 官方为 **Hermes** 训练了适配器 —— Hermes 是六个被纳入矩阵的 harness 之一（Pi / OMP / **Hermes** / DeepSeek Harness / OpenCode / Codex）。

---

## 0. TL;DR

1. ⭐⭐⭐ **方法**：**冻结基座权重，在**真实 harness 循环**里只训练 LoRA**。流水线 = **HF Job 里 harness 跑任务 → proxy 记录 token → verifier（跑测试）判分 → TRL `AsyncGRPOTrainer` 异步 GRPO 只更新 LoRA**；**`safeagents` 在训练中检查每一次工具调用**。推理时**适配器可与基座并行加载，也可合并权重**部署成单个模型。
2. ⭐⭐⭐ **覆盖六个 harness**：**Pi · Oh My Pi · Hermes · DeepSeek Harness · OpenCode · Codex**（+ 社区 `AtomicChat` 的 Hermes 适配器、3D 编程模型等，Hub 上 `harness-adapter` 标签约 **200 个**已发布 run）。→ **Hermes 在列**。
3. ⭐⭐⭐ **公众号讲的 Qwen4-35B-A3B Pi 适配器（官方模型卡原表）**（SWE-bench Pro hard **51 题**，avg@3，token 只算「两版都解出」的题）：

   | 基准 | 档位 | avg@3 基座 → 适配器 | 差值 [95% 区间] | 每次解出输出 token | 工具调用 | 评/共同解出 |
   |---|---|---|---|---|---|---|
   | Terminal-Bench 2.1 | xhigh | 74.8% → 76.4% | **+1.6 [−3.7, +6.8]** | 37.4k → 33.4k（0.89×） | 43 → 40（0.92×） | 86 / 71 |
   | SWE-bench Pro hard 51 | low | 66.0% → 65.0% | **−1.0 [−8.5, +6.9]** | 25.2k → 16.9k（0.67×） | 52 → 46（0.87×） | 51 / 42 |
   | SWE-bench Pro hard 51 | high | 69.3% → 69.3% | **±0.0 [−7.8, +8.5]** | 26.0k → 18.8k（0.72×） | 54 → 45（0.83×） | 51 / 42 |
   | SWE-bench Pro hard 51 | xhigh | 84.3% → 84.3% | **±0.0 [−5.2, +5.2]** | 47.7k → 38.7k（0.81×） | 84 → 76（0.91×） | 51 / 45 |

   → **官方自己写明：准确率差异的每个 95% 区间都包含 0** → **只能宣称「效率提升」，不能宣称「更准」**。
4. ⭐⭐⭐ **官方三处自我否定（本篇最值钱）**：
   - ⭐⭐ **限时会改变结论**：Inkling 2 Mini + Pi 在 Terminal-Bench 2.1 **1 小时限时**下适配器 **70.8%** vs 基座 **56.2%**；**但给到 4 小时，基座追平**，适配器仍少用 **38% 输出 token + 22% 工具调用**；**在 1 小时窗口内，适配器 25 分钟就达到基座 1 小时的成绩**。
   - ⭐⭐ **「那把基线降档试试」**：Qwen4 xhigh 适配器在 32k token 预算下强于 base xhigh，**但未修改的基座调到 high 或 low 就在 Terminal-Bench 打平、在 SWE-bench Pro 反超** → 官方原话「**Figure 12 改变了我们读 xhigh 结果的方式**」。
   - ⭐⭐ **特调件不向下迁移**：xhigh 适配器在推理时降档 → 准确率**显著低于同档基座**（Terminal-Bench 2.1 @high **−10.6 分**、SWE-bench Pro @low **−17.6 分**），因为适配器学会**压缩长推理链** → xhigh 系列官方只当 **experimental preview**。
5. ⭐⭐⭐ **省的是「思考」不是「交付」**：Pi 下 **reasoning token 约减半**，可见答案与工具调用参数降得少得多 → **reasoning 占输出的比重从 67% 降到 59%**。→ **「省 28% Token」若不拆开说，会被误读成「省了 28% 的工作量」。**
6. ⭐⭐⭐ **Hermes 的专门数据（我们最关心的）**：
   - **Inkling-2-Mini + Hermes**：SWE-bench Pro **50 道 hard 题、每 attempt 两小时** → 适配器 **42 题**至少一次通过 vs 基座 **36 题**；在**两版都全过的 18 题**上**少用 37% 输出 token**；Terminal-Bench 2.1 三 attempt 平均 pass 率**两者都是 60.9%**，在都全过的题上**少用 40% 输出 token**。
   - **Qwen4-35B-A3B @xhigh 六 harness**里，**Codex 与 Hermes 的训练曲线基本持平（没省到 token）**，另四个（OpenCode / Pi / OMP / DSH）稳定下降 **35–59%**。
   - → **「Hermes 上省 token 很难，但准确率能涨」** —— 这对我们自己的特调预期设定很关键。
7. ⭐⭐⭐ **GRPO 训练期踩坑全公开（对我们最有工程价值）**：
   - **Codex**：上下文压缩发了一个无工具请求，capture proxy 标 auxiliary 而 Codex 记为 agent step → **长任务上约 12% 的 rollout 被训练拒绝**，直到 OpenEnv 对齐才修好（PR #1790）。
   - **DeepSeek Harness（= 我们的框架！）**：默认 **65k compaction headroom**（按 1M 窗口设计）在 **131k 窗口**上把压缩阈值压到 **32k** → 19 次 Terminal-Bench trial 里 agent **压缩了 452 次（72% 的 attempt 时间花在压缩上）**，**41/86 attempts 超时**（其他 harness 1–14）→ 把多余 headroom 清零才修好（PR #1796）。⭐ **这条直接命中我们的框架。**
   - **Pi**：目录外模型**继承隐藏的 16,384 token 每次调用上限**，**89 个 Terminal-Bench rollout 里 17 个在推理中途被砍、17 个全失败**（PR #1781）；prompt 以 `"- "` 开头会被当成未知 CLI flag **1 秒崩溃**。
   - → **「看起来像模型错误、其实是 harness 故障」** = 我们「模型错 vs 系统错」的归因纪律又一次被官方同构验证。
8. ⭐⭐ **训练卫生指标**（可直接抄进我们的内核下限）：**groups per step**（GA 8 时 Hermes/OpenCode 只有 ~3 组、常掉到 1–2 → 梯度噪声；GA 16 → Pi 12.2 / OpenCode 10.7 / Hermes 8.7）· **truncation rate**（DSH 32k 预算 → **27.5%** rollout 被截断；65k → **13.2%**；Pi 32,768 上限让 **38%** 编程 rollout 在 16–23 次工具调用后被砍、其中 **86% 得 0 分**、reward 卡在 0.32–0.38）· **零优势组**（GRPO 里全对/全错的组优势为 0、不贡献梯度）· **防泄漏**（**先按任务族分组再切 train/test**）。
9. ⭐⭐ **奖励函数设计可复用**：Inkling-2-Mini 配方（temperature 1.0、lr 1e-5）→ **把正确 rollout 的长度惩罚封顶在 65,536 token**；**把固定的 0.1 奖励加成换成随工具调用递减的项 `0.1·clip(1 − n_calls/30, 0, 1)`** → **「少调工具」被写进奖励函数**。
10. ⭐⭐ **任务选择方法论**：任务大致三分为「全对 / 混合 / 全错」，**只训混合组**；**UltraTerminal**（Harbor 格式 **~5k 任务**，整合 SWE-smith / SWE-Gym + Tasksmith 把合并 PR 转成新题 + 表格分析与业务流程）；**UltraTerminal Hard** 覆盖 **Terminal-Bench 4.1 全部七个领域**，用 **GLM-5.3 与 Qwen3.8-27B** 每题跑 **4 次**，**1,060 道评分任务**；**UltraCyber**（~**6.5k** 防御性安全任务，90.8%/7.6%/1.5% 切分，基座平均通过率 61.9%，**17.3% 全败 / 30.0% 全过 / 52.7% 混合**）。
11. ⭐⭐ **checkpoint soup 是不额外训练的增益手段**：`LoRA Avg v2 = 0.50·S300 + 0.35·S200 + 0.15·S100` → k=4 评测下 **Patch-Eval 41.1% → 48.0%（+6.9 分，空补丁失败 204 → 109，几乎减半）**、**cwe-bench 7.6% → 10.3%（+2.6）**、**输出 token 少 8–11%**、**工具调用少 10%（66.2 vs 73.8）**；**k=4 代替单次 rollout 把配对 bootstrap 标准误减半（±3.5 → ±1.6 分）**。
12. ⚠️ **官方自己的诚实收尾**：合并两基准提升 **+4.8 分（p < 0.0001）**，其中 Patch-Eval **p = 0.0002**，**但 cwe-bench 仍在噪声内（p = 0.12）**，原因是**近三分之二任务在所有 checkpoint 下都没解出**；并写明「**cwe-bench 与多语言修复的进一步推进，很可能需要合并在不同语言与 CVE 修复混合上训练的适配器，而不是单次运行的 checkpoint**」。
13. ⭐ **成本门槛低到我们自己做 pilot 都行**：官方教程用 **LFM3-1.7B + Pi**，**2×H200 约 $10**；但**大模型的适配器训练要 h200x2 / h200x4 + 65k token 窗口 + 数据工程**，对我们仍是高门槛。
14. ⚠️ **部署形态**：独立 LoRA **13.8 MB**（社区打包的 GGUF 为 **13.13 MiB**，`r=32 / alpha=64` F16，可校验 bit-exact，max Δ 8e-6）；**已合并适配器的 Q8_0 量化版 60 GB**；已有 GGUF 的用户用 **llama.cpp 的 `--lora`** 直接挂。**Apache-2.0**（配方、数据、评测一并公开）。

---

## 1. 与已有路线的对照：谁在适配谁

| 路线 | 谁适配谁 | 代表 | 我们 vault 里的记录 |
|---|---|---|---|
| **A. 模型适配 harness**（harness 侧适配模型） | Harness 为模型做适配层：换工具描述、换 prompt、换协议 | DeepSeek Harness 为不同 harness 做适配 | 2026-10-28 DSH 那篇 |
| **B. harness 反向特调模型**（本篇） | **冻结基座，在真实 harness 里 RL 训一个小 LoRA** | **HF harness adapters**（Pi / OMP / **Hermes** / DSH / OpenCode / Codex） | 本篇 |
| **C. 模型无关的多 harness 统一层** | 用一个协议层把多个 harness 拉平 | Mira / Orca / T3 Code 那一类 | 2026-12-10/12 两篇 |

→ **B 不是 A 的替代，是 A 的补集**：A 改「模型看到什么」，B 改「模型在这个具体循环里怎么行动」。**德勤若同时用 Hermes 与其他 harness，两条路都要留。**

---

## 2. 德勤落点（12 条）

> 框架口径提醒：**Hermes v0.14 仍是德勤唯一 Agent 框架（2026-06-29 决策不变）**。本篇提供的是**该决策的外部证据**与**可落地的特调路径**，不改变选型。

**C1 · ⭐⭐⭐ Hermes 被 HF 官方纳入适配器矩阵 —— 我们框架决策的第三方背书**
六个 harness = **Pi / Oh My Pi / Hermes / DeepSeek Harness / OpenCode / Codex**，且社区已自建 `AtomicChat/Inkling-2-Mini-Hermes-Agent-LoRA`。**在 Inkling-2-Mini 上，Hermes 是六个里准确率明确上升的**（SWE-bench Pro hard **42 vs 36** 题）；但在 **Qwen4 xhigh** 那轮，**Hermes 与 Codex 是唯一两个没省到 token 的**。→ **对外表述**：**Hermes 已被 HF 官方选为适配目标；它的收益更可能体现在准确率而非 token 效率。** 这既支持我们的选型，也提醒我们**别把「省 token」当成我们框架的卖点**。

**C2 · ⭐⭐⭐ 「先问：把基线降档行不行？」→ 写进我们的对外材料规范**
官方 Figure 12 的做法：**任何性能宣称，先加一条「把基线调便宜档位」的对照**；结果若改变结论，就**以基线为对照重新表述**（「我们不比谁更准，我们说**同样的钱能多做多少**」）。→ **这比我们已有的「先看分母」更进一步：问的不是「数字好不好」，而是「不是更好，而是够不够便宜」。**

**C3 · ⭐⭐⭐ 「省 Token」必须拆成「思考 token」与「交付 token」两栏**
Pi 下 reasoning token 减半，而**可见答案与工具参数降得少**；reasoning 占输出从 **67% → 59%**。→ **给客户报成本时必须拆开**：省的是「想得少」，不是「干得少」。**客户听到「省 28%」若不拆，会以为交付量也降了 28% —— 这是可以在验收报告里被当场拆穿的。**

**C4 · ⭐⭐⭐ 「限时依赖」披露纪律**
1 限时下 70.8% vs 56.2%，4 限时基座追平。→ **我们的任何「更快 / 更省」对比，必须同时给两个数：「同预算下的完成率」与「同完成率下的耗时」**，并注明限时设定。**这直接可以进我们的基准披露模板。**

**C5 · ⭐⭐⭐ 「特调件不向下迁移」→ 交付声明要写清档位**
xhigh 适配器降档推理 → 比同档基座差 **10.6 / 17.6 分**。→ 我们若交付「特调模型」，**声明里必须写：适配的 harness + 适配的推理档位 + 不可外推的边界**。

**C6 · ⭐⭐ 「checkpoint soup」= 不额外训练的低成本增益**
`0.50·S300 + 0.35·S200 + 0.15·S100` 权重平均 → **+6.9 分（空补丁失败几乎减半）**、token −8~11%、工具调用 −10%；**k=4 把配对 bootstrap 标准误减半**。→ **我们的模型/策略迭代也应保留多个 checkpoint 并做权重平均**，而不是只留最后一个。**「多留几个 checkpoint + 训完做平均」是一条零成本建议。**

**C7 · ⭐⭐⭐ 诚实披露的教科书形态（可直接抄）**
官方主动写：合并提升 **+4.8 分（p<0.0001）**，**但 cwe-bench 仍在噪声内（p=0.12）**，并解释原因（近 2/3 任务从未解出）；还写明**下一步该合并不同语言训练 mix 的适配器，而不是单次运行的 checkpoint**。→ **「哪部分没提升、为什么没提升、怎么才能提升」三段都写出来**，这是我们对外材料该有的形态（对齐 Vork 的诚实披露规范、Talos 的逐位相同、DSH 的账本口径）。

**C8 · ⭐⭐ 「95% 区间全含 0」也要照实说**
模型卡自己写明准确率差异的每个 95% 区间都包含 0。→ **只能说「效率提升」，不能说「更准」**。→ 这条同时是我们的**红线**：客户材料里出现「更准」而没有置信区间，就是我们自己违规。

**C9 · ⭐⭐⭐ GRPO 训练期踩坑 = 我们「模型错 vs 系统错」归因纪律的同构验证**
Codex 的 auxiliary 步骤标记不一致导致 **12% rollout 被拒**；**DSH 的 65k compaction headroom 在 131k 窗口上把阈值压到 32k → 72% 时间花在压缩、41/86 超时**；Pi 的隐藏 16,384 token 上限砍掉 17/89 全败。→ **这一类故障全部「看起来像模型不行」**。→ **我们的内核下限要加一条：任何能力下降先排查 harness 配置（上下文窗口/压缩阈值/工具上限），再下「模型不行」的结论。** 而且**其中一条就发生在 DSH 上** → **我们自己的框架也有同样的雷区**。

**C10 · ⭐⭐ 部署经济学：一份底座 + N 个适配器**
**13.8 MB vs 60 GB**；已有 GGUF 的用户 `--lora` 挂载即可。→ **政企私有化的新形态**：客户内网跑一份**冻结的基座权重**，每个 harness 挂一个几十 MB 的适配器，**换工具不用重下模型**。→ **对我们做「多 harness 并存」交付的成本模型是结构性利好。**

**C11 · ⭐⭐ 「训一个自己的适配器」门槛 ≈ 10 美元**
官方教程：**LFM3-1.7B + Pi，2×H200，约 $10**。→ **我们完全有能力做一次 pilot**：拿我们的 Hermes v0.14 + 一个开源底座 + 自建的“可验证任务集”，训一个 Hermes 专用适配器。→ **但要先有可验证任务集**（见 C12）。

**C12 · ⭐⭐ 任务集方法论（我们做 pilot 的前置条件）**
GRPO 里**全对/全错的组优势为 0、不贡献梯度** → 必须造「混合信号」题；任务三分为全对/混合/全错；**先按任务族分组再切 train/test 防泄漏**；用 verifier（跑测试）判分；**safeagents 风格的工具调用安全检查**要在训练回路里。→ **对我们：德勤项目里那些「有明确验收脚本」的任务，正是天然的 RL 训练集** —— 这是我们相对开源社区的结构性优势（客户场景的任务是**可验证**的）。

---

## 3. ⚠️ 红线

1. ⚠️ **「21% fewer tokens」是跨档位对比**（adapter@high vs base@low），**不是同设置** → 引用必须写清两侧档位；且模型卡自己给了每档同设置的准确率差与 95% 区间。
2. ⚠️ **「更准」不可宣称**：准确率差异的 **95% 区间全部包含 0**。
3. ⚠️ **限时会改变结论**（1 小时 vs 4 小时）→ 任何限时对比都要报放宽后的结果。
4. ⚠️ **特调件不向下迁移**（xhigh 降档 → −10.6 / −17.6 分）→ 官方把 xhigh 系列当 **experimental preview**。
5. ⚠️ **GGUF 量化版未验证**：官方跑分来自**未量化模型**；社区打包的 13.13 MiB GGUF 与官方 13.8 MB 是不同产物（社区自报 bit-exact，max Δ 8e-6，**未经我们复核**）。
6. ⚠️ **同名不同物**：**Atomic Chat 的 `Qwen4-35B-A3B-Agent-LoRA`**（约 **102,000 参数**、作者自报 UltraTerminal 82.3%→88.5%、SWE-bench Pro 小样本 4/4）**与 HF 官方不是同一件事**；`harness-hub.org`（skills/plugins 目录站）与 `huggingface.co/harness-hub`（模型组织）也易混。
7. ⚠️ **本机 huggingface.co 443 不可达**（curl 直接 connect 失败）→ 本文规格以**官方 GitHub 博客源**（`huggingface/blog/harness-adapters-for-all.md`，41 KB 可读）+ 第三方镜像交叉为准；**也意味着我们无法本地下载 GGUF 做验证**（与 vault 里「Kokoro 权重许可未核（HF 不可达）」同类问题）。
8. ⚠️ **训练门槛对大模型仍高**：h200x2 / h200x4 + 65k token 窗口 + 可验证任务集工程（UltraTerminal ~5k / UltraCyber ~6.5k / UltraTerminal Hard 1,060 题）→ **只有「小模型 + 自有任务集」路线对德勤是现实的**。
9. ⚠️ **社区合并包未验证**（`pragmaticcs` 的 Pi+Hermes+Codex+OpenCode+OMP SuperAdapter GGUF、`The-Focus-AI/harness-bench` 工作台）→ **引用前必须自测**。

---

## 4. 待续

- [ ] **做一次 Hermes 特调 pilot 的可行性评估**：底座选型（Qwen4-35B-A3B / Inkling 2 Mini / LFM3-1.7B）、**我们自己的可验证任务集从哪来**（客户场景的验收脚本天然可验证）、**verifier 怎么写**、safeagents 式工具安全检查怎么接。⭐ 门槛参考官方：**2×H200 ≈ $10（小模型）**。
- [ ] **读** `harness-adapters-at-scale`（第一批适配器，Qwen3.8-27B）与 `harness-hub/harness-adapters` 两篇早期博客，补齐「Pi / OpenCode / Hermes 在 Qwen3.8 上的数据」。
- [ ] **核 Hermes 适配器模型卡的完整表**（`harness-hub/Inkling-2-Mini-hermes-adapted` 与 `Qwen4-35B-A3B-hermes-adapted-xhigh-preview`），把 Hermes 的准确率/效率曲线单独抽出来 → 这可以是**我们框架决策的对外佐证材料**。
- [ ] **把 C2–C8 写进我们自己的《对外材料披露规范 v1》**（基线降档检查 · 限时披露 · token 拆分 · 置信区间 · 拆解不向下迁移 · 未提升部分也要写）→ **这份规范可以跨 3D 线、Agent 线、数字人线通用**。
- [ ] **与 Pi Roam 那篇合并观察**：Pi 正在成为「被特调的目标 harness」；而 Pi Roam 又把「插件可热替换」做成原生语义 → **「模型侧特调」+「运行时侧插件」可能是同一条工具链的两端**。

---

## 附：可直接引用的原话

> **「Think like high, spend like low.」** —— Hugging Face 官方博客主标语

> **「Figure 12 changed how we read the xhigh results.」** —— 官方博客（他们自己做了「把基线降档」的对照后改写了结论）

> **「We found that the evaluation process was dependent on the time limit. With a four-hour limit, the base model caught up to a similar pass rate.」** —— 官方博客（限时依赖）

> **「an xhigh adapter does not transfer down to lower thinking modes … because the adapter learned to compress long xhigh reasoning traces.」** —— 官方博客（特调不向下迁移）

> **「Every 95% interval includes zero.」** —— 官方模型卡（准确率差异不显著）

> **「Merging across different language and CVE-repair mixes … rather than checkpoints from a single run.」** —— 官方博客（下一步该怎么做）

> **「a permission and the write it permits must be one decision.」** —— （Chord 设计文档里的同类纪律，本篇「工具调用安全检查必须在训练回路里」是同源思想）
