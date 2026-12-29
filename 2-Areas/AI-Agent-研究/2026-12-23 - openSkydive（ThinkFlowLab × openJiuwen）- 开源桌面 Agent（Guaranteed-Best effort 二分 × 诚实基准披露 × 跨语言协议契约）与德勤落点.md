---
title: openSkydive（ThinkFlowLab × openJiuwen）—— 开源桌面 Agent（Guaranteed/Best effort 二分 × 诚实基准披露 × 跨语言协议契约）与德勤落点
date: 2026-12-23
type: research-note
subject: ThinkFlowLab/openSkydive（Apache-2.0 / ★257 fork 57 issue 43 / 2026-12-15 建仓，8 天）+ openJiuwen-ai/computer-use（Apache-2.0 / ★124 fork 10 issue 49 / Python / 2026-10-29 建仓）+ arXiv:2611.36988《Towards Hyper Agents for Long-Horizon Computer Use: Harness Mechanisms in openJiuwen》（2026-11-27）
tags:
  - 德勤项目
  - AI-Agent
  - 桌面Agent
  - Computer-Use
  - 验收范式
  - 诚实披露
  - 安全门控
  - 本地化部署
  - 开源协议
status: 已核验（公众号原文 + ThinkFlowLab/openSkydive README 34KB + docs/{benchmarks,jiuwen-agent,private-mode,setup-check,using,privacy,mcp}.md 全文 + openJiuwen-ai/computer-use README + GitHub API 仓库元数据 + arXiv 摘要 + 原图 6 张逐张转录）
related_notes:
  - 2026-12-16 - Skydive刚出不到1天，开源平替项目Freefall.md（公众号，注意这是 OpenAI Skydive 不是 openSkydive）
  - 2026-12-05 - Cua + ego-lite - 桌面与浏览器双执行器与德勤执行器抽象层落点.md
  - 2026-11-30 - Agnes Harness (AGH) 分析 - 账本权威内核 + 双系统 + 受治理 RSI 与德勤调度内核对照.md
  - 2026-12-22 - Vork（Voyager）- Rust 写的 AI Agent 专用 3D VFX 渲染引擎（可证伪验收 × 场景即代码 × 基准诚实披露）与德勤落点.md
  - 2026-12-23 - Pi Roam（Earendil）- 开源 Coding Agent 变成多人 Agent 操作系统（Chord 能力刻度 × Durable 持久执行 × 插件热重载）与德勤落点.md
  - 2026-12-24 - MiniSkydive（MiG-NJU）开源全双工桌面 Agent - Fast/Deep 双模 × 端侧 ASR × Computer Memory × 自建 Skydive-Arena 与德勤落点.md
source_article: /root/vault/2-Areas/公众号文章/2026-12-18 - openSkydive 开源了！动动嘴，让 AI 帮你操作电脑.md2026-12-18 - openSkydive 开源了！动动嘴，让 AI 帮你操作电脑.md
---

# openSkydive —— 桌面 Agent 第一次把「保证 / 尽力」和「基准怎么测的」写进了产品文档

> ⚠️ **2026-12-24 修订（重要）**：本篇记录 openSkydive **论文自报**的 OSWorld-Verified **93.5%**。
> 同日核实 **MiniSkydive（MiG-NJU，Apache-2.0，⭐1,078）** 时发现：**MiniSkydive 团队用同一个 DeepSeek-V4.1-Flash 骨干、同样 360 任务 / 30 步预算 / 纯截图条件下复测 openSkydive，测得 Avg 14.4% / SR 14.2%**（同表里 MiniSkydive 47.5/47.2、Baseline CUA 47.2/46.7）→ **自报与第三方复测差 79 个百分点**。
> 差异来源 README 未解释（骨干/任务子集/流式-vs-轮次 harness/步数预算都可能不同），**但结论不变：对外引用 openSkydive 的 93.5% 必须同时写出第三方复测值与口径条件**。
> 详见姊妹篇：`2026-12-24 - MiniSkydive（MiG-NJU）…与德勤落点.md`（§3.1）。
> 另：命名地雷由「三个 Skydive」更新为**四个**——OpenAI Skydive（闭源）/ openSkydive（本篇）/ **MiniSkydive（MiG-NJU）** / Freefall（法国人）。

> 这篇公众号本身是官方宣传稿（作者号 openJiuwen），**数字口径有可查的出入**。但顺着它挖到仓库与论文后，发现这是**近几个月我们收到的「诚实度最高」的桌面 Agent 样本**：它主动写明「asks first 会漏」「Private mode 不保证什么」「加速完全来自本地模型、日常任务根本没用上本地模型」「被剔除的跑分和原因」「Windows v1 成本是估算的」。本篇价值**不在它多快，而在它把不确定的部分全部标了出来**——这正是我们「可证伪验收 + 诚实披露」内核下限可以抄的样板。

---

## 0. TL;DR

1. **openSkydive = 桌面壳**（`ThinkFlowLab/openSkydive`，**Apache-2.0**，★257 / fork 57 / issue 43，**2026-12-15 建仓，8 天龄**），**内核是华为系 openJiuwen 的 `computer-use`**（**Apache-2.0**，★124 / Python / 2026-10-29 建仓）。官网 `thinkflowlab.ai/openskydive`。⭐ **注意：这是「壳」与「脑」分属两个组织的组合**，交付时必须分别说明授权与版本。
2. ⭐⭐⭐ **本篇最值钱的一段（`docs/jiuwen-agent.md`）**：连续点击能力被明确切成 **「Guaranteed（无论模型怎么回答，因为 bridge 自己逐次检查）」** 与 **「Best effort（点到的是不是你想的东西）」** 两栏，并逐条列出**已知限制**（指针容差未在桌面实测；Windows 只跑过 area 模式、只在一台机器）。**把「能保证什么 / 不能保证什么」写进产品文档而不是藏进 FAQ**——这是德勤交付材料最该抄的写法。
3. ⭐⭐⭐ **第二值钱（`docs/private-mode.md` 的「What Private mode does not guarantee」）**：Private mode 用**读步骤代码文本**的方式做沙箱（只允许 `computer.app("Mail")`、禁全屏截图、禁 `eval/exec/getattr`、禁下划线名与 `gi_frame`/`f_globals`），然后**自己承认四条不保证**：① 绕过检查的代码仍可能触达别的应用（检查读的是文本，代码以 openSkydive 权限作为 Python 运行，Python 可能有别的路径）② 为共享应用保存的方法会执行没被检查的代码 ③ 共享应用展示的内容（含别处的截图、引用消息）都会发给模型 ④ Guide 模式的圆圈可能偏离目标。**主动承认绕过面 = 我们「Agent 不得绕过 refusal」这条内核下限最缺的公开反面教材**。
4. ⭐⭐ **加速的真相（与公众号口径有出入）**：仓库实测 —— 网格点击（16×16、60 秒、每轮 100% 命中）**macOS v1 = 15/15/11，v2+本地模型 = 140/138/139；Linux v1 = 12/11/13，v2+本地 = 199/201/221；Windows v1 = 16（仅 1 轮），v2+本地 = 139/138/139（装了 PyTorch 的安装包 146/149）**；云请求数 **18–27 → 2–6 次/轮**，云成本 **$0.056–0.079 → $0.0045–0.022/轮**。⭐⭐ **但 Windows 未装本地模型（无 PyTorch）的 v2 = 17 次 / 2.8 s / $0.107 ≈ v1** → **加速来自本地模型（GUI-Actor-2B），不是 v2 本身**。⭐⭐ **而且仓库明写：qa/demo 的每一次运行（macOS/Windows/Linux）云模型都没调用过 `locate`/`watch_and_click`** → **本地模型目前只对重复点击有效，日常任务用不上**。
5. ⭐⭐ **基准披露模板（可直接抄）**：每个数字绑 commit + 机器 + 模型；**「三次以内的格子是方向不是测量」**；主动列出**被剔除的跑分与原因**（macOS 一次 v1 跑到 91 次/分，因云模型自己写了逐像素循环且每次点击无检查，被 #139 封堵后剔除；Linux 两次 v2 只跑 2 次/分因云模型给错区域，未列入表；Windows 若干 v2 因帧太旧在 55–57 s 以 `too_slow` 结束）；**Windows v1 成本是按请求数估算的（运行日志被覆盖）**；**测试关闭了 prompt 缓存，真实使用 v1 成本约为表中 1/3**；**原始结果与录像不入库**（数字不可第三方复核）。⭐ 这套「主动披露不利数字」在我们最近的样本里**仅次于 Vork 的诚实披露规范**。
6. ⭐⭐ **跨语言协议契约**：**TypeScript / Rust / Python 三栈的测试共用同一份契约 `protocol/fixtures.jsonl`** —— Overlay(TS) ⇄ Rust core(Tauri 2) ⇄ Python bridge（一行一个 JSON）⇄ openJiuwen agent；MCP 客户端走 **127.0.0.1 socket**。→ 我们做「多语言执行器 + 一套契约」时的**现成模板**。
7. ⭐⭐ **run log 的元数据纪律**（与 Pi Durable 的「遥测只放 ID」同族）：每次运行一个 JSONL，**保留 7 天（至多 2000 个）**，只存**时间、步骤类型、模型 id、token 数、generation id** —— **不存任务、不存窗口标题、不存控件树、不存代码；键入文本只存长度**。
8. ⭐ **验收型命令 `--doctor --json`**：一行一项 `ok`/`missing`/`warn` + 编号修复清单；检查 macOS 辅助功能与屏幕录制（分开两项）、Linux 桌面会话（X11/Wayland）、模型、密钥是否在钥匙串或环境变量、agent runtime 能否加载；**只打印密钥的名字与位置，绝不打印密钥**；可选项只报 ok/warn 且**不影响退出码**；`--json` 输出 `{"healthy":false,"checks":[{"name":"model_key","status":"missing","text":"…","fix":"…"}]}` 且 **name 稳定可脚本匹配**；`--ping` 才发一次真实模型请求。→ 与 `pi-roam plugin check` 同构的**「机器可读 + 稳定字段名 + 退出码即结论」**范式。
9. ⭐ **四种模式**（公众号只写了三种，漏了 **Background**）：Act / Background（后台操作，不抢前台）/ Dry run（演练，只展示步骤不执行）/ Guide（指导，人自己做）。快捷键 macOS `⌥Space`、Windows `Alt+Space`、Linux `Ctrl+Shift+Space`（公众号把 Windows 也写成 Ctrl+Shift+Space，与仓库不一致）；**Esc Esc 一秒内两连按 = 中止**。
10. ⚠️🔴 **一条金融/政务必须写进安全评审的红线**：README 明写 —— **「Text the agent types is kept on your computer in plain text, passwords included.」** 键入文本（含密码）以**明文**写进用户目录 `.computer-use/logs`，**没有开关可关**，文件留到你手动删除。另：**MCP 智能体默认关闭**，但开启后它们会拿到步骤标题、问题与结果，**可能包含你屏幕上的东西**，且这些会流向它自己的模型供应商。

---

## 1. 事实卡（2026-12-23 实测）

### 1.1 openSkydive（桌面壳 · ThinkFlowLab）

| 项 | 值 |
|---|---|
| 仓库 | `github.com/ThinkFlowLab/openSkydive` —— **Apache-2.0**（GitHub API spdx=Apache-2.0，根 LICENSE 11,358 B）/ **★257** / fork **57** / **43 open issues** / 建仓 **2026-12-15**（8 天）/ 最后推送 **2026-12-23** |
| 主体 | **ThinkFlowLab**（组织建于 2026-09-20，自述「Open-source tools for building, using and evaluating AI agents」，站点 thinkflowlab.ai） |
| 技术栈 | **Rust/Tauri 2 核心 + TypeScript Overlay + Python bridge + uv/Python 3.12 agent**；Node.js 22.12+（22.x）；从源码跑需 Git / uv / Rust / Node |
| 平台 | macOS 14+（Apple silicon）、Windows x64、Linux x64（**必须 X11**；Wayland 下只能读 app，**不能截图、点击、输入**） |
| 安装 | DMG / setup.exe / .deb；**发布页带 `SHA256SUMS`**，文档给了 `shasum -a 256 -c` / `Get-FileHash` / `sha256sum -c` 三条校验命令 |
| 源码规模 | README 34KB + README.zh-CN 37KB + `docs/`（20 篇）+ `protocol/fixtures.jsonl` + `bridge/` + `qa/`（含 live / local-model / demo / replay 四套基准）+ `tests/` + CITATION.cff + SECURITY.md + AGENTS.md + CONTRIBUTING.md |
| 模型 | OpenRouter / Anthropic / OpenAI / Google / DeepSeek / **Ollama / LM Studio / 任意 OpenAI 兼容端点**；**无账号、无周时长上限**，只付模型供应商的钱 |
| 论文 | arXiv:2611.36988《Towards Hyper Agents for Long-Horizon Computer Use: Harness Mechanisms in openJiuwen》（v1 2026-11-27，Yu et al.，含 Lan Hu / Zhangchun Zhao / Xuefeng Jin 等华为诺亚方舟背景作者） |

### 1.2 openJiuwen computer-use（内核）

| 项 | 值 |
|---|---|
| 仓库 | `github.com/openJiuwen-ai/computer-use`（同时挂在华为 **gitcode.com/openJiuwen/computer-use**）/ **Apache-2.0** / ★124 / fork 10 / **49 open issues** / 建仓 2026-10-29 / 语言 Python（`computer_use_engine/`）/ 发行版 `openjiuwen-computeruse` 0.0.1，requires-python ≥3.11 |
| 定位 | openJiuwen 的跨平台桌面伴侣：**Read**（取 app 的无障碍树与截图）· **Act**（`Computer → App → Element` 点按/输入/滚动/拖拽；macOS 与 Windows 优先后台或定向输入以减少抢前台）· **Check**（保留 action receipt，再读一次界面） |
| 三种接入 | **MCP**（`computer-use-mcp`，需 `PYTHONSAFEPATH=1`）/ **Python SDK** / **DeepAgent**（openJiuwen 自己的 Agent 框架） |
| 生态 | openJiuwen 组织共 30+ 仓库，**几乎全 Apache-2.0**：jiuwenswarm ★7,107、agent-core ★861、agent-security ★449、agent-memory ★320、agent-studio ★290、DataSwarm ★239、agent-protocol ★206、agent-infer ★207（vLLM）、agent-dx ★145（Rust 分布式执行）、**agentos-enterprise ★366**、co-rsi ★93（递归自我改进）、FAST-Evolve ★136、model-router ★105 等 → **「Agent 操作系统 / 运行时 / 协议 / 记忆 / 安全 / 平台」全套都有**，对我们做竞品图谱很有用 |
| 生态关系 | openJiuwen 与**华为云 MaaS 兼容**（jiuwenswarm README 明写），主仓挂在华为 GitCode → **华为系开源 Agent 平台**（官方 README 未自称「华为出品」，对外措辞要谨慎） |
| 另一组成绩 | **OS-Omni v1**（300 任务：6 平台各 48 + 12 个跨设备流程）：Jiuwen CUA + DeepSeek v4.1 Flash 1017 → Windows **83.3%**、Linux **87.5%**、macOS **64.6%**、Web **81.3%**（iOS/Android/跨设备 Coming Soon）；人类参考均值 77.3%；同模型 Claude Opus 5.5 均值 68.5%、GPT-6-Astra 66.1%、Gemini 4 58.6%、DeepSeek V4.1 Flash 30.4%。另有 macOS 专项：**Jiuwen CUA + Qwen4-35B-A3B 经 RSI 优化 32/48（66.67%）** |
| ⭐ 责任条款 | README 末尾：**「This product serves solely as a workflow orchestration tool and does not embed any AI model capabilities. When users integrate AI models for specific business scenarios, they shall bear full responsibility for compliance obligations under the EU AI Act and other relevant regulatory frameworks.」** → **「我们只是编排工具，模型合规责任在集成方」的成文范式**，德勤欧洲交付可直接引用 |

### 1.3 论文：三个 harness 机制（⭐ 本篇理论核心）

> arXiv:2611.36988 摘要要点：桌面 Agent 单个任务常要几十步、跨多个应用，于是反复出现三类问题 —— **状态与上下文漂移**（截图挤掉指令，进度根本没出现在屏幕上）、**知识鸿沟**（Agent 对已装软件、命名资源、任务到底能不能做，认知就是错的）、**错误累积**（GUI 结果只能部分观测，一个没接住的错误会成为后续每一步的初始状态）。提出的机制围绕**同一个固定通用模型**，**不训练、主循环不加额外模型调用**：

| 机制 | 做什么 | 对德勤的意义 |
|---|---|---|
| **State and Context Management** | 把任务级事实放在**固定位置**；限制视野里的截图；并**替模型盯住它看不见的三样东西：预算、未保存的工作、重复的失败** | ⭐「Agent 看不见的东西要由 Harness 替它记」= 我们的「缺口显式化」内核下限 |
| **Probing Before Acting** | 首次动作前先做**只读探测**，把任务与这台机器对一遍；**只有在有证据时才把任务判为不可行** | ⭐⭐「无证据不判死」= 「模型自述不算证据」的公开样本 |
| **Verifying After Acting** | **每个桌面动作都要报告它实际做了什么**，带明确标记，并**重新抓一次该窗口** | ⭐⭐「工具成功 ≠ 任务完成」的公开样本（上游 README 原话：**"Input being dispatched and a task being complete are different things."**） |

**成绩**：OSWorld-Verified **93.5%**，**比最强榜首高 3.3 个百分点**、**比 Anthropic 同模型自家 Agent 高 10.1 个百分点**；**去掉任一机制都会降低准确率或抬高成本**（有消融）。
**分项**（公众号图 5，数据出自论文表 2）：全部任务（361 项）**93.5%**；跨应用（93 项）**89.5%**；电子表格（47 项）**97.9%**；电子邮件（15 项）**93.3%**；每项任务最多 100 次 GUI 操作。

---

## 2. ⚠️ 命名地雷：三个「Skydive」不是一回事

| 名字 | 是什么 | 许可 | 关键事实 |
|---|---|---|---|
| **OpenAI Skydive** | OpenAI 官方闭源桌面 Agent（ChatGPT 桌面版 Mac 内） | 闭源 | 仅 macOS 26+；需 **ChatGPT Pro**（EEA/UK/瑞士除外）或 Business Premium，**不含在 Plus**；只能用自己的模型；语音模式给模型**屏幕实时视频 + 麦克风音频**；只在发送消息或分享敏感信息前问 |
| **Freefall** | 法国开发者 Walid Boulanouar 的开源复刻（抓包 + 让它自己驱动模型写代码，30 分钟出雏形，1 天多 7500+ 星） | 见仓库 | 仅 Mac 版，Windows 在做；默认后台静默操作不抢鼠标；危险命令拦截、付款输密码前必须确认、Esc Esc 停 |
| **openSkydive**（本文主角） | ThinkFlowLab 发布的开源桌面 Agent，内核用 openJiuwen computer-use | **Apache-2.0** | macOS/Win/Linux；任意模型；四模式；MCP 服务端 |

⚠️ **GitHub 上搜 "openskydive" 有 80 个仓库**：除 ThinkFlowLab 官方（★257）外，还有 `Mars-CRM-Agent/OpenSkydive` ★293 MIT、`nafisfaysal/OpenSkydive` ★190 MIT、`UllrAI/OpenSkydive` ★67 Apache-2.0、`aninstein/openskydive` ★56 **GPL-3.0**、`wr-web/openskydive` ★43、`approximatelabs/OpenSkydive` ★13 + `OpenSkydive.ai`（CUA 生态目录站，自称 50+ 项目、同 GPU 基准）、`Heman10x-NGU/skydrift-openskydive` ★20 等。→ **汇报时必须写全名 + 仓库全路径 + 许可证**，否则一定指错对象。

---

## 3. 架构：四层 + 一份契约

```
用户(语音/文字) ─┐
                 ├→ Overlay(TS) ⇄ Rust core(Tauri 2) ⇄ Python bridge ⇄ openJiuwen computer-use agent(DeepAgent) ⇄ 模型 ⇄ 目标应用
其他智能体(MCP) ─┘        ↑                          （一行一个 JSON 双向）        ↑
                   127.0.0.1 socket
```

- **Overlay(TS)**：悬浮条 / 面板；发 `start` `stop` `pause` `answer`，收 `step` `confirm` `done` `failed`。
- **Rust core(Tauri 2)**：起 bridge、注册全局快捷键、从**钥匙串**读密钥。
- **Python bridge**：与 agent 通信；环境里可放 `keys`（run_plan 回给模型的答案里**密钥被替换掉**）。
- **agent**：`openSkydive` 自己的 **v2（jiuwen agent）**，基于 openJiuwen 的 `DeepAgent` + computer-use 的原生驱动；**读每个 app 的无障碍树 + 截图，再通过驱动点按输入**。旧的 v1（classic，openJiuwen `ComputerUseAgent`）仍在，用 `OPENSKYDIVE_AGENT=classic` 切；**写错变量名不会跑错 agent**——每个任务立刻失败并指名变量与可选值。
- ⭐⭐ **契约共用**：`protocol/fixtures.jsonl` 是**同一份契约**，**TypeScript、Rust、Python 三栈的测试都验它**。
- **四种模式**：Act / **Background**（后台，不抢前台）/ Dry run（演练，展示步骤不执行）/ Guide（指导，人自己做）。另有「每步都问」的硬保证开关（*Ask before every click or keystroke*）。

---

## 4. v2 agent：`run_plan` 与长上下文纪律

### 4.1 两个工具

- **`computer_use`**：对驱动跑几行 Python（读 app 的树或图片、点按、输入、按键）。
- ⭐ **`run_plan`**：**一次模型调用在一个 app 里跑多步**（点按、输入、按键、滚动、等待），每步可带一个 **check**（例如「之后树里必须出现某段文本」）。**计划在第一个 check 失败处停下**；遇对话框/面板弹出、你暂停/停止/改指令，也停。**被判定为 risky 的步骤（gate 会问的、未知是否无害的快捷键、它读不到的按键、往当前焦点里乱打字）会先问你**。Dry run 与 Guide 模式下逐步展示、一步都不执行。
- 装了本地模型再多两个：`locate`、`watch_and_click`。

### 4.2 中途改指令

在面板里打字或说「不是 30，改成 20」→ **在 agent 下一次模型调用时被读到**，同一次运行内生效：当前步先结束（**发送输入的步最多 15 秒**），模型原本排在后面的步骤不再执行，计划在下一步停下。经典 agent（v1）做不到，会明说并让你重开。

### 4.3 长上下文的纪律（⭐ 对德勤最实用）

- 在 qa/demo 的 **139 次运行（Haiku 5.5）**里，**每次模型调用约增长 2,400 tokens（中位，最大 5,400）**；一条指令**最多 40 次模型调用** → **一条指令约 110,000–230,000 tokens**。这在 Haiku 5.5 / Sonnet 5.5 的 100 万窗口内，但**约 128k 窗口的模型会撞顶**。
- 模型以「太长」拒答时：先**缩短模型已读过的窗口文本与截图**再重试，再拒则继续缩短；**模型还没读到的结果最后才剪**；**每个 plan 步骤做过什么要保留**。⭐ **被拒的那次调用没有产生任何桌面动作，所以不会重复动作**。没东西可剪时任务失败，应用提示「开新任务或换大窗口模型」。
- ⚠️ **缩短会丢掉该次调用的 prompt cache**，而且**agent 不做摘要** → 模型可能需要重读一个窗口。
- ⚠️ **本地模型服务器若无错误地截断长对话，不会触发这套重试** → 给本地服务器配够上下文长度。**被当成限流、密钥错误或额度错误发来的拒绝也同样处理**。

### 4.4 截图与 HTTP 413

- 两个 agent 都**一直保留截图直到端点返回 HTTP 413**；一旦编码后的工具截图**超过 768 KiB**，该次与之后的截图转 **JPEG**（保持像素尺寸，可能损失细节）。**追加新屏幕不会改变早先的图片**（保住 prompt caching）。原始工具结果保持不变。
- 若端点**在任何输出之前**就返回 413：只保留最新一张截图，**目标压到 192 KiB**，**重试一次模型调用**；**桌面动作只执行一次**，后续请求用小图格式。
- ⚠️ 这些目标**只管截图**；详细截图、工具描述或长文本仍可能超限。

---

## 5. ⭐⭐ 加速的真相：公众号口径 vs 仓库口径

**网格点击测试**（16×16 网格、640 px、seed 1、60 秒、**每轮 100% 命中、0 次误点**、云模型 Claude Haiku 5.5 via OpenRouter）：

| 路径 | 平台 | v1（classic） | v2 + 本地模型 | 云请求/轮 | 反应中位 | 云成本/轮 |
|---|---|---|---|---|---|---|
| **通过 app**（用户真实路径） | macOS | 15, 15, 11 | **140, 138, 139** | 19–26 → **2–3** | 3.6–4.9 s → **417–418 ms** | $0.059–0.075 → **$0.0045–0.0070** |
| | Linux | 12, 11, 13 | **199, 201, 221** | 18–17 → **6–5** | 4.3–4.4 s → **144–161 ms** | $0.056–0.058 → **$0.013–0.016** |
| | Windows | 16（仅 1 轮） | **139, 138, 139**（装 PyTorch 的安装包 146, 149） | 20 → **6, 8, 5** | 未记录 → **314 ms** | ~$0.05（**估算**）→ **$0.012–0.022** |
| | Windows（**无本地模型**，未装 PyTorch） | — | **17（仅 1 轮）** | 25 | 2.8 s | **$0.107** |
| **script-driven**（无云模型、无 app 规划 = 本地环天花板） | macOS | — | **142** / **405.1 ms**（`8f06ce1`，2026-12-17，144 次点击中 0 次超 300 ms） | 0 | — | — |
| | Linux | — | 217–223（seed 28） | 0 | — | — |
| | Windows | — | 129, 131, 129（其中一轮 56.7 s 以 `too_slow` 结束） | 0 | 438–440 ms | — |

**ⓘ 逐点解读（这几条公众号没说清）**

1. ⭐⭐ **「10 倍以上」的前提是本地模型在位**。**Windows 未装 PyTorch（= 没有本地模型）时，v2 只有 17 次/分、2.8 s、$0.107 ≈ v1**。→ **加速来自 GUI grounding 小模型，不来自 v2 架构**。这对客户方案的含义：**不配本地模型就买不到加速**。
2. ⭐⭐ **本地模型在日常任务里根本没被调用**：仓库明写「在 qa/demo 的每一次运行里（macOS、Windows、Linux），**云模型从未调用 `locate` 或 `watch_and_click`**，工作全靠截图 + 控件树完成，所以加载本地模型没有改变这些任务；让日常任务用它是后续版本的事」→ **公众号「由本地模型驱动」的印象被夸大**。
3. ⭐ **公众号的「默认配置 23 次」在仓库 benchmarks 里找不到对应值**；仓库 macOS 通过 app 的 v1 是 15/15/11，而 **142 / 405.1 ms 恰好是 script-driven 的 macOS 值**（commit `8f06ce1`）→ **公众号把「天花板口径」与「默认配置口径」并列展示**。**引用一律用仓库口径**。
4. ⭐ **本地模型 = `microsoft/GUI-Actor-2B-Qwen2-VL`**（基于 Qwen2-VL-2B-Instruct，Apache-2.0），**权重 MIT ✅**（代码改自 GUI-Actor，MIT）→ **可进客户私有化交付物**；约 **4.5 GB** 文件、加载后约 **5 GB** 内存、**每次调用约 1 秒**；**逐文件校验 SHA-256 并锁 revision**；**不随安装包分发，bridge 永不自动下载**；macOS 用 MLX（`bridge[local-mlx]`），Linux/Windows 用 PyTorch+CUDA（`bridge[local-torch]`，约 780 MB）。
5. **每次命中的云成本**：macOS v2+本地 ≈ **$0.00003**，v1 ≈ **$0.0045**。
6. **日常任务成功率：v2 总体与 v1 相当**（原文："v2 succeeded about as often in total, with fewer model calls"，macOS 23/27 vs 24/27、25/27 vs 24/27）→ **v2 的收益是「更快 + 调用更少」，不是「更准」**。

---

## 6. ⭐⭐ 两处诚实披露典范（德勤材料最该抄的部分）

### 6.1 `watch_and_click` 的 **Guaranteed / Best effort** 二分

> **Guaranteed（无论模型怎么回答，因为 bridge 自己逐次检查）**：每次点击都落在**你同意的控件或区域**内、并且在**那个窗口**里；**每次启动都会问你**（即便确认已关闭，area 模式也会把该区域的画面给你看并问）；area 模式下**在 overlay 让开并按住 Esc 之前不会点**，**你的输入开始后最多再发一次点击**（文档列了例外）。
> **Best effort（尽力而为）**：**它点到的是不是你想的东西**。
> **已知限制**：指针容差（pointer tolerance）**尚未在真实桌面上测量过**；Windows 上**只有 area 模式跑过，且只在一台机器上**。

补充：**control 模式**每次点击前核对控件是否还是同一个（位置、文本、旁边的文本、窗口文本、外观），**任一项变化就停**；**area 模式**默认 30 秒 / 600 次点击，上限 120 秒 / 1000 次；两者都在别的 app 抢到前台、你暂停/停止/改指令时停。停止方式：area 模式按**一次** Esc 或动鼠标；control 模式 Esc Esc / Stop / 用鼠标键盘。

### 6.2 Private mode 的「**不保证什么**」四条

1. ⚠️ **为绕过检查而写的代码，仍可能触达别的 app**：检查读的是**代码文本**；代码随后以 openSkydive 的权限作为 Python 运行，而 **openJiuwen 没有把它限制在某一个 app 的设置**；检查只挡了列出的那些路径，**Python 可能有别的路径**。
2. ⚠️ **为共享 app 保存的方法会执行检查没读过的代码**：openJiuwen 能把为某 app 保存的方法（例如早前任务留下的）加到 `computer.app("Mail")` 上；那些方法**作用于共享 app，但代码未被检查**（此点来自读 openJiuwen 源码）。
3. ⚠️ **共享 app 显示的内容都会发给模型**，包括它展示的别的东西（**粘贴的截图、被引用的消息**）。
4. ⚠️ **Guide 模式的圆圈可能偏离目标**：Guide 用全屏坐标画圈，而 Private mode 拒绝全屏截图。

> 这份清单是**我们「Agent 不得绕过 refusal」这条内核下限最难得的公开反面教材**：**代码级静态检查 ≠ 沙箱**，而且项目方自己承认了。这条可以直接做成德勤交付材料里「为什么我们不采用纯文本级门控」的论据。

### 6.3 其余诚实点（逐条抄）

- **「asks first」到底有多可靠**：「openSkydive **只根据 agent 描述该步骤用的措辞**判断它是否危险。这能抓住大多数危险步骤，也会漏掉一些。」→ **风险判定依赖模型自述**（与我们的红线同族）。硬保证是开启 *Ask before every click or keystroke*：**每一个会改变东西的步骤都等你**。
- **基准披露**：「三次以内的格子是方向，不是测量」；列出被剔除的跑分与原因（macOS 一次 v1 跑到 91 次/分——因云模型自己写了逐像素循环、每次点击无检查，#139 已封堵该类循环，故不计入；Linux 两次 v2 只跑到 2 次/分——云模型给了错误的区域或窗口，**未列入表**；Windows 若干 v2 因最新帧太旧在 55–57 s 以 `too_slow` 结束）；**Windows v1 成本是按请求数估算的，因为运行日志被覆盖**；**测试里 prompt 缓存是关的**（测试把 provider 设为 `custom` 走本地代理，缓存标记只加给 openrouter）→ **正常使用下 v1 成本约为表中 1/3**；**原始结果与录像不入库**。
- **指针叠层会显著拖慢点击**：开着指针叠层时，某次运行 105 次点击里有 **43 次超过 300 ms**，关掉则是 0 → **测量方法本身会污染测量结果**（值得抄进我们的基准纪律）。
- **私模版的抓取方式是按窗口的**（macOS ScreenCaptureKit / Windows.Graphics.Capture 或 PrintWindow / X11 XComposite），但仓库注明**「读自 openJiuwen 源码，未在每个系统上实测」**。
- **Linux**：Wayland 下 agent 能读 app，但**不能截图、点击、输入**。

---

## 7. 数据边界与安全：README 的「What leaves your computer」

| 去向 | 发了什么 |
|---|---|
| **你的模型供应商** | 你的任务 + **agent 所操作 app 的截图与无障碍文本**；用 Ollama / LM Studio 则留在本机；**在设置里选 Streaming 时 Google 拿到这些** |
| **语音** | macOS 在你的 Mac 上转成文字；**Windows 的语音识别可能把音频发给微软** |
| **Cloud voice（Gemini）** | 打开悬浮条即启动（需自己给 Gemini key 并下载语音模型）；按所选供应商发送语音：Google / OpenAI / OpenRouter（会转给 OpenAI）/ **阿里云**；**Google 还会拿到任务结果与审批问题用于朗读**；⚠️ 开启「Start while I am still speaking」（默认关）后，**说话时你的模型供应商也会拿到你的话 —— 包括你说给别人听的话**；只有你打开该开关，屏幕画面才会随语音发出 |
| **通过 MCP 接入的其他智能体** | **默认关闭**；开启后它们拿到**步骤标题、问题与结果**，**可能包含你屏幕上的东西**；驱动方还会拿到它自己步骤返回的截图与文本；**这些也会流向它自己的模型供应商** |
| **GitHub** | 启动时一次 + 每天一次，查更新（可关） |
| **你的密钥** | 只发给对应的供应商 |

🔴 **本地留存（金融/政务必读）**：
> **「Text the agent types is kept on your computer in plain text, passwords included.」** 键入文本以**明文**写在用户目录 `.computer-use/logs`，**Private mode 也一样**；日志还保留**每一步的代码**以及 agent 从你窗口里读到的**标题与文本**。**openSkydive 没有关闭它的设置，文件会一直留到你手动删除。**
> （对照：openSkydive 自己的 run log 是干净的 —— 只存时间、步骤类型、模型 id、token 数、generation id，**不存任务/窗口标题/控件树/代码，键入文本只存长度**，保留 **7 天 / 至多 2000 个**。**两个日志一个干净一个脏，差距就在「有没有先想清楚日志给谁看」。**）

---

## 8. 验收型命令与契约

### 8.1 `--doctor`（一行一项 + 稳定字段名）

- 文本形态：每项一行，标 `ok` / `missing` / `warn`，后附**编号修复清单**；检查 macOS 辅助功能与屏幕录制（**分开两项**）、Linux 桌面会话（X11 或 Wayland）、设置里选的模型、该模型密钥是否在钥匙串或环境变量里、agent runtime 能否加载。**打印密钥的名字与它被找到的位置，绝不打印密钥本身**。
- **一切齐备 exit 0，否则 exit 1**；**可选项（本地模型）只报 ok/warn、永不影响退出码**；`ok` 只代表 agent「提供」该工具，模型在首次使用时才加载 → 下载坏了或内存不够只会在那时暴露。
- JSON 形态：`{"healthy":false,"checks":[{"name":"model_key","status":"missing","text":"…","fix":"…"}]}`，**name 稳定可脚本匹配**：`accessibility_permission` / `screen_recording_permission`（无法检查时为 `permissions`）/ `desktop_session`（Linux）/ `model` / `model_key` / `agent_runtime` / `local_model` / 加 `--ping` 时多 `model_reply`。
- `--ping` 才会**真的发一次模型请求**（花用户的钱，所以只在显式要求时发）；`--doctor --ping --json` 可组合。

### 8.2 契约与基准的工程化

- **三栈共用契约** `protocol/fixtures.jsonl`（TS / Rust / Python）。
- **基准目录即产品的一部分**：`qa/live/click_bench/`、`qa/local-model/`、`qa/live/`（含 spoken.py）、`qa/demo/`、`qa/replay/`；每个都有 `--dry-run` 或自检（**不碰桌面**）。
- **运行画像**：每次运行写一份 `.profile.svg`，分四条泳道 —— **人等的**、**他说的话（语音时）**、**脑（模型调用）**、**手（工具调用）**；「听到」= 从说完到首次模型调用的时间，「步间」= 模型与工具都没跑的时间。
- **其他 agent 接入**：`pi`…（openSkydive 侧）MCP 服务端让 Claude Code / Codex / Cursor 驱动桌面任务，**任务会显示在悬浮条上**（可被 Esc Esc 中止）。

---

## 9. 德勤落点（10 条）

> 框架口径提醒：**Hermes v0.14 仍是德勤唯一 Agent 框架（2026-06-29 决策不变）**。本篇属**执行器 / 桌面自动化**线，不参与框架选型。

**C1 · 把「保证 / 尽力」写进交付物，而不是写进 FAQ**
`watch_and_click` 的 Guaranteed / Best effort 二分 + 已知限制清单 → **德勤交付材料的每一项能力都必须标成这三栏：能保证什么 / 尽力到什么程度 / 已知限制**。这直接回应客户评审最常问的那句「**它保证不会点错吗**」。

**C2 · 危险判定不能只信模型自述**
「asks first 只看 agent 怎么描述这一步，会漏」→ 我们的安全门控**不能建立在模型的措辞上**；要么按**动作类型**（发/付/删）硬编码门禁，要么按 *Ask before every click or keystroke* 那种**逐动作确认**的保守档。

**C3 · 门控必须承认自己的绕过面**
Private mode 的四条「不保证」→ 我们的**门控组件必须自带「绕过面清单」**：代码级检查不是沙箱、保存的方法不带检查、界面显示的外部内容会外泄、指引类交互会偏位。**写出这四条，比声称「已沙箱」更可信**。

**C4 · 诚实基准披露模板（可直接抄成对外材料规范）**
每个数字绑 commit + 机器 + 模型 + 运行次数；**「三次以内是方向不是测量」**；**主动列出被剔除的跑分与原因**；**估算值必须标注是估算**（Windows v1 成本）；**缓存开关必须写明**（测试关缓存 → 真实成本约 1/3）；**原始结果不入库要写明**（数字不可第三方复核）；**测量方法会污染测量结果也要写**（指针叠层 105 次点击里 43 次 >300 ms）。

**C5 · 「加速来自小模型，不来自架构」必须写进选型**
Windows 无本地模型时 v2 ≈ v1；日常任务里本地模型根本没被调用 → **不要把「架构升级」当成「性能升级」**；客户方案里要单列一行「本地 grounding 模型（MIT，4.5 GB，约 5 GB 内存，约 1 s/次）」作为独立可选项与成本项。

**C6 · 一次模型调用跑多步 + 每步带 check**
`run_plan` 的形态：**计划里每步可带 check，第一个 check 失败即停**，遇对话框也停 → **这是我们「可证伪验收」在桌面域的同构物**：每步都有可自动判定的后置条件，失败点可归因到具体一步。

**C7 · 动作前只读探测 + 无证据不判死**
论文的 **Probing Before Acting**（先只读探测，只在有证据时判不可行）+ **Verifying After Acting**（每个动作报告实际做了什么 + 重新抓窗）→ **我们内核下限的「模型自述不算证据」在桌面域有现成论文级样本**，可引为第三方佐证。

**C8 · Harness 要替模型盯住它看不见的东西**
State and Context Management 的三样：**预算、未保存的工作、重复的失败** → 我们的调度内核也该显式跟踪这三样，而不是指望模型记得。

**C9 · 日志两种都要有，但必须分权**
**run log（只放元数据，7 天/2000 条，键入文本只存长度）= 可入客户审计**；**`.computer-use/logs`（明文键入内容含密码、每一步代码、读到的窗口文本）= 必须能关且默认不落**。→ **我们的执行器契约必须写明「日志分两层：审计层与调试层，调试层默认关或加密且有保留期」**。这是本次最硬的一条客户红线。

**C10 · 三栈共用一份契约 + 稳定字段名的验收命令**
`protocol/fixtures.jsonl` + `--doctor --json`（稳定 name / status / text / fix / 退出码）→ 我们做「多语言执行器 + 统一验收」时的现成模板。

---

## 10. ⚠️ 红线（写进客户材料）

1. 🔴 **明文密码落盘且无法关闭**：键入文本（含密码）明文写 `.computer-use/logs`，连 Private mode 也一样，**没有开关**，文件留到你手动删除。**金融/政务场景必须先解决这一条**（外置剪贴板/输入代理，或改为「不记录键入内容」模式）。
2. 🔴 **危险判定基于模型自述**，会漏 → 硬保证只能靠「逐动作确认」档，成本换安全。
3. ⚠️ **Private mode 不是沙箱**：代码级文本检查 + 已知四条绕过面（第 6.2 节）。
4. ⚠️ **数据出境面较宽**：模型供应商（截图 + 无障碍文本）、Windows 语音（可能发给微软）、Cloud voice（Google / OpenAI / OpenRouter / **阿里云**，且 Google 会拿到任务结果与审批问题）、MCP 智能体（默认关，但会拿到可能含屏幕内容的结果）、GitHub 每日一次查更新。**政企必须逐条填数据流图**。
5. ⚠️ **Linux 必须 X11**（Wayland 只能读不能操作）；macOS 需辅助功能 + 屏幕录制两项权限；**Windows 客户端是主力平台但本机验证有限**。
6. ⚠️ **数字不可第三方复核**：原始结果与录像不入库；部分数字是估算；缓存开关与运行次数都在文档里说清了 → 引用时必须写「作者自测」。
7. ⚠️ **公众号口径与仓库口径有出入**（「默认配置 23 次」找不到对应值；142/405.1 ms 是 script-driven 天花板口径；漏了 Background 模式；Windows 快捷键写错）→ **对外材料一律用仓库口径**。
8. ⚠️ **生态还在早期**：openSkydive 8 天龄、43 个未收 issue；computer-use 49 个未收 issue；openJiuwen 30+ 仓库在 11 天内密集提交 → **引用锁 commit/tag**。
9. ⚠️ **许可干净但需逐条过 NOTICE**：openSkydive **Apache-2.0 ✅**、openJiuwen computer-use **Apache-2.0 ✅**、**GUI-Actor-2B 权重 MIT ✅**（基于 Qwen2-VL-2B-Instruct Apache-2.0，代码改自 GUI-Actor MIT）→ **本批最干净的桌面 Agent 样本**，可进闭源客户交付物；但 Tauri/React/esbuild 等第三方依赖仍须逐条过 NOTICE。
10. ⚠️ **别过度联想**：本篇属执行器/桌面自动化线，**不参与框架选型**（Hermes v0.14 决策不变）。另外 openJiuwen 的 **agentos-enterprise ★366 / agent-dx / agent-security / co-rsi** 等**另开一轮调研**，别和 openSkydive 混为一谈。

---

## 11. 待续

- [ ] **实机验证**（本机 Linux 需 X11）：装 openSkydive 跑 `--doctor --json`、网格点击基准、`qa/demo`；重点验「Private mode 的四条绕过面」在真实环境是否可复现。
- [ ] **读 `docs/privacy.md`（36 KB，全文）** 与 `docs/local-model.md`（GUI-Actor-2B 的已知限制、pointer tolerance 的实测方法）—— 这是两份对我们最关键的文档。
- [ ] **读 `docs/mcp.md`**：它作为 MCP server 的工具面与权限边界（我们要把桌面任务交给 coding agent 时用）。
- [ ] **另开一轮：openJiuwen 生态**（`agentos-enterprise` / `agent-dx` / `agent-security` / `agent-protocol` / `agent-memory` / `co-rsi` / `FAST-Evolve`）—— 与 **Mira**（闭源商业 Workspace）、**Pi Roam**（MIT 自托管）可并排成一张「Agent Workspace / 平台」竞品图谱。
- [ ] **与「零信任 Agent 平台架构」（vault 已有目录）对一遍**：Private mode 的代码级门控 + run log 分层 + 设备级策略，正好是那套架构里「执行器侧」的现实样本。
- [ ] **追 `docs/target-api.md` 式的大文档**：openSkydive 没有，但 openJiuwen `computer-use` 的 `computer_use_engine/__init__.pyi` 是完整 SDK 参照，值得抄它的 API 文档体例。

---

## 附：可直接引用的原话

> **"Input being dispatched and a task being complete are different things."** —— openJiuwen computer-use README

> **"Probing Before Acting checks the task against the machine in a read-only pass before the first action and ends a task as infeasible only with evidence."** —— arXiv:2611.36988 摘要

> **"Verifying After Acting makes every desktop action report what it actually did, with an explicit mark and a fresh capture of its window."** —— 同上

> **"openSkydive judges whether a step is risky only from the words the agent uses to describe it. This catches most risky steps and misses some."** —— docs/using.md

> **"Code written to get past the check could still reach another app."** —— docs/private-mode.md（它自己承认的第一条绕过面）

> **"Text the agent types is kept on your computer in plain text, passwords included."** —— README《What leaves your computer》

> **"A cell with three runs or fewer is a direction, not a measurement."** —— docs/benchmarks.md
