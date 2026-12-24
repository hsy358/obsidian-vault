---
title: MiniSkydive（MiG-NJU）—— 开源全双工桌面 Agent（Fast/Deep 双模 × 端侧 ASR × Computer Memory × 自建 Skydive-Arena）与德勤落点
date: 2026-12-24
type: research-note
subject: github.com/MiG-NJU/MiniSkydive（Apache-2.0 ✅ / Python + SwiftUI / 2026-12-16 建仓 / ⭐1,078 fork 130 issue 35 / arXiv:2612.35593）
tags: [桌面Agent, 全双工, Full-Duplex, Skydive, MiG-NJU, 开源, 实时语音, ASR, VAD, Computer-Memory, 基准测试, 诚实报数, MCP, Skill, 上下文治理, 德勤项目]
related_notes:
  - ../公众号文章/2026-12-22 - AIGC开源推荐-又来一个开源的OpenAISkydive.md
  - 2026-12-23 - openSkydive（ThinkFlowLab × openJiuwen）- 开源桌面 Agent（Guaranteed/Best effort 二分 × 诚实基准披露 × 跨语言协议契约）与德勤落点.md
  - 2026-11-30 - Robot Harnesses 29 项盘点 - 具身智能 Harness 格局与德勤执行器抽象层借鉴.md
  - 2026-12-10 - Visualize - 3D/2D 原理可视化课件与德勤双盲独立审查 哈希锁验收范式.md
  - 2026-12-06 - Pascal Editor - AI 原生建筑设计软件与德勤执行器契约落点.md
---

# MiniSkydive 分析（2026-12-24）

> **一句话**：南京大学 MiG 组开源的 **MiniSkydive** —— **OpenAI Skydive（闭源）的开源复现/探索版**，把「**实时语音 + 屏幕流 + 全双工**」这套桌面 Agent 范式做成可下载的原生应用（macOS 优先），并配了一套**自己做的实时桌面基准 Skydive-Arena**。
> ⭐⭐⭐ **本篇最值钱的一条不是能力，是打脸**：MiniSkydive 团队用**同一个 DeepSeek-V4.1-Flash 骨干**复测全行业，测出 **openSkydive 在 OSWorld-Verified 上只有 14.2% SR** —— 而 openSkydive 自己的论文宣称 **93.5%**。**同一项目，自报与第三方复测差 79 个百分点。** 这是我们做对外材料时必须内化的引用纪律。
> ⚠️ **命名地雷更新**：Skydive 已确认**第四个**——OpenAI Skydive（闭源）/ openSkydive（ThinkFlowLab×openJiuwen）/ **MiniSkydive（MiG-NJU，本篇）** / Freefall（法国人）。

---

## 0. 事实核实（2026-12-24 抓取）

| 项 | 核实结果 |
|---|---|
| 仓库 | **`MiG-NJU/MiniSkydive`** ✅（南京大学 MiG 组；`MiniSkydive/miniskydive.github.io` 是站点仓） |
| 许可 | **Apache-2.0 ✅**（`LICENSE` 11,357 bytes，GitHub API `spdx_id = Apache-2.0`）→ **本批桌面 Agent 里许可最干净的一档，可进闭源交付物** |
| 热度 | ⭐ **1,078** / fork **130** / issue **35** / watcher 7 → ⚠️ **公众号截图（12-22）是 ⭐631 / fork 60 → 两天涨 +447 star** |
| 建仓 / 最后推送 | **2026-12-16**（8 天）/ 2026-12-24 |
| 语言 / 架构 | Python 主体 + **macOS 原生 SwiftUI 壳**（ScreenCaptureKit + Metal overlay）；Python 3.11+ |
| 论文 | **arXiv:2612.35593**《MiniSkydive: Exploring Open-Source Full-Duplex Agents for Real-Time Computer Use and Interaction》（Nie, Chang; Liu, Xiaoyu; Ji, Yuhao; Dong, Shaoqi; Du, Yuxuan; Fu, Chaoyou）；仓库另附 `MiniSkydive_Technical_Report.pdf`（5.1 MB） |
| 发行版 | v0.1.0（12-16）→ v0.1.1-preview（12-20）→ **v0.2.0（12-21）** → **v0.2.1-windows-preview（12-24，prerelease：Windows UI 改版 + 本地 API 安全修复）** |
| 安装包体积 | macOS dmg **281–324 MB** / Android apk **276 MB** / Windows exe **185 MB** / Linux .run **182 MB** → ⚠️ 偏大（端侧 ASR 模型 + 原生壳打包） |
| 平台 | **macOS 14+（最佳、完整原生）**；**Windows / Linux / Android = preview**（官方原话 "intended for hands-on trial"） |

---

## 1. 三个核心机制（与 openSkydive 同一命题，但解法不同）

### 1.1 ⭐⭐ Fast Action / Deep Planning 双模 + 共享上下文

- **FAST 模式**：不做思考延迟，立即执行 GUI 动作 + 语音回复（click / type / draw）。
- **THINK 模式**：**检查任务是否真的完成** + **召回历史画面** + **跑 shell 工具**，同时新帧在后台继续录制。
- 两者**共享同一上下文**；`config.toml` 里：`max_steps_per_task = 36`、**`fast_burst_max_steps = 12`**、**`reflect_mode = "always"`**（每个真实用户任务都用慢模型复核一次；另有 `"smart"` 档）、`coord_space = "pixel"`、`dry_run`、`post_action_settle_ms = 180`、`post_action_fresh_timeout_ms = 400`、`auto_capture_screen = true`。

### 1.2 ⭐⭐ 端侧语音栈（政务/金融可离线）

- **VAD**：**Silero ONNX 本地 CPU**（无需 GPU），`sample_rate 16000` / `frame_ms 30` / `speech_dbfs -50` / `start_ms 90` / `hangover_ms 300` / `streaming_partial` / `partial_min_ms 300` / `partial_interval_ms 250`。
- **ASR**：**内置端侧 `SenseVoice-Small int8`（`FunAudioLLM/SenseVoiceSmall`）**，官方称 **~20 ms 流式、零 API key**；可随时切远端（默认端点 `https://api.siliconflow.cn/v1/audio/transcriptions`），用原生 Realtime 流式语音时自动绕过。
- **方言（dialect）三选一**：`deepseek`（任意 OpenAI 兼容 `/v1/chat/completions` 视觉模型）/ `openai_realtime`（OpenAI Realtime WebSocket）/ `gemini_live`（Gemini Live `BidiGenerateContent`，自动 `contextWindowCompression` + `sessionResumption`）。

### 1.3 ⭐⭐ Computer Memory（跨应用、按时间范围召回）

官方定位句：**"The boundary of memory is the boundary of your computer"** —— 打破应用孤岛，浏览器 / 本地文件 / 文档 / 聊天 / 终端 / IDE 里能访问的东西**持续归档、可按时间段召回**。

---

## 2. ⭐⭐⭐ 上下文治理参数（**可直接抄的模板**）

`config.toml` `[context]` 段（这段是全篇最"工程"的部分）：

| 参数 | 值 | 含义 |
|---|---|---|
| `max_tokens` | 131072 | 128K 窗口（自动收敛到服务端 `max_model_len`） |
| `reserve_output_tokens` | 4096 | 预留输出 |
| — | — | **纯 append-only 直到跨过阈值 → 100% KV-cache 前缀命中** |
| `evict_high_ratio` | 0.90 | 越线触发压缩 |
| `rollover_idle_ratio` | 0.85 | 模型输出超过 85% 立刻滚动 |
| `evict_target_ratio` | 0.50 | 压到目标占用 |
| `compact_evicted_summary` | true | 被驱逐历史**压成摘要** |
| `prefill_on_rollover` | true | **立即 warm-prefill 新前缀**进 GPU KV cache |
| `keep_initial_frame` | false | 首帧不保留 |
| `image_token_estimate` | 900 | 图片 token 估算 |

> 💡 与我们已有笔记里的 **openSkydive「长上下文纪律」**（先剪模型已读过的截图、未读结果最后剪、被拒那次的动作不重复）是同一族问题，但 MiniSkydive 给的是**参数化的治理策略**——可以直接当我们的上下文预算模板。

---

## 3. ⭐⭐⭐ 成绩（**关键在"谁测的"**）

### 3.1 OSWorld-Verified（外部基准，360 Ubuntu 任务 / 1920×1080 / 30 步预算 / 纯截图 / **全部方法统一 DeepSeek-V4.1-Flash 骨干**）

| 方法 | 类别 | Avg (%) | SR (%) | 平均步数 |
|---|---|---|---|---|
| **MiniSkydive（Ours）** | **Training-Free Full-Duplex** | **47.5** | **47.2** | **16.8** |
| Baseline CUA | System-2 CUA | 47.2 | 46.7 | 20.6 |
| GUI-Owl-1.5-32B | System-2 CUA | 39.2 | 38.6 | 28.2 |
| OpenCUA-72B | System-2 CUA | 30.1 | 29.4 | 16.8 |
| Freefall | Real-Time CUA | 19.4 | 19.2 | 26.4 |
| **Open-Skydive** | Real-Time CUA | **14.4** | **14.2** | 27.3 |
| Qwen3-Omni-30B | Full-Duplex / Omni | 5.0 | 5.0 | 28.7 |
| MiniCPM-o 4.5 | Full-Duplex / Omni | 0.3 | 0.3 | 29.8 |

⭐⭐ **两条硬结论**：
1. **同骨干下，MiniSkydive（47.2 SR）比 openSkydive（14.2 SR）高 33 个百分点** → 与我们 11-30 笔记《Robot Harnesses》的发现同构：**「同一模型换 Harness 差 31 个百分点」在桌面域再次成立**（这次差 33pp）。
2. ⭐⭐⭐ **openSkydive 自报 93.5%（我们 12-23 笔记记的是其论文 OSWorld-Verified 93.5%，+3.3pp 超最强榜首）→ 第三方统一骨干复测只有 14.2%**，**差 79 个百分点**。README 未解释差异来源（骨干模型？任务子集？流式 vs 轮次 harness？步数预算？），但**结论是明确的：自报数不可直接引用**。

### 3.2 Skydive-Arena（**自建基准 = 自家考场**）

13 任务 / 5 类：**A 动态视觉**（A1 Cups 遮挡多目标追踪 10 轮、A2 Penguin 有限墨量连续轨迹）/ **B 视听协调**（B1 That 语音指代含自我更正、B2 Chorus 旋律匹配含变调、B3 Foley 亚秒级配音同步）/ **C 实时协作**（C1 Stop 语音抑制需只响应被称呼者、C2 Studio 共享画布协同编辑）/ **D 长程记忆**（D1 Courier 人脸绑定订单、D2 Festival 多约束调度）/ **E 综合**（E1 Duet 节奏 84–150 BPM、E2 Desk 内嵌 Univer Sheets 转录+SUM、E3 Mask 按住拖拽马赛克追踪、E4 Robot **MuJoCo 3D 5-DoF** 分拣）。

- 方法论：**确定性非阻塞世界时钟** + 预合成双语语音/音效 + 黑盒屏+音+鼠键接口 + 人工校准的多级难度梯度（Ladder / Single-Level / Survival）+ **1000 分制程序化评分**。
- ⭐ **13 个环境 100% 离线跑在浏览器**：`open skydive-arena/index.html?lang=en`；含 **WebGL 2 + MuJoCo 3D 物理（E4）** 与 **内嵌 Univer Sheets（E2）**；`build.py` 构建单文件 HTML 并**校验音频 SHA-256 清单**，`check.py` 跑 13 任务离线冒烟（en & zh）。
- 成绩（1000 分制）：**Skydive（闭源）814.7**（A 742.0 / B 787.3 / C 955.0 / D 991.0 / E 713.2）→ **MiniSkydive 453.0**（A 335.5 / B 158.3 / C 784.5 / D 740.0 / E 423.5）→ Baseline CUA 342.8 → **Open-Skydive 226.8** → Freefall 200.4 → GUI-Owl 61.9 → OpenCUA 33.2 → Qwen3-Omni-30B 45.8 → MiniCPM-o 12.3。

⚠️ **口径纪律**：**Skydive-Arena 是 MiniSkydive 自己建的** → 它把自己的 453 分排在闭源产品之后、把 openSkydive 排到 226.8，**这是"自家考场 + 自家裁判"** → **不能当作第三方证据**；能当外部证据的只有 OSWorld-Verified 与 OmniInteract（后者也有 `†` 标注"published reference scores"）。

### 3.3 OmniInteract（外部基准，† 为已发表参考值）

| 方法 | Global | 1Q1A | Proactive | Nested | Multi-Turn | Realtime | NCCS | 延迟 (ms) |
|---|---|---|---|---|---|---|---|---|
| **MiniSkydive** | **0.4940** | **0.6755** | **0.8284** | **0.8072** | **0.6307** | 0.5620 | **0.5309** | **865** |
| Open-Skydive | 0.4911 | 0.6129 | 0.7894 | 0.5736 | 0.6252 | **0.5706** | 0.1107 | 1,001 |
| Baseline CUA | 0.4158 | 0.5187 | 0.3450 | 0.5191 | 0.5186 | 0.5733 | 0.0790 | 1,786 |
| Freefall | 0.4023 | 0.5025 | 0.3238 | 0.5254 | 0.4953 | 0.5450 | 0.0802 | 977 |
| MiniCPM-o 4.5 | 0.3445 | 0.4209 | 0.6662 | 0.5753 | 0.3695 | 0.2700 | 0.2869 | 897 |
| Qwen3-Omni-30B | 0.3649 | 0.4845 | 0.6331 | 0.4678 | 0.4890 | 0.4397 | 0.0739 | 1,875 |
| Qwen3.5-Omni Flash Realtime† | 0.3230 | 0.4010 | 0.1080 | 0.3790 | – | 0.5240 | 0.0120 | – |
| Gemini 2.5 Flash Live† | 0.3440 | 0.4280 | 0.1210 | 0.3980 | – | 0.5530 | 0.0010 | – |
| AURA† | 0.3630 | 0.4670 | 0.5490 | 0.5960 | – | 0.3760 | 0.2700 | – |

> MiniSkydive 在 **Proactive（0.8284）** 与 **NCCS（0.5309）** 上大幅领先（Open-Skydive 只有 0.1107）；**Realtime 一项 Open-Skydive 仍略高（0.5706 vs 0.5620）**。

---

## 4. Agent 接入面（MCP + Skill 双入口）

`plugin/skydive-computer-use` 提供 MCP server + `SKILL.md`：

- **`computer_screenshot`**：抓当前屏幕（`target`: `auto` / `macos` / `windows` / `phone`），返回 **JPEG + 精确像素尺寸 `W x H`** → 「先观察再动手」的第一动作。
- **`computer_action`**：精确像素坐标执行（`move/click/double_click/right_click/drag/mouse_down/mouse_up/scroll`）、**透明 HUD 覆盖层**（`pen/marker/label/caption/clear`，**零鼠标劫持**）、绘图（`stroke/circle/ellipse` 样条）、键盘（`type` 支持 Unicode/CJK、`press`、`hotkey`）、系统（`open_app` 支持中文名如「微信」、`open_url`、`wait`）；**默认返回动作后的新截图**（`return_screenshot: true`）。
- **`computer_open`**：直接开 app 或 URL。
- **`computer_delegate`**：查 `http://127.0.0.1:8790` 上的 daemon 健康，或把多步自然语言目标委派给它。

**SKILL.md 的操作规程（可直接抄）**：① 先 `computer_screenshot` 读分辨率 → ② **每个坐标都必须来自最新截图，绝不凭记忆猜** → ③ 优先 `computer_open` 直启，别用 Spotlight/开始菜单 → ④ 常规导航**一次一个动作**，看返回的新截图再继续 → ⑤ 画图可一次发多条笔画 → ⑥ **删除文件 / 发外部消息与邮件 / 支付 / 不可逆点击前必须显式征得用户确认**。

> 💡 工具面只有 **4 个**（对比 openSkydive 的 66 工具 ≈ 23,404 token）→ 又一次印证「**工具面越小越好**」。

---

## 5. 本地 API 与安全

- 本地 brain：`127.0.0.1:8790`，`GET/POST /v1/config` **热切协议/模型/虚拟光标**，内置 `/console` 页；**无登录**。
- ⭐ **v0.2.1+ 安全修复（12-24 刚发布）**：拒绝**跨站 fetch / WebSocket** 与 **DNS-rebinding 主机名**；信任的网页需把 origin 加进 `[server] allowed_origins`（或 `SKYDIVE_ALLOWED_ORIGINS`）；官方强调 **`host` 必须保持 `127.0.0.1`**。
- **Virtual AI Cursor**（`↖ AI` 指针滑行指示器）可开关——让用户**看得见 Agent 的指针在哪**。
- 快捷键：`Esc` 清墨/退出绘制/停任务、**`Esc × 2` 暂停 7×24 监听**、`⌃Space` 静音麦克、`⌥Space` 控制面板、`⌥D` 屏幕绘制；可用 `start_app.sh doctor` 检查端点与权限。

---

## 6. ⚠️ 红线

| # | 红线 | 说明 |
|---|---|---|
| R1 | ⚠️ **8 天龄、35 issue 未收** | 建仓 2026-12-16 → **引用锁 commit/tag**；平台除 macOS 外全是 preview |
| R2 | ⚠️ **自建基准 = 自家考场** | Skydive-Arena 由本项目自建，**其 453 分不可当第三方证据**；引用要标注「自家基准」 |
| R3 | ⚠️ **对 openSkydive 的 14.2% 复测值要连口径一起引** | 同骨干/同任务集/30 步预算的条件下测得；**不能直接说「openSkydive 只有 14% 能力」**，要说「在其论文自报 93.5% 之后，第三方在统一骨干下复测为 14.2% SR」 |
| R4 | ⚠️ **本地 brain 无登录** | 安全边界 = loopback + `allowed_origins` 白名单；一旦绑定非回环地址即失去保护 → 部署文档必须写死 |
| R5 | ⚠️ **端侧 ASR 模型许可未核** | `FunAudioLLM/SenseVoiceSmall`（SenseVoice-Small int8）随包分发，**Apache-2.0 之外的权重许可须单独查**（本篇未核） |
| R6 | ⚠️ **安装包 180–324 MB** | 端侧模型 + 原生壳打包；政企分发要考虑 |
| R7 | ⚠️ **公众号信息量极低** | 正文只有 3 张截图，无版本、无基准、无许可 → 一切以仓库/论文为准 |
| R8 | ⚠️ **命名地雷：第四个 Skydive** | OpenAI Skydive（闭源）/ openSkydive（ThinkFlowLab×openJiuwen）/ **MiniSkydive（MiG-NJU）** / Freefall（法国人）；另有 `sogoodayo/MiniSkydive-DeepSeek`（⭐2，DeepSeek 官方 API + 中英切换）、`wlslh/MiniSkydive-FastControl`（Windows 速度 overlay，DXGI/OpenCV，宣称 2–3×）、`ltBai/MiniSkydive`（站点）、`YIZ006/MiniSkydive-support-VN`、`Chennn123-jyc/MiniSkydive`、`55mz/miniSkydive` 等 → **汇报必须写全名 + 仓库路径** |

---

## 7. 德勤落点

| # | 落点 | 依据 |
|---|---|---|
| **C1** | ⭐⭐⭐ **引用纪律：任何开源项目的自报分数，都要先查有没有第三方复测；有则并列写** | openSkydive 自报 93.5% vs 第三方统一骨干复测 14.2% SR（**差 79pp**）→ 我们对外材料里凡是引用开源/厂商数字，一律「自报值 + 复测值（若存在）+ 口径条件」三件套 |
| **C2** | ⭐⭐⭐ **自建基准的第一名要标注「自家考场」** | Skydive-Arena 由 MiniSkydive 自建 → 其结论只能内部用；我们的自建验收基准同理，对外必须标注 |
| **C3** | ⭐⭐⭐ **同骨干下 harness 差 33pp → 「模型不是唯一变量」要写进选型报告** | 同一 DeepSeek-V4.1-Flash：MiniSkydive 47.2 SR vs openSkydive 14.2 SR（同族发现：Robot Harnesses 的 31pp） |
| **C4** | ⭐⭐ **Fast / Deep 双模 + 共享上下文** | FAST 立即动作、THINK 复核+召回+跑 shell → 我们的执行器也该分两档：快路径做动作、慢路径做验收（`fast_burst_max_steps = 12` 可作预算上限） |
| **C5** | ⭐⭐ **`reflect_mode = always`：每个真实用户任务都做一次独立慢模型复核** | 我们的「每步带 check」之上再加「每任务一次独立复核」；openSkydive 是「工具成功≠任务完成」的反例，MiniSkydive 给的是「用慢模型复核任务完成」的机制 |
| **C6** | ⭐⭐ **上下文治理参数模板可直接抄** | append-only 到阈值 → 100% KV-cache 前缀命中 → 超 85% 才压缩摘要 → 立即 warm-prefill；`evict_high_ratio 0.90 / evict_target_ratio 0.50 / image_token_estimate 900` |
| **C7** | ⭐⭐ **端侧 ASR + 本地 VAD = 政务/金融可离线语音** | SenseVoice-Small int8 零 key、SenseVoice/Silero 本地 CPU；→ 我们的语音入口默认端侧，云端只做兜底（数据出境面收窄） |
| **C8** | ⭐⭐ **本地 API 安全基线可抄** | loopback + 拒绝跨站/WS + 拒绝 DNS-rebinding 主机名 + `allowed_origins` 白名单 + 明确「API 无登录」→ 我们的本地服务也要写这一段 |
| **C9** | ⭐⭐ **「坐标必须来自最新截图」「破坏性动作前显式确认」写进 SKILL 正文** | 与 openSkydive 的 "Probing Before Acting" 同族；破坏性动作清单（删文件/发消息/支付/不可逆点击）可直接作为我们 refusal 清单的具体条目 |
| **C10** | ⭐ **MCP + SKILL.md 双入口、工具面只有 4 个** | 对比 openSkydive 66 工具 23,404 token → 再一次印证「**工具面小 + 契约清晰**」 |
| **C11** | ⭐ **Virtual AI Cursor（↖ AI 指针）= 让用户看见 Agent 在哪** | 演示与交付物的 UI 细节可借鉴（政企场景「看得见」= 信任） |
| **C12** | ⭐ **`Esc × 2` 暂停 7×24 监听 = 停止语义是一等公民** | 我们的长驻 Agent 必须有明确「停止监听」的一等入口与语义 |
| **C13** | ⭐ **借鉴要写明来源** | 其 README 明确致谢 SkyDive 并列出借鉴三处（macOS 交互、原生 overlay 设计、desktop agent 架构）→ 我们抄任何东西也要在交付物里写来源 |

---

## 8. 与已有笔记的串法

- **与 openSkydive（12-23）**：同题不同解；**但这次第三方复测把 openSkydive 的自报数打下来了** → 建议在 12-23 那篇加一条「第三方复测修订」链接（见姊妹篇）。
- **与 Robot Harnesses（11-30）**：「同模型换 Harness 差 31pp」在桌面域的复现（本次 33pp）。
- **与 Visualize / Pascal Editor（12-10 / 12-06）**：**验收与证据纪律同族**——MiniSkydive 的 Skydive-Arena 用「确定性时钟 + 黑盒接口 + 程序化 1000 分」替代 LLM 评语判分，是「不靠 LLM 评语判真假」的又一形态。
- **与 Vork（12-22）**：同属「诚实披露 + 可证伪」家族；Skydive-Arena 的「离线可跑 + SHA-256 音频清单校验」是**基准可复现**的做法。

---

## 9. 待续

1. **读论文 arXiv:2612.35593**（+ 仓库内 Technical Report PDF 5.1 MB），重点看：Fast/Deep 切换的判定规则、`reflect_mode` 的实现、「Computer Memory」的归档与召回实现与**隐私边界**（它归档聊天/文件/终端——**这在企业环境是重大红线**）。
2. **跑一遍 Skydive-Arena**（浏览器全离线，`skydive-arena/index.html?lang=en`）→ 这是**零成本、零 API key** 就能体验的实时桌面基准，可作我们自建基准的样板。
3. **核 SenseVoice-Small 权重许可**（ModelScope / FunAudioLLM）→ 决定能否进客户交付物。
4. **查 35 个 issue** 里有没有中文/企业场景踩坑（Linux preview、Android ADB、Windows 权限）。
5. **把 C1/C2 写进我们的对外材料规范**（引用三件套 + 自家考场标注）。

---

## 附：元信息

- 抓取方式：公众号页面（`appmsg_type=9`）→ `cgiDataNew.picture_page_info_list` 取 3 张长图 → 下载 → 图内文字转录；仓库信息经 `api.github.com` 核实（github.com 本机 443 不通）。
- 核实时间：2026-12-24
- 原始来源：`https://mp.weixin.qq.com/s/f9ldCf60EKgrErmTi6ruDA`（公众号「AIGC每日更新」，2026-12-22 21:22）
- 仓库：`https://github.com/MiG-NJU/MiniSkydive` · 站点：`https://miniskydive.github.io` · 论文：`https://arxiv.org/pdf/2612.35593`
