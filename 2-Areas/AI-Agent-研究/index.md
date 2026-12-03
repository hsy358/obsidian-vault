# Research/ Index

> 由 `gen_index.py` 自动生成（28 条目）。OKF 规范渐进披露。


## AI-Native / R&D

* [Block Buzz — Hive-Mind 协作平台（GitHub 仓库分析）](2026-07-25 - Block Buzz - GitHub 仓库分析.md) — Jack Dorsey 旗下 Block 推出的开源 人类 + AI Agent 协作工作区，底层是自托管 Nostr relay，所有消息/git 事件/工作流都建模为同一类签名事件。  `github-repo-analysis · 2026-07-25`
* [Multica — AI 编程员工管理平台（GitHub 仓库分析）](2026-07-25 - Multica - GitHub 仓库分析.md) — Multica 是位于 Claude Code、Codex、OpenClaw、Hermes 等执行器之上的 Agent 团队管理与任务控制平面。  `github-repo-analysis · 2026-07-25`
* [OKF 与 vault 差异 audit 表](2026-06-22 - OKF 与 vault 差异 audit 表.md) — 对比 Google OKF v0.1 规范与何大人 /root/vault 实际数据，给出兼容性评估、差距清单、改进优先级。  `research-report · 2026-06-22`
* [YX AI Delivery Harness 对照分析 + Self-Driving R&D 方案 v2.1](2026-06-17 - YX AI Delivery Harness 对照分析 + 方案 v2.1.md) — YX Harness 底部双栏结构：  `research-report · 2026-06-17`
* [Self-Driving R&D v3.5 — 架构深度设计（架构维度，无代码）](2026-06-17 - Self-Driving R&D v3.5 架构深度设计.md) — 我们的系统围绕 4 个核心轴设计：  `architecture-design · 2026-06-17`
* [Self-Driving R&D v3.3 — Loop Engineering 自主改进闭环](2026-06-17 - Self-Driving R&D v3.3 Loop Engineering.md)  `research-report · 2026-06-17`
* [Self-Driving R&D v3.2 — YX Harness 二次分析后的深化](2026-06-17 - Self-Driving R&D v3.2.md) — YX Harness 显示 1-2-3-4-5 小数字点，我们用 sub-step JSON 实现：  `research-report · 2026-06-17`
* [AI-Native R&D 自驱动闭环 v3.1（35min 规则 + Ralph Loop + HTN + 5-Layer Runtime + DeepWiki）](2026-06-17 - AI-Native R&D 自驱动闭环 v3.1.md) — 1. 35-min 是硬限制（不是建议）— 超过就降级 2. Ralph Loop 是 1 行 bash — 简单但有效 3. HTN 减少 75% LLM 调...  `research-report · 2026-06-17`
* [AI-Native R&D 自驱动闭环 v3.0（GAN 架构 + Loop Engineering + 长跑实战）](2026-06-17 - AI-Native R&D 自驱动闭环 v3.0.md) — 每次 subagent 输出后，强制 validator 跑一遍： - 输出中提到的文件存在吗？ - 提到的数字（如"覆盖率 85%"）能验证吗？ - 跟 sp...  `research-report · 2026-06-17`
* [AI-Native R&D 自驱动闭环方案 v2.0（扔需求进去，AI 跑 10+ 小时自己闭环）](2026-06-17 - AI-Native R&D 自驱动闭环 v2.0.md) — 1. 确认方向 ✓（已说"扔需求进去跑 10+ 小时"） 2. 选第一个项目（建议：context-recovery v2 升级 或 PPT 复刻 V2） 3....  `research-report · 2026-06-17`
* [AI-Native R&D 全流程方案 v1.0](2026-06-17 - AI-Native R&D 全流程方案 v1.0.md) — 1. Harness 先行：基础设施先固化（OpenClaw / Claude Code） 2. Skill 模块化：每个环节一个 Skill，可复用 3. S...  `research-report · 2026-06-17`
* [公众号文章入 AI 知识库 完整搭建指南（OpenClaw + Obsidian + GitHub）](2026-06-21 - 公众号文章入 AI 知识库 完整搭建指南（可发布版）.md) — 刷到一篇深度长文 → 收藏 → 再也没打开过。这是绝大多数人的现状。  `build-guide`
* [知识工程三角：OKF 格式层 + KDD 流程层 + 成熟度评估层](2026-06-16 - 知识工程三角：OKF 格式层 + KDD 流程层 + 成熟度评估层.md) — 1. TL;DR —— 一句话 2. 三篇文章的核心模型 3. 三角理论：格式层 + 流程层 + 评估层 4. 延伸视角：Agent Harness 动态层 5...  `research-report`
* [Routa — Deep Research Report](2026-06-12 - Routa - Deep Research.md) — Routa is a workspace-first multi-agent coordination platform for software delive...  `research-report`
* [Hermes Desktop — Deep Research Report](2026-06-12 - Hermes Desktop - Deep Research.md) — Hermes Desktop is a native cross-platform desktop application (macOS, Windows, L...  `research-report`
* [Harnss — Deep Research Report](2026-06-12 - Harnss - Deep Research.md) — The project is maintained by OpenSource03 and licensed under MIT. It is built wi...  `research-report`
* [Goose — Deep Research Report](2026-06-12 - Goose - Deep Research.md) — 1. Project Overview 2. Technical Architecture 3. All Major Features 4. The MCP E...  `research-report`
* [OpenConnector — AI Agent 的 SaaS 工具网关（GitHub 仓库分析）](2026-08-25 - OpenConnector - GitHub 仓库分析.md) — 位于 Agent 与外部 SaaS 之间的"工具调用层 + 凭据隔离层"：通过 MCP / HTTP / SDK / CLI / OpenAPI 五种协议暴露 1000+ SaaS 的 10000+ Actions，让 Agent 调用外部应用时永远不接触明文密钥。  `github-repo-analysis · 2026-08-25`
* [DeepSeek Harness + DS Bot — 架构范式参考](2026-10-28 - DeepSeek Harness + DS Bot - 架构分析与德勤项目借鉴点.md) — DSH 是开源框架里把「可插拔执行器」做得最彻底的一个：**Capability Seam 三角色**（Definition / Provider / Consumer）正好是德勤执行器抽象层的现成范式；**Profile/Bundle** 打包的是配置行而非代码，直接回答「独立可部署 + 模块化打包」。DS Bot 的 **context steward checkpoint**（就地压缩、历史仍可检索）、**secret 遮蔽**、**「记忆是数据不是指令」** 均可借鉴。其致谢名单明确借鉴 **Hermes Agent / Hermes Bot Mode** → Hermes 路线有社区共识支撑。  `github-repo-analysis · 2026-10-28`
* [rust-anything —— AI Agent 驱动的渐进式 Rust 重写（录制-对拍-闸门）与德勤执行器验收借鉴](2026-11-19 - rust-anything - AI Agent 驱动的渐进式 Rust 重写（录制-对拍-闸门）与德勤执行器验收借鉴.md) — MIT / Rust / 2026-11-16 建仓（3 天 3.3k star）。**不翻译代码**：profile 找热点 → analyze 排波次 → bridge 生成绑定 → record 录下原实现真实行为（cases.jsonl）→ Agent 写 Rust → diff 回放对拍 → shadow 生产双跑 → gate 机器判定"算不算完"。⚠️ 17x/20x 是 **batch 场景**（把循环搬进 Rust），逐条桥接通常更慢（TS 0.2–0.4x）。**可抄的不是 Rust，是「录制—对拍—闸门」验收范式** → 正好补德勤执行器抽象层缺的"等价性验收"，可作内核下限第 9 条。  `research-note · 2026-11-19`


* [Deep Agents —— LangChain 官方「生产级 Agent Harness」与 Yuxi / AGH / DSH Super-agent 的区分](2026-12-01 - Deep Agents 分析 - LangChain 官方生产级 Agent Harness 与德勤借鉴点.md) — **MIT / ⭐31,700 / 2025-07-27 建仓 / 2026-12-01 仍推送**。⭐ **它就是我们 2026-07-09 存的 Yuxi 的 Agent 引擎**（Yuxi 的 `Context+Middleware+Toolkits+Backends` 不变式 = Deep Agents 的设计语言，当时没认出出处）。**四个项目不是竞品，是四层拼图**：Deep Agents = agent 内核零件盒（middleware 按 `.name` 就地替换 / Backend 两级协议 `BackendProtocol`→`SandboxBackendProtocol` / 上下文三级漏斗 offload 20k→summarize 85% max_input→prompt cache / SKILL.md 渐进披露三层 / subagent isolated-vs-fork 双模）/ Yuxi = 多租户平台 / AGH = 账本权威企业运行时 / DSH Super-agent = 组织级派活调度。⚠️ **治理层全空**：审计账本 ❌、不可变策略 ❌、确定性路由 ❌（`task` 由 LLM 自主选）、灰度 observe ❌、成本记账 ❌、本地沙箱 ❌（Python SDK 无 Docker 隔离，`LocalShellBackend` 零隔离，官方 issue #2882 12 reaction）→ **它把租户/审计/沙箱统统推给 LangSmith 商业版**。✅ 官方 THREAT_MODEL.md（39KB / 9 威胁）可直接改写成客户安全评审基线。⚠️ **todo 不是它自带的**（`TodoListMiddleware` 属 LangChain，仅 Codex profile 挂载）；官方"Multi-tenancy: Built-in"指 Managed 服务非 OSS SDK。  `research-note · 2026-12-01`
* [LobeHub × DeepSeek Harness（super-agent）—— 组织级 Agent 两条路线对比与德勤借鉴点](2026-11-22 - LobeHub × DeepSeek Harness（super-agent）- 组织级 Agent 路线对比与德勤借鉴点.md) — **两者不在同一层**：DSH/super-agent = 可白嫖的架构范式（MIT/Apache-2.0，能进交付物）；LobeHub = 组织操作系统成品（主仓 **LobeHub Community License，衍生分发需商业授权**，⚠️ 与 Apple HALO 同类坑）。⭐ LobeHub `lh hetero` 已把 **DeepSeek Harness / OpenClaw / Hermes** 一起纳管 → 我们的执行器抽象层有了真实商业对标物。⭐ **Acceptance（Apache-2.0）** 把验收做成 observable checks + 截图录屏 + 单条打回 + 批注沉淀为下一轮 lesson → 补 DSH/super-agent 最弱的一环，可作内核下限第 9 条。⚠️ **「Lobe 70%/$1.68」未证实**（FrontierHarness 榜单无 LobeHub）；⚠️ 「Vercel 300 秒 / 队列+Redis / Remote Tool Calling」非官方口径；⚠️ 官方无「三层 Agent」命名（是 Agent / Group+Orchestrator / Task / Workspace）。  `comparison-note · 2026-11-22`
* [solidworks-automation-skill —— Agent 驱动桌面 CAD 自动化，与「工具成功 ≠ 任务成功」的验收范式](2026-12-03 - solidworks-automation-skill - Agent 驱动桌面 CAD 自动化与「工具成功≠任务成功」验收范式.md) — **MIT / ⭐2,945 / Python 84,845 行 / 2026-03-17 建仓 / 2026-12-03 仍推送**。让 Claude/Codex/Cursor 直接走 COM 驱动本机 SolidWorks（草图→拉伸→打孔→装配→GB/T 工程图→导 PDF），Skill / MCP / Tauri 桌面端**三入口共用一份能力清单**。⭐ 价值不在 CAD，在**「怎么证明 Agent 真做完了」的五件套**：① 能力分级（verified 8 / pilot 28 / not_implemented 1，缺能力返回结构化 `CAPABILITY_GAP` 交还 Agent）② 交付新鲜度门禁（worker 侧 SHA-256 基线取证，**执行器自报不能覆盖 worker 取证**；`producedThisRun` 三态 true/false/null→待复核；只改时间戳不通过）③ 验收量化到数值容差 + 公差来源 URL + **未确认清单 `unconfirmed` 单独列出** ④ 静默失败唯一判据（`extrude_cut()` 返回 None 不报错；**包围盒自检会把悬空草图算进去 → 假阳性**）⑤ 工具 schema 成本治理（66 工具 ≈ 23,404 token → discovery 模式只露 3 个检索入口）。作者主动交代边界：远端**无 CAD 真机证据**、本机通过 ≠ 跨机器通过、CI 通过 ≠ 治理闭环。⚠️ 仅 Windows + 正版 SolidWorks；2027 版 `verified_versions` 仍只有 2024/2026。✅ **MIT 许可**（与 HALO/DSH 的 Apple 专有、LobeHub 社区许可同类坑不同）→ 方法可借鉴、可商用。  `research-note · 2026-12-03`

## OKF / 知识工程

* [Google Cloud OKF — Open Knowledge Format](2026-06-22 - Google Cloud OKF Open Knowledge Format.md) — 不是 SDK、不是查询语言、不是中间件——就是一组带 frontmatter 的 .md 文件 + 目录结构。  `research`


## 物理智能 / Physical AI

* [Apple HALO — 感知式人形机器人全身动作（纯仿真数据 + 零样本 sim2real 91%）与德勤 Physical AI 借鉴点](2026-11-17 - Apple HALO - 感知式人形机器人全身动作（纯仿真数据 + 零样本 sim2real 91%）与德勤 Physical AI 借鉴点.md) — 苹果 arXiv:2611.06908：1000 套程序化住宅合成 300 小时第一视角「图像+语言+全身动作」语料，三层全机载栈（编排器 0.5Hz / 动作生成器 3Hz / 感知式跟踪器 50Hz），在 6 个未建图真实家庭、360 次试验中单任务 91%、多任务 70%。⚠️ 代码公开但 **LICENSE 是 Apple 专有协议**，不可 fork 进客户交付物。最值得抄：训练时前缀条件化（接缝连续性 +18 分）、环境数量边际曲线（加场景比加动作便宜）、特权专家→多教师蒸馏→多 critic 微调三阶段。  `research-note · 2026-11-17`
* [Datawhale Dive into Embodied AI 开源教程 — 中文具身智能工程教程体系与德勤 Physical AI 借鉴点](2026-11-30 - Datawhale Dive into Embodied AI 开源教程 - 具身智能中文工程教程体系与德勤 Physical AI 借鉴点.md) — Datawhale 中文具身智能教程（⭐897，2026-04-28 建仓），四栏结构：导论 / 理论（控制器·RL·VLA·世界模型·感知·ROS2）/ 实战（人形9·四足6·机械臂11·VLA3·移动操作3）/ 浏览器在线仿真（7 款机器人 + `P` 键外力推撞）。⭐ 真正价值在工程流程：**Sim2Sim 六大掉点根因 + 数值合同门禁（max_diff<1e-5 + 关节名映射 + 清 LSTM 隐状态）+ 验收脚本化（5 组指令不看视频看数字）**、**Sim2Real 五阶段安全上机 SOP（离线回放→悬空干跑→保护绳零速→30-50% 限幅→渐进抗扰）**、真机三层解耦部署 + 四态 FSM。诚实报数样本：Go2 MJX→官方栈旋转 `wz 0.81→0.41`（掉一半）。⚠️ **许可红线：README 徽章 CC BY-NC-SA 4.0（非商业）且根目录无 LICENSE 文件** → 方法可借鉴，代码不可进商业客户交付物。  `research-note · 2026-11-30`
* [Robot Harnesses —— 29 项具身智能 Harness 盘点解读与德勤执行器抽象层借鉴](2026-11-30 - Robot Harnesses 29 项盘点 - 具身智能 Harness 格局与德勤执行器抽象层借鉴.md) — 公众号「human five」2026-11-28 盘点 29 项机器人 Harness（+约 50 项其他），五分类：直接操作9 / 引导学得策略3 / 自我改进8 / 训练策略2 / Harness设计评估7。⭐ 核心发现：**同一模型换 Harness 差 31 个百分点**（Codex 97% vs Inspect Robots 66%，真机 120 次/harness）；**OpenRUA「工作区即 Harness」零抽象打到 CaP-Bench 99.0%**（反直觉）；**COAP「具身图灵机」纯代码 70.24% vs 最强 Harness 31.38%（+38.86pp，测试时不调模型）= 我们"内核不调 LLM"的物理域背书**；⚠️ **安全对齐失效**：文本拒绝率 73% → 动手 18–25%，危险动作率 14%→47% → 内核 8 条最好的对外论据。许可分三档：**uni-robot-agent 是 MIT 可商用**；Apple ml-amp 与 Anthropic MHS 许可受限。  `research-note · 2026-11-30`
* [Agnes Harness (AGH) 分析 —— 账本权威内核 + 双系统 + 受治理 RSI，与德勤调度内核逐条对照](2026-11-30 - Agnes Harness (AGH) 分析 - 账本权威内核 + 双系统 + 受治理 RSI 与德勤调度内核对照.md) — **Apache-2.0** 企业级 Agent Harness（⭐3491，Node 24 + Cordis，70 个 workspace 包 / 2367 个测试文件），定位「LLM 是大脑、Agnes Sys1 是小脑、Harness 是记忆、MHS 是身体」。⭐ **与我们 8 条内核下限逐条同构**：单写入点 append-only 账本 + RFC8785 JCS + SHA-256 哈希链（**断链即 `E_LEDGER_INTEGRITY` 拒开**）、**九接缝 fail-closed**（`E_SEAM_MISSING`）、一次性授权 + 作用域分级 + 服务端权威、**TOOL_OUTCOME_UNKNOWN 不静默重试**、缺口显式化（"模型自述不算证据"）。**Superagent = DeepSeek dsh-superagent-prototype 的 MIT 移植**；**loop-jev = parkavenue9639/jevloop 的 Apache-2.0 移植** → 我们借鉴的 Super-agent 与本机 jev-filter 都有了可商用宿主。RSI 只改数据不改代码，经 twin-world 三分 + 人工签字 + 200 任务 probation + 统计自动回滚。⚠️ **插件是可信进程内代码（非沙箱）、Windows 无 L1 命令沙箱、MHS 设备接入仍在进行中**；两个技术报告仓无 LICENSE。ALE 榜 21.7% pass rate。  `research-note · 2026-11-30`

## 其他研究

* [Self-Driving R&D v3.4 — 每个环节细化设计方案](2026-06-17 - Self-Driving R&D v3.4 每个环节细化设计.md) — 详见 A1. Access stage。  `technical-spec · 2026-06-17`
* [Self-Driving R&D · 独立可移植版 v4.2（生态融合版）](2026-06-19 - Self-Driving R&D 方案 v4.2（生态融合版）.md)  `note`
* [Self-Driving R&D · 独立可移植版 v4.1（深度优化）](2026-06-19 - Self-Driving R&D 方案 v4.1（深度优化版）.md) — v4.0 把阶段当成"8 个独立 stage"，但真实 R&D 中： - 阶段可以跳过（小项目不需要探索） - 阶段可以重复（验证不通过要回到 apply 修复...  `note`
* [Self-Driving R&D · 独立可移植版 v4.0](2026-06-19 - Self-Driving R&D 新方案 v4.0（独立可移植版）.md) — 每个阶段声明自己需要哪些 Skill，由 SkillRouter 在该阶段触发时自动加载：  `note`
* [Self-Driving R&D · 实战成本分析（v4.2 冷静版）](2026-06-19 - Self-Driving R&D 实战成本分析（MVP 优先）.md) — 对单个小项目来说，纯手工可能更快。  `note`
* [Self-Driving R&D · v5.0-lite（3.5 原则 + 独立可移植）](2026-06-19 - Self-Driving R&D v5.0-lite（3.5 原则 + 独立可移植）.md) — 要不要我直接开始写 workflow.yaml + 核心 6 个 Python 文件的代码？  `note`
* [知识工程框架图（Mermaid 版）](2026-06-16 - 知识工程框架图（mermaid）.md) — 由 MiniMax M3（小助）根据 4 篇微信文章整理；v0.3 草稿，2026-06-16  `framework-diagram`

