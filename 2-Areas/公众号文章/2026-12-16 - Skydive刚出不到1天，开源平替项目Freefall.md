---
title: "Skydive刚出不到1天，开源平替项目Freefall"
author: "AI方格式"
publish_date: "2026-12-16 20:35:03"
saved_date: "2026-12-17"
source: "wechat"
url: "https://mp.weixin.qq.com/s/YvXjdGjuKkH2mcth6UhcEw"
tags: [Agent, 桌面Agent, 开源项目, Skydive, Freefall, 安全门控]
article_type: "贴图号（正文为图片 + 短文本）"
---

> ⚠️ **抓取说明**：本文是微信**贴图号**（`appmsg_type=9`），正文主体为 5 张长图，文字量极少。
> 已按 context-recovery 记录的贴图号 SOP 处理：从 `window.cgiDataNew` → `picture_page_info_list` 抽出 `cdn_url` 逐张下载，
> 并对图内文字做了转录（下方「配图转录」为**图内英文原文**，非原文正文）。

# Skydive刚出不到1天，开源平替项目Freefall

![](images/2026-12-17_Freefall-Skydive平替_01.png)

## 公众号正文（原文文字，共 7 段 / 436 字）

OpenAI 刚发桌面 Agent Skydive，不到一天就被人复刻了。

这东西能盯着屏幕、听你说话，话没说完它就开始点鼠标敲键盘。问题是门槛挺高：最低每月 100 美元，还只能用 OpenAI 自家模型。

结果法国开发者 Walid Boulanouar 反手甩出个开源版 Freefall。他开着正版 Skydive 抓包，又让它自己驱动模型写代码，30 分钟就搞出了雏形。一天多 GitHub 就冲到 7500 多星。

Freefall 主打"你开口，它来点"。它支持几乎所有主流模型，本地部署的也能接。简单指令直接本地执行，复杂任务才交给大模型，而且流式输出——大模型刚写出第一行点击指令，鼠标就已经动了。

它还默认后台静默操作，不抢你的鼠标。遇到危险命令直接拦，付款输密码前必须等你确认，连按两下 Esc 就能停掉所有动作。目前只有 Mac 版，Windows 正在做。

Skydive 亲手造了自己的开源平替。现在闭源产品的窗口期，短得有点吓人了。

---

## 配图转录（图内英文原文）

### 图 2 · 作者推文（@WalidBou7 / @WalidBouD07，12月15日）

> I reverse-engineered OpenAI Skydive for OpenAI Skydive.
> 30 minutes later, I made an open-source alternative.
> Built with **Astra 6.3** and **Fable 5.2**
> Meet **Freefall**.
> It sees your screen and acts before you finish speaking.
> Any model works. Fully open-source.

- 底部 GitHub 链接被截断为 `github.com/walidboulanou…`（完整仓库地址本文未确认）
- 互动数：回复 14 / 转推 25 / 点赞 897

### 图 3 · 作者推文（附架构图）+ 图 5 · Freefall 官网「工作原理」

**How it works**
> Screen and voice stream in. Each command runs the moment its line is written.

| 模块 | 图内原文 |
|---|---|
| Screen stream | Changed frames only, downscaled and timestamped. |
| Voice | Partial transcripts, checked while you speak. |
| Planner model | Any model. One command per line. |
| Fast decision model | For me? Done? Risky? Stale? — `736 ms` vs five typed judgments / vs 2,819 ms to its first text |
| Safety gate | Rules, risk, and your yes before anything irreversible.（按钮：`Press Send`，倒计时 `in 3 s`） |
| Executor | Mouse and keyboard on your Mac. |
| You stay in charge | Press Esc twice and everything stops. Touch the mouse or keyboard and it pauses. |

规划器输出示例（命令 DSL）：

```text
✓ click 272 85
✓ type "Jevin"
✓ press return
✓ done "found J"
```

流程图链路：**Voice partial transcripts → Decision model（for me? done? risky?）→ Planner model（one command per line）→ Safety gate（rules, risk, confirmation）→ Executor（mouse and keyboard）→ Your Mac**；
Planner → Safety gate 边标注 `each line as it is written`；Executor → 屏幕流回边标注 `fresh frames back to the screen stream`（红色虚线反馈回路）；用户节点 `You. Esc twice, mouse or keyboard` 反向接入，标注 `stop or pause`。

### 图 4 · Freefall 官网 freefall.run 首屏 + 实机运行面板

- 站点导航：How it works / Use cases / Who it's for / Compare / FAQ / Install
- **Star | 7.8k**（官网实时值，文中正文写的是"一天多冲到 7500 多星"）
- 按钮：`Download for Mac`
- 标语：**Talk. It clicks.** — "The free, open-source AI agent for your Mac. Say it, and it clicks, types and scrolls for you."
- 实机演示：Safari 打开 mail.google.com / Gmail，右侧 Freefall 面板显示：`Ask Freefall to do something`、`Space`（Dry-run）、`Background`、`Drive`，状态 `Working`
- 面板底部逐条状态日志：`Heard "reply to Grace"`（0.9 s）→ `Opened the email` → `Clicked Reply` → `Typed the reply`
- 顶部状态条显示 `Screen — Anthropic`（当前视觉模型供应商）
- 面板旁注：**"Works inside the target app. Your pointer stays put."**（在目标应用内操作，你的指针不动）
- 状态：`Now` / `Reply to Grace` / 计时 `0:02` / `Stop`

---

## 事实核对与口径纪律

> 下表已于 **2026-12-17** 用 web 检索独立核实（见下方「独立核实」节），公众号口径与官方口径有出入的已标注。

| 项 | 值 | 来源 | 状态 |
|---|---|---|---|
| 项目主页 | `freefall.run` | 图 4 | ✅ |
| GitHub 仓库 | **`github.com/walidboulanouar/freefall`** | 独立核实（GitHub API / README） | ✅ **已确认**（图 2 的链接被截断） |
| 许可证 | **MIT** | 独立核实（仓库 LICENSE / README） | ✅ **可商用** |
| Star 数 | 正文"一天多 7500 多星"；官网截图"7.8k"；但**官方站自述"首日 1,200+ stars、190+ forks"** | 正文 + 图 4 + 官方站 | ⚠️ **数字打架**："一天多 7500 星"与官方"首日 1,200+"不符，**引用用官方口径 1,200+/首日**，别用 7500 |
| 开发者 | Walid Boulanouar（法国），账号 `@WalidBou7` | 正文 + 图 2 | ✅ |
| 复刻路径 | 开正版 Skydive 抓包 + 让 Skydive 自己驱动模型写代码，30 分钟出雏形 | 正文 + 官方站 | ✅ 官方站自述一致 |
| 平台 | macOS 14+ 且需 Apple silicon；**Windows / Linux 为 preview**（CI 有构建与测试，仍需真机验证） | 官方站 / Releases | ✅ 官方口径比公众号更细 |
| 支持模型 | OpenAI / Anthropic / Google Gemini / OpenRouter / **本地（Ollama、LM Studio）** | README / 官方站 | ✅（"Any model"） |
| 图 2 的模型名 | "Astra 6.3" / "Fable 5.2" | 图 2 OCR | ⚠️ **图内 OCR，可能误读**，官方只列上述 6 类，不以此二名为准 |
| Skydive | OpenAI 桌面 Agent，最低 100 美元/月、仅限 OpenAI 自家模型 | 正文 | ⚠️ 二手转述，**未独立核实**，须查 OpenAI 官方发布页 |
| MCP | 内置 **MCP server** | 官方站 | ✅（公众号正文未提，图 5 亦未提） |
| 签名 | macOS app **未做 Developer ID 签名 / 未公证**，首次打开需手动"仍要打开"；有一行安装器可跳过 | Releases | ✅（官方已知限制） |

## 独立核实（2026-12-17 web 检索）

- 仓库：`github.com/walidboulanouar/freefall`，**MIT**，v0.2.0（首版 v0.1.0 提交信息「open-source, model-agnostic voice and screen agent for macOS」）
- 安装（README）：`git clone https://github.com/walidboulanouar/freefall` → `python3 -m venv .venv` → `pip install -e ".[dev]"`；带麦克风加 `".[dev,voice]"`；需 macOS + Python 3.11+
- 官方站「Since launch（截至 2026-12-15）」：1,200+ stars / 190+ forks / 50+ PR / X 上发布贴 33 万+ 浏览；建于发布之夜约 30 分钟
- 官方站自述定位："**Talk, it clicks.**"，Mac 上运行，Windows 与 Linux preview
- 官方站明确的安全口径：**「enforces a confirmation before sending, deleting, buying or paying in code on your Mac」**（在你自己 Mac 的代码里强制确认，非靠模型自觉）
- 隐私口径：截图与音频可指向本地服务器（planner + decider 指向本地），用云厂商则数据出本机

## 对照：Skydive 与替代品（官方站对比表，2026-12-15）

| | Freefall | OpenAI Skydive | Opensky | Clicky | Claude Computer Use | Gemini Agent |
|---|---|---|---|---|---|---|
| 在你的应用里动作 | 是（点击/输入/滚动） | 是 | 是 | 否（只指不点） | 你自己搭 Agent | 云 VM 里的网页任务 |
| 开源 | 是（MIT） | 否 | 是（MIT） | 是（快照版） | 否 | 否 |
| 可换模型 | 是 | 否 | — | — | — | — |

## 值得记的三点（可复用设计）

1. **流式逐行执行**：规划模型**每写一行命令就立刻执行**（`each line as it is written`），而非等完整计划 → 延迟体感从"2,819 ms to its first text" 降到"736 ms" 量级；代价是必须配一个**快速决策模型**逐条判断"for me? done? risky? stale?"。
2. **安全门控（Safety gate）是独立于规划器的第三道关**：规则 + 风险 + 用户确认，**不可逆动作前必须有用户"yes"**，配 3 秒倒计时按钮（`Press Send / in 3 s`）；叠加"双击 Esc 立即停止"和"碰鼠标键盘即暂停"的双保险。
3. **后台静默操作**："Works inside the target app. Your pointer stays put." — 用独立光标/事件注入在目标应用内操作，不抢用户鼠标（与 Cua、ego lite 同一路思路）。
