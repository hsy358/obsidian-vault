---
title: "Pi ！开源 Coding Agent 成为操作系统！"
author: "oldpan博客"
publish_date: "2026-12-22 22:29:42"
saved_date: "2026-12-23"
source: "wechat"
url: "https://mp.weixin.qq.com/s/_G6i3KLBjIHnXKvz_Coduw"
---

# Pi ！开源 Coding Agent 成为操作系统！

Pi 融资 2500 万美元，开源 Coding Agent 变成了多人 Agent 操作系统！

12 月 21 日，Pi 背后的 Earendil 宣布完成 2500 万美元种子轮融资，USV、Accel、Balderton 领投。同一天，他们发布了 Pi Roam 的公开 Alpha 版。

Pi 原本是极简终端 Coding Agent，不绑定特定模型，Harness 可自行定制。现在它被搬到了桌面和浏览器，支持多人在同一个项目里与 Agent 一起工作。

Roam 最有意思的是，自带的 Coding App 本身就是插件！Agent 可以给自己编写新插件，做看板、日历甚至 3D 打印工作台。官方演示中，聊天旁边就有 Agent 构建的 3D 模型界面，拖动滑块就能调整尺寸。

这套架构有两个重要组件：

- Pi Durable：让 Agent 的执行状态持久化，进程崩溃也能恢复。
- Chord：给插件提供共享状态和权限等基础能力，多人能实时操作同一个应用。

Roam Server 跑在自己的机器上，对话、文件和凭据由自己保管。邀请同事进入项目，可以分别指定 Viewer、Participant、Editor、Admin 等角色。

出门后用手机接着工作，可以选择 Radius Roaming 处理远程网络连接，也可以自己搭穿透。Roam 开源，不强制使用 Radius，模型推理也不必绑定它。

macOS 已有桌面版，官网安装命令：

```bash
curl -fsSL https://pi.dev/roam/install.sh | sh
```

Windows 客户端仍是实验版，Linux 暂时只有 Web 界面。目前没有 Shell 沙箱，Agent 拥有运行账户的机器访问权限，Roam 的角色权限无法约束 Shell 命令。

Pi Roam 并不替代 Pi CLI。过去 Harness 围绕 Agent 执行任务，现在 Pi 尝试把它做成多人应用的运行环境：让模型自己构建应用，让团队长期使用和共同维护，数据和运行环境仍掌握在用户手里。

原文：https://earendil.com/posts/announcing-roam-and-seed/

体验：https://pi.dev/roam

---

## 配图（贴图号正文为 7 张长图，已落盘本地）

![](images/2026-12-22_Pi开源CodingAgent操作系统_01.jpg)

*图 1（封面插画）*：顶部 `EARENDIL`，产品名 `Pi Roam`，中文主标题「开源 Agent 操作系统」，功能标签「自托管 · 多人协作 · 可扩展插件」，底部「2500万美元种子轮」。画面为拱形窗口（窗内星空、山脉、云层与带星形图案的橙色巫师帽，帽上叠一个白色 π 符号），下方以连线连到笔记本 / 手机 / 服务器三台设备。

![](images/2026-12-22_Pi开源CodingAgent操作系统_02.jpg)

*图 2（多应用拼贴演示）*：左上是代码编辑器差异视图（文件名 `composer.ts`，右上角 `+3` / `-2`）；左下是矢量绘图编辑器（左栏含选择 / 路径 / 组合 / 手形 / 文字 `T` 工具，主画布是带方形控制点与蓝色连接点的黑色路径，标题疑似 `Nipra`）；中间是主对话界面（标题 `Home`，输入框占位符 `Ask Pi to build an app...`），两条对话分别是「Build an email app where you help me prioritize my replies」→「Built it. Let’s sort your inbox.」+ 按钮 `Email`，以及「Build a game app for Leo where you’re a robot that helps him」→「Built it. I’m Leo’s robot now.」+ 按钮 `Leo’s game`；右上是邮箱应用（`Inbox` / `Needs reply` / `Later` / `Drafts` / `Sent`）；右下是手机上的游戏画面（状态栏 `9:41`，左上角星形图标 `3`，卡通角色与蓝天草地沙路）。

![](images/2026-12-22_Pi开源CodingAgent操作系统_03.jpg)

*图 3（同一工作区多应用并列）*：与图 2 同构的拼贴（`composer.ts` 差异 / 矢量编辑器 / `Inbox` 邮箱 / 手机主屏），额外叠加**紫色「You」标签与紫色鼠标指针**，用来标注当前用户位置 —— 即同一个人同时在多个 Agent 构建的应用之间工作。

![](images/2026-12-22_Pi开源CodingAgent操作系统_04.jpg)

*图 4（共享与角色权限页）*：标题 `Share "Family calendar"`，右上角色 `Mira`，右侧按钮 `Invite`。成员列表：

| 成员 | 类型 | 角色 |
|---|---|---|
| Mira | You | Admin |
| Sam | Person | Editor |
| Pi | Agent | Editor |
| Tom | Person | Participant |
| Grandma | Person | Viewer |
| Leo | Person | Participant |

→ **人与 Agent 同列，各自带独立角色**（`Viewer` / `Participant` / `Editor` / `Admin`），每行右侧是权限下拉框。

![](images/2026-12-22_Pi开源CodingAgent操作系统_05.jpg)

*图 5（多设备插画）*：笔记本（看板式任务界面）＋ 台式显示器（矢量 / 节点编辑器界面）＋ 手机（卡通场景）＋ 机箱（服务器）四件套，无文字。

![](images/2026-12-22_Pi开源CodingAgent操作系统_06.jpg)

*图 6（多设备实拍）*：笔记本上是聊天式界面（左侧会话列表 + 主对话区 + 底部输入框 `+` 与发送箭头，右上有一个灰色圆角按钮并叠着紫色鼠标指针），旁边一台黑屏显示器与一部黑屏手机。

![](images/2026-12-22_Pi开源CodingAgent操作系统_07.jpg)

*图 7（Pi Logo 3D 打印插件实拍）*：深色主题桌面应用三栏布局。

- **左栏**：项目与文件列表（`Kanban board plugin` `3h`、`Hello World Widget` `2d 4h`、`3D Models`、`3D Printer`、`Pi logo tile` `17h`、`Knitted koala` `19h`、`Printer lights check` `19h`、`Penguin 3D model` `19h`、`3D Printing plugin build` `20h`；下方文件夹 `Kanban Demo` / `Pi` / `Plants` / `Radius` / `Archive`）。
- **中栏**：`Chat` 对话。用户说「make the whole logo 4x4 cm」，AI 回复计算关系（`The whole tile, plate included, is now 4 x 4 cm. Each grid square is 8 mm wide, so the colored logo itself is 32 mm across.`），并提示耗材实际装载颜色（orange A2 / red A3）会如何影响切片配色，还提到可以切片并打开 Bambu Studio。输入框占位符 `Message Pi…`，状态栏显示模型 **`Claude Opus 5.5`** 与 `med`。
- **右栏（插件参数面板）**：标签 `Pi Logo`，`Model` / `Source` 双视图，尺寸标注 `48 × 48 × 5 mm · 4 colors`；`Parameters` 分区含 `Reset all`，滑块项：`Size of one grid square (mm)` = 8、`Height of the logo blocks above the base (mm)` = 4、`Add a square backing plate` = On、`Backing plate thickness (mm)` = 1、`Margin around the logo on the plate (in squares)` = 0.5、`Corner rounding of the plate (mm)` = 1。

→ 这张图是「**Coding App 本身就是插件，Agent 可给自己写插件**」的直接证据：右侧面板就是 Agent 生成的插件 UI，参数改动由聊天驱动。

---

## 延伸阅读

- 深度拆解与德勤落点：[[2026-12-23 - Pi Roam（Earendil）- 开源 Coding Agent 变成多人 Agent 操作系统（Chord 能力刻度 × Durable 持久执行 × 插件热重载）与德勤落点]]
- 原文：https://earendil.com/posts/announcing-roam-and-seed/
- 体验：https://pi.dev/roam
- 源码：https://github.com/earendil-works/pi/tree/main/apps/roam
