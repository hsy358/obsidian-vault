---
title: "Rattle（Anthropic）—— 可证明的 AI 编程语言（依赖类型 × x86 形式化模型 × 证明助手）与德勤落点"
type: research-note
created: 2026-12-21
source_article: "https://mp.weixin.qq.com/s/AZ1T0S8FYBT0kiHbqstYsA"
source_article_file: "2-Areas/公众号文章/2026-12-20 - Anthropic开源AI新编程语言Rattle！Rust作者看呆了.md"
source_article_2: "https://mp.weixin.qq.com/s/m96-bUNpScQQuCWF_E1FQg"
source_article_2_file: "2-Areas/公众号文章/2026-12-19 - 刚刚，Anthropic开源编程语言Rattle！Rust危？.md"
repo: "https://github.com/anthropics/rattle"
license: "Apache-2.0"
tags: [Rattle, Anthropic, 形式化验证, 依赖类型, 证明助手, AnTT, x86形式化模型, AI生成代码, AI-Coding, Agent-Skills, 交付物卫生, 德勤落点]
---

# Rattle（Anthropic）—— 可证明的 AI 编程语言

> **一句话**：Anthropic 开源了一门 Rust 风格、**依赖类型**的系统语言，配套自研证明助手 **AnTT** 与 **x86 处理器 + Linux 的形式化模型**，宣称能把「AI 写的代码」从源码一路证明到**目标处理器上跑的二进制字节**——为「AI 接管零容错核心系统」补上最后一道信任门。
> **⭐ 本篇最大价值不是「又一种更快更安全的语言」，而是一套可抄的范式**：**把「AI 生成」与「形式化验证」焊成流水线**——并且官方**主动公开信任基线与已知漏洞**，这份自曝清单本身就是交付物卫生的教科书。
> **口径**：属 AI 编程语言 / 验证工具线，**不参与 Agent 框架选型**（Hermes v0.14 仍是德勤唯一框架，2026-06-29 决策不变）。

---

## 0. 核实基线（GitHub API + 仓库实读，2026-12-21）

| 项 | 值 | 备注 |
|---|---|---|
| 仓库 | `anthropics/rattle` | API |
| 许可 | **Apache-2.0** | ✅ 绿灯，可商用（注意不是 MIT，需保留 NOTICE） |
| 主语言 | **Rust**（AnTT 是 Rust 实现；Rattle 自举编译器 + x86 模型用 Lean） | — |
| ⭐ / fork / open issue | **25,778 / 1,975 / 456** | 建仓四天涨到 2.6 万星；456 issue 未收 |
| 建仓 / 最后推送 | **2026-12-17 15:10:54Z** / **2026-12-17 18:59:46Z** | **只有一个 commit（`Initial release`）**，之后零提交 |
| 体积 | repo size **151,161 KB ≈ 151 MB** | 与文章「151MB 源码」吻合 |
| 文件量 | 递归 tree API 返回被截断，**已可见 49,412 个文件**（截断前） | 文章称「7 万多个文件」量级合理，未能独立验证到精确值 |
| 文件构成 | **`.antt` 37,550**（证明项主体）/ **`.rt` 5,564**（Rattle 源码）/ **`.rs` 1,724** / `.bazel` 1,089 / `.lean` 50 | `x86-model/` 与 `skills/` 因 API 截断未出现在统计中 |
| README 声明 | `Research preview. Not maintained and not accepting contributions.` + ⚠️ **未经安全审计，不可用于部署或验证不可信/恶意代码** | 第一屏就是免责声明 |

**仓库顶层结构（实读）**：`rattle/`（语言+编译器+标准库+examples）、`antt/`（证明助手，Rust）、`x86-model/`（Lean 写的 x86+Linux 形式化模型）、`skills/`（给 Agent 用的 `SKILL.md` ×2）、`AGENTS.md`、`CLAUDE.md`、`LICENSE`、`NOTICE`、`README.md`。

`rattle/` 内：`compiler/ logic/ library/ reference/ tests/ examples/ docs/ bootstrap.sh bazel/ third_party/`；
`rattle/examples/`：**`ray_tracer/` `zlib/` `exprc/` `chunks/` `rounding/`**；
`rattle/docs/`：**`THREAT_MODEL.md`(7.7KB) `THREAT_MODEL_DETAILS.md`(78.8KB)** `GUIDE.md` `REFERENCE.md` `BY_HAND.md` `MACROS.md`；
`skills/rattle/SKILL.md`(15.9KB)、`skills/antt/SKILL.md`(15.8KB)；
`x86-model/`：`x86/ x86-run/ x86-user/ x86-demo/ x86-examples/` + `lakefile.lean`。

---

## 1. README 的三项目标（原文 + 口径纠正）

> 原文：*Rattle is a Rust-like, dependently-typed language*，目标三条：
> 1. **Correctness** — 端到端验证，一直覆盖到**目标处理器上运行的可执行文件字节**；默认含内存安全，可扩展到大型系统的功能正确性证明，并**明确声明对环境的假设**。
> 2. **Fast compilation** — *aims for* **比 Rust 快 10 倍的 debug 构建**，增量模式下 **<100ms**（改一行到出二进制）。
> 3. **Fast binaries** — 具备**完全经过验证的自举 O3 后端**，**与 LLVM O3 同台竞技（competitive）**。

⚠️ **媒体口径 vs 官方口径**（这一栏是本篇的防骗重点）：

| 媒体说法 | 官方原文 | 判定 |
|---|---|---|
| 「比 Rust 编译快 10 倍」 | *aims for* 10x faster **debug builds**；<100ms 是**增量模式目标** | ⚠️ **是目标，不是实测结论** |
| 「性能硬刚 C++」 | *competitive with* LLVM O3 | ⚠️ **同级**，不是超越 |
| 「光追比 Intel Embree 还快 10%」 | 大场景（百万级几何体）**0.9x–1.0x**（即持平到快约 11%）；**小场景反而慢 1.2–1.6 倍** | ⚠️ **标题党**（只取了大场景最好值） |
| 「zlib 解压 1880 MiB/s，是 libdeflate 的 1.59 倍」 | *about **1.5x** as fast as libdeflate*（preliminary） | ⚠️ 方向对，但官方自述 **preliminary**、只在**单颗 AMD Zen 5** 上调优、**缺 streaming 与 preset dictionaries**、并明写「结果用于展示可能性，不主张这是最好的 zlib 实现」 |
| 「证明引擎 1.72 万行内核，没人逐行读过」 | THREAT_MODEL 只说 *no person has read the kernel line by line*，**未给行数** | ⚠️ **行数为媒体估算**，官方未认 |
| 「从 x86 字节码层面数学级完全验证」 | ✅ 属实，但 README 同时写明：**表面语言尚无定义语义，源码→MIR 的前端编译仍被信任** | ⚠️ **有信任基线缺口** |

---

## 2. 三个 demo：官方 README 原文口径

**① 表达式编译器 `examples/exprc/`** — 规格就是一个解释器，**定理只有一行**：Linux 加载并运行它吐出的字节时，打印的就是解释器的返回值。

**② 已验证的 zlib `examples/zlib/`** — 三种实现（规范直译 / 优化 / **内联汇编**）满足同一份 **500 行规格**，**连内联 x86 汇编也被证明**；解压约 libdeflate 的 1.5 倍。对照基准跑在 AMD EPYC 9R45（Zen 5）。

**③ 已验证的光线追踪器 `examples/ray_tracer/`** — 从**实数域的渲染方程**一路证到浮点、SIMD 与线程；规格被证明**收敛到渲染方程**；实现与工业级光追器在数百万几何体上「competitive（preliminary）」。

**⭐ 证明过程中顺手抓出自己 Demo 的 bug（原文）**：
> *the second rules out **z-fighting** between coincident faces… Checking the conditions then surfaced several (very minor) bugs in our own demo scenes! For example, `town` contained **64 places** where differently colored shapes shared a sliver of a face, and `hall` contained **675 shapes** that reflected all of the light in a color channel.*

→ 媒体转述的「64 处 / 675 个」**与官方原文逐字吻合**（可信度高）。另：五个场景的**每色彩通道平均绝对差** 从 `stairs` 的 **0.001/255** 到 `hall` 的 **1.9/255**，媒体数字亦属实。

**基准口径的诚实度值得抄**：官方写明 *These measurements used an earlier version of the compiler, and **the benchmark is not included in this repository***；且 Embree 对照组是「C++ 移植版 + Embree 建/遍历 BVH」，因为 Embree 只是求交库、不含采样与着色。

---

## 3. AnTT：自研依赖类型证明助手

- 直谓的笛卡尔立方类型论；**所有契约与证明都用它写**。
- **规模**：把 **Lean Mathlib 几乎全部（230,940 条定理中除 88 条外）** 译为 AnTT 库并检验通过；官方称 16 核冷启动约 **6 分钟** 检完。
- **前沿数学**：把 Levent Alpöge 借助 Claude 完成的**广义黎曼猜想** Lean 证明翻成 **1.4 GB AnTT 证明项**并检验通过 —— 官方注明 **该证明尚未经同行评审**。
- **⭐ 一个媒体没提的关键事实**：`antt check` 信任的是**快内核**；但仓库里还有**一个经 Aeneas 验证过的慢内核** —— 可用 `antt-core --show NAME` 对关键定理做**无缓存复检**（`export ANTT_CACHE_DIR=$(mktemp -d)`）。这是给「关键结论要二次复核」留的正规通道。

---

## 4. x86 形式化模型（`x86-model/`，Lean）

- 用 Lean + AnTT 写了一套 **x86 处理器 + Linux 用户态进程**的形式化模型，对照 Intel / AMD 手册建模，并补齐真实芯片偏离手册的行为；内存模型 **x86-TSO**。
- **可执行**：从复位启动 **4 核 Linux 7.0** 直到 shell（**5,200 万步，约 9 分钟**）；能在虚拟机里**嵌套启动第二个 Linux**；跑通 GCC、带 NumPy/SQLite 的 CPython、开 JIT 的 OpenJDK、TLS 1.3 的 nginx、以及 **Doom（70 帧）**；连 **Lean 本身**也在模型上跑，并对**关于模型自身的证明**做检验（约 50 分钟 / 7.2 亿步）。
- ⚠️ **模型 ≠ 真实硬件**：THREAT_MODEL 明写假设 **x86-64-v3** 处理器、**Linux 内核按预期行为**（提到 6.18）、覆盖 Intel Haswell+ / AMD Zen+，**排除 SEV/TDX 密钥、排除 FRED/精确采样/精确追踪**；并承认**模型会漏掉一些罕见执行**，其定理对这些执行**不作任何断言，连内存安全也不保证**。

---

## 5. AI-first：两份 SKILL.md 的「防偷懒家规」（原文引用）

仓库专门放了**给 AI 看的技能手册**（`skills/rattle/SKILL.md`、`skills/antt/SKILL.md`，遵循 Agent Skills 格式，可直接拷进工具的 skills 目录）。节选：

> *Under a time limit, **read the clock with `date` instead of guessing**, and use the time that is left.*
>
> ***Never get a pass by weakening a contract, strengthening a `requires`, or adding `proved = False`, `unproved` or `axioms`, unless you were asked to.** If a claim can't be proved, say which goal is open and why.*

→ 这与媒体转述几乎逐字一致，**属实**。且这套 SKILL.md 的写法（工作循环、grep 过滤、每个 crate 的 `BUILD.bazel` + `src/lib.rt` + `proofs/Lib.antt` 三件套）**本身就是「如何把 Agent 塞进一条工程流水线」的模板**，与宇树 RobotSkills（12-16）、OmniCAD-Skill（12-16）同属「**交付物 = Skill 目录契约**」这一路。

---

## 6. ⚠️ 信任基线与已知红旗（`THREAT_MODEL_DETAILS.md` 实读 · 媒体完全未提）

这是本篇**最值得抄、也最该提醒**的部分。官方自曝：

**① 前端（source→MIR）仍被信任，且已知有错**
> *The **front end miscompiles some programs with no error**, and accepts some that it shouldn't.*
> 前端曾与独立编译器在**约 26,000 个生成程序 + 14,000 个推断测试**上对拍，**查出数十个 bug（含误编译）**；**部分前端从未经过完整 review**；宏、方言与多数标准库是后加的、单独比较过。
> AI agent 审计（未覆盖 AnTT 与机器模型）**在验证后端未发现误编译**，但**在前端、外来代码支持与契约上发现数十个 bug，部分仍开放且未列出**。

**② AnTT 内核：攻击强度其实很低**
> *AnTT's kernel is new, and we have **attacked it for one morning**… It has changed since… **No person has read it line by line.***
> 内核在发布后至少出现过 **5 次错误答案，其中至少 4 次是「假命题的证明」**；发布前不久发现的 **2 次是 32 位溢出**（其一在 AnTT 默认内存上限下触发，约需 50 GiB 内存）。

**③ 缓存是 AnTT 自认「最弱的一环」**
> *AnTT's cache, which every verdict uses, is what AnTT calls its **weakest part**… over **half of the false statements that it is known to have accepted came through the cache**.*
> 已知路径：改动/移动库文件后旧缓存继续生效、`--logic-hashes` 漏列文件、零字节文件被当缓存命中、保存旧 `.cache` 目录等 → 官方称「已修，但仍可能有别的路径」。

**④ 其它诚实披露**
- *It doesn't defend against a wrong specification* —— **验证只保证「对规格正确」，规格本身可能写错**；
- *our linker writes have **no RELRO*** —— 产物**未开 RELRO 硬化**；
- 契约里的 `.new` 可让前置条件变空；`search` 战术的语义「由它搜到的东西决定」；**构建机上被篡改的 `src/`/`specs/`/命令行**是威胁面之一 → **信任链止于构建机**；
- 堆/栈耗尽仍可能中止进程；`rattle` **不给自己设内存上限**，官方建议外部限制常驻内存（自家证明在 12 线程下峰值约 **14 GiB**）。

**结论口径**：Rattle 现阶段是 **理念验证 + 研究预览**，**不可用于生产部署、不可用于验证不可信/恶意代码**。

---

## 7. 「编译通过 ≠ 任务成功」的第 N 次印证（本题最有价值的一课）

把 Rattle 的信任链画成一条线：

```
规格(spec)  ──[不可信: 人写的, 可能是错的]──▶  前端(source→MIR) ──[不可信: 已知有 bug]──▶
已验证后端 ──[已证明: 保持语义]──▶  x86 字节码 ──[已证明: 对模型正确]──▶  形式化 x86/Linux 模型
──[不可信: 模型 ≠ 真实硬件, 有明确假设边界]──▶  真实机器
```

- 媒体叙事：**「数学级完全验证、零 Bug、跑 C++ 性能」**；
- 官方实际：**「在一个明写着假设的模型上，对一个可能写错的规格，产出一个前端有已知 bug 的编译结果」**。

→ 这正是 vault 里反复出现的那条纪律（OmniCAD「工具成功≠任务成功」、AGH 账本「零模型调用」、Datawhale「验收不看视频看数字」）在**语言层**的重演：**验证的强度永远等于「可信基线」的强度**，而不是「技术标签」的强度。

---

## 8. 德勤落点（AI Native 交付线）

> **D1 「可信基线声明」模板**：交付物必须写明**信任链每一段的边界**（哪些是已证明、哪些是假设、哪些是已知缺陷），并像 Rattle 那样**主动列出已知漏洞**。→ 直接可抄 `THREAT_MODEL.md` 的结构：**What is trusted / What is not trusted / Known bugs**。
> **D2 「规格不是真理」纪律**：验收规格本身要被评审、被版本化、被哈希绑定（呼应 OmniCAD 的 SHA-256 复核绑定）。
> **D3 「AI 不得降级验收条件」条款**：`skills/*/SKILL.md` 里那句 *Never get a pass by weakening a contract… or adding `proved = False`* → **这就是给 Agent 用的「不许偷改验收标准」硬规则模板**，与宇树「拒绝语义一等公民」同族。**可直接写进德勤 Agent 交付的 Skill 契约**。
> **D4 「看时钟不许猜」类可执行约束**：限时任务必须读真实时钟而非估计 → 交付 Agent 的**超时/预算硬门禁**。
> **D5 「第二内核复检」通道**：关键结论可用**独立慢路径 / 无缓存路径**复检（`antt-core --show`）→ 交付流程里的**双路径复核**设计。
> **D6 「证据分类 + 未验证态」**：Rattle 的 verdict 只是一类证据，**不等于真实硬件上的运行结果** → 我们的验收表也必须区分「模拟证据 / 实机证据 / 未验证」，禁止用前者冒充后者。
> **D7 「基准不可入库就等于不可引用」**：官方自陈基准脚本未入库且用旧版编译器 → **对外引用性能数字必须锁 commit + 锁基准脚本**，否则只是营销素材。
> **D8 「零模型调用的判定内核」**：Rattle 的判定全在 AnTT 内核（确定性），**模型只负责写证明** → 我们的验收内核同样应保持**确定性、可复算、零模型判断**（呼应 AGH 账本）。
> **D9 「Skill 目录即交付物」**：`skills/{rattle,antt}/SKILL.md` + references 目录 + Bazel 入口 → 与宇树 / OmniCAD 同构，可合并成德勤 Agent Skill 交付物清单。
> **D10 「不可用声明前置」**：README 第一屏就写「未审计、不可生产」→ **我们的对外材料也把边界写第一行，不藏在末尾**。

**⚠️ 不能照搬**：① 依赖 **Lean + AnTT + Bazel + x86-64 Linux（无 glibc）** 的重型工具链，客户端环境几乎不可能落地；② **前端可信 + 缓存弱点 + 内核低强度审计**，现阶段不能作为生产门禁；③ 全部基准为**作者自测**，无第三方复核；④ 仓库**两个 commit 后零提交、456 issue 未收**，引用要**锁 commit SHA**（`Initial release` 为唯一 commit）；⑤ **Apache-2.0**（非 MIT）→ 商用没问题，但需保留 NOTICE 与修改声明。

**口径纪律不变**：Hermes v0.14 仍是德勤唯一 Agent 框架（2026-06-29 决策）；本篇属 AI 编程语言 / 验证工具线，**不参与框架选型**。

---

## 9. 待续

- 仓库 **456 个 issue 未收 + 零提交** → 需在 2027 Q1 复看是否转维护、是否有第三方审计报告（**一旦有第三方审计结论，本文第 6 节的权重需要上调**）。
- `x86-model/` 与 `skills/` 的完整文件清单未统计（tree API 截断）→ 下次用 clone 实测补全。
- 与 COMPILERTECH 的关系未查证；Rattle 提到的 `RELATED_WORK.md`（26.9KB）待读 → 下次补「与既有形式化验证工具的横向对比」。
