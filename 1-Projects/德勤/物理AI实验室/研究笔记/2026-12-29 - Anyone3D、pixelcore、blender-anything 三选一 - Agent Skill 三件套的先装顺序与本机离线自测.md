---
title: Anyone3D / pixelcore / blender-anything 三选一 —— Agent Skill 三件套的先装顺序与本机离线自测
date: 2026-12-29
type: research-note
tags: [agent-skill, blender, 3d-reconstruction, digital-human, 3d-asset, deloitte]
source: 何大人 2026-12-29 微信口播（三个仓库地址）；GitHub API 元数据 + 本机实跑
status: 已实装 Anyone3D 并离线自测通过
---

# 一、结论先行

**先装 Anyone3D（CharlieDreemur/Anyone3D），已完成本机安装 + 离线自测通过（两轮 PASS + 17 个单测绿）。**
另外两个不并行装：**pixelcore 排第二**（与德勤主线不重合，但零依赖、最好跑），**blender-anything 排第三**（前置条件最重：Blender 5 + 手机视频 + 已知尺寸）。

本机安装位置：`/root/.openclaw/workspace/skills/anyone3d`（MIT，17MB，已装为 OpenClaw skill，`SKILL.md` 前置元数据齐全 → OpenClaw 可直接认）。
本机证据产物：`/root/.openclaw/workspace/tmp/anyone3d-demo/test job/scanDemo/`（Head.blend 12MB + 5 视图 + metrics.json + reopened.json），已把渲染与 JSON 复制到 vault `1-Projects/德勤/物理AI实验室/研究笔记/anyone3d-demo-2026-12-29/`。

---

# 二、三仓库元数据（2026-12-29 经 GitHub API 实读）

| 仓库 | 描述 | ★/fork | 语言 | 许可 | 建仓 / 最后推送 | 体量 |
|---|---|---|---|---|---|---|
| **CharlieDreemur/Anyone3D** | 一张肖像 → 可编辑 3D 头部（Blender）。agent skill：表情三视图、面部拟合、shape key、建模口腔几何 | 459 / 48 | Python | **MIT** | 2026-12-15 / 12-22 | 14MB / 51 文件 |
| **xikhar/pixelcore** | 像素艺术游戏与动画的 agent skill（自带约 260 个 ES module 的 WebGL2 引擎） | **3883** / 303 | JavaScript | **MIT** | 2026-12-04 / 12-27 | 19MB / 474 文件 |
| **TiElixir/blender-anything** | 用手机拍一个地方，在 Blender 里按真实尺寸重建。agent skill：先测量，再给猜测打标签 | 2708 / 233 | Python | **MIT** | 2026-12-16 / 12-26 | 20MB / 70 文件 |

**三点共同观察**：
1. **三件套都是「agent skill」形态**（`SKILL.md` + `scripts/` + `references/`），不是普通库 —— 这是 2026-12 的新形态：能力打包成「可被 Codex/Claude Code/OpenClaw 读取的文件夹」。
2. **三件套都是 MIT** → 与 vault 里已记的 Datawhale（CC BY-NC-SA 不可商用）、Apple HALO（专有许可不可 fork）**不同**：这三个可以商用、可闭源分发、可进客户交付物，**无授权障碍**。
3. **三件套都自带可证伪自检**（smoke test / pytest / selftest），这才是真正的共同价值 —— 不是效果多强，而是「装完能自证」。

---

# 三、为什么先装 Anyone3D（三条判据）

**判据 1 · 本机能离线自证（已验证，不靠嘴说）**
Anyone3D 自带离线合成测试 `tests/smoke.py --scan`，**不需要 API key、不需要网络、不需要真人照片**，用 Pillow 画一张合成人脸，跑完整链路：审批闸门 → 建模 → 拟合 → 口腔几何 → 5 视图渲染 → 打包 → 重开校验。而本机恰好有 **Blender 4.5.9 LTS**（`/opt/blender/blender`）、Python 3.12.3、Pillow 12.3、numpy 2.4 —— 一次跑通。

**判据 2 · 正落在德勤已在跑的数字人 / 3D 资产线上**
MEMORY 里已有 GNM（结构与可动参数）、Tripo H3.5（生成式静态与纹理）、Gameable（浏览器端高斯编辑）。**Anyone3D 补的是「可编辑 .blend + shape key」这一层** —— 客户要的不只是参数，而是「能改脸、能改口型、能渲染出图」的可交付资产。三个 skill 里只有它产出这种形态。

**判据 3 · 形态与德勤交付链同构（agent skill + 硬审批 + 自检脚本）**
它的 SKILL.md 本身写死了「**三张表情图必须展示并等待明确批准才继续**」「未批准不得开工」「每次重新切图必须重新审」，还把审批与 `revision SHA256` 绑定 —— 这是把「human-in-the-loop 闸门」写进 skill 契约，正好是我们反复强调的「不得把未验证当成功呈现」的工程化写法。

**另外两个为什么排后**
- **pixelcore**：★最高（3883）、零 npm 依赖、零安装、Node 22+Chrome 即可；但它是 **2D 像素游戏引擎**，与德勤数字人 / Physical AI 主线**不重合**，价值主要是「skill 工程范式 + 零依赖引擎打包」的方法论样本。先把主线跑通再当范式研究。
- **blender-anything**：前置最重 —— 官方徽章写 **Blender 5**（本机只有 4.5.9）、ffmpeg、Python 3.10+，还要一段**真实手机视频**与**一个已知尺寸**（地砖 60cm / 门高 / 机器人扫地机地图）；官方只试过 Claude Code + Claude Opus 5.5。仓内虽带 `examples/courtyard/clip.mp4` 可离线试，但 2 核 + 磁盘紧张 + Blender 版本缺口 → 第三位。

---

# 四、本机实测结果（2026-12-29，证据留档）

## 4.1 环境事实
- 主机：VM-0-10-ubuntu，2 核，**内存 3.7GB（可用仅 792MB）**，**无 GPU**（Cirrus 虚拟 VGA + lavapipe）
- **根分区 100% 满**（开工前仅 291MB 空闲）→ 已清 npm `_npx` 缓存(276M) / apt 缓存(116M) / pip 缓存 / `/tmp/ortvenv`(195M) → 回收约 **580MB**，现约 **815MB 空闲**
- Blender **4.5.9 LTS** ✅ · Python **3.12.3** ✅ · Pillow **12.3** ✅ · numpy **2.4.4** ✅ · Node **22.22.2** ✅ · Chrome ✅ · ffmpeg ✅ · pytest 需自建 venv（本机 PEP 668 extern-managed，装不了系统级）

## 4.2 离线 smoke test（`tests/smoke.py --scan`）—— 两条 PASS
```
PASS • approval, offline plan, marks, mesh, 5 renders, packed file, drivers and reopen
PASS • textured GLB, calibrated landmarks, three UVs, shape keys and reopen
```
可证伪指标（`metrics.json` / `reopened.json`，两者数值一致 = 重开文件无损）：

| 指标 | 实测值 | 含义 |
|---|---|---|
| 顶点数 / 三角面 | 86,459 / 172,704 | 网格规模 |
| **7 组 smile×jaw 组合翻面数** | **全部 0** | 无翻转面 |
| smile 行程 | **8.73 mm** | 嘴角实际位移 |
| jaw 行程 | **13.23 mm** | 下颌实际开口量 |
| 瞳距 IPD | 63.0 mm | 尺度基准 |
| landmark RMS（拟合前/后） | 0.001 → **0.000 mm** | 关键点拟合收敛 |
| 口腔对象 | 6 个：唇+口腔内壁 / 下牙龈 / 下齿 / 舌 / 上牙龈 / 上齿 | 是**建模出来的**，不是贴图糊的 |
| 口腔参数 | 107 缝点 / +105 顶点 / 宽 53.5mm / 张口 16.6mm / 28 齿冠 | 真实几何量 |
| 贴图打包 | 4 张（导出 1 张 → 重开 4 张） | 自包含 .blend |
| 相机 | ORTHO | 正交，无透视畸变 |

## 4.3 单测
`pytest tests/ -q` → **17 passed, 2 skipped, 3 subtests passed**（0.89s）。

## 4.4 五视图目视（我本人看过渲染图，非仅看数字）
- 正面 smile / closed / open：颅骨、下颌、鼻、颧、耳朵轮廓**自洽**，无破面、无穿插、无空白帧；open 图可见口腔暗部与牙齿
- 35–45° turn：眉弓/鼻/颧/下颌/耳位都成立，仅额头与鼻侧有轻微低模感
- 90° profile：**后脑与下颌有轻微拉伸/涂抹感**（低分辨率扫描贴图合成的必然结果）→ 侧面精度是这条路线（合成 fixture + 本地近似）的已知弱点

## 4.5 ⚠️ 诚实边界（本机**没有**验证的部分）
1. **只验了 `--local` 本地近似路线**（合成 fixture + 程序化深度头）。**真实照片 + Tripo/Meshy 云路线完全未验** —— 需 API key、需计费、且**上传人像必须单独取得用户同意**（skill 自身也写明「Tripo 同意不等于 Meshy 同意」）。
2. **渲染的是合成人脸**，所以上面只证明「几何自洽 + 口腔可动 + 文件可重开」，**不能推出「照片级还原」**。官方自己的 Sam 样例也用的是 Tripo 纹理 GLB，不是本地近似。
3. 未下载官方 Sam showcase `.blend`（4.5 LTS 237MB / 5.2 233MB）—— **磁盘不够**，且它对「能不能装」这个问题不增信息。
4. 本机 **Blender 4.5.9**，官方测试矩阵是 **4.5.13 / 5.2.5** → 版本差 4 个补丁版，**未在 4.5.13+ 上复验**。

---

# 五、最值得抄的机制（对德勤落点）

**G1 ⭐⭐⭐ 「审批闸门 + revision 绑定」写进 skill 契约**
`split → 展示三图 → 等用户明确批准 → approve --revision SHA256 → verify`；每次重新切图必须重新审。→ **我们任何生成式产出物（3D 资产 / 报告 / PPT / 代码）都该有这一层**：展示 → 等批准 → 再落地，且批准与具体版本哈希绑定，杜绝「批的是 A、生成的是 B」。

**G2 ⭐⭐⭐ 「measured / estimated / guessed」三标签 + 误差数值**（blender-anything 的招牌，Anyone3D 同族）→ 与 vault 里已记的「观测区 vs 推断区」同源，但**更强：带厘米级误差**。→ **我们的资产合规卡加一栏**：每个尺寸是实测 / 估算 / 猜测，估算的给误差范围。政企场景里这是可审计性的最低要求。

**G3 ⭐⭐ 「可证伪自检脚本随 skill 一起装」**
Anyone3D 把 smoke test + pytest + 翻面检测 + 重开校验全放进仓库；**交付物自带验收脚本**这件事，比 skill 效果本身更值得抄。→ **我们交付物必须自带可复现的 check 脚本**（同族：Antigravity 可证伪成功谓词、Datawhale 数值门禁 max_diff<1e-5、WordCraft `--strict`）。

**G4 ⭐⭐ 「7 组表情组合 × 0 翻面」这种量化验收项**
不是「看起来没问题」，而是**逐组合数翻转面 + 量行程**（8.73mm / 13.23mm）。→ 我们的验收项要写成「7 组组合翻面数 = 0」这种可自动测的数字，而不是「表情自然」。

**G5 ⭐⭐ 数字人资产分层栈补一层**
GNM 出**结构与可动参数** → Tripo 出**生成式静态与纹理** → **Anyone3D 出「可编辑 .blend + shape key + 建模口腔」**（客户交付形态，可改可渲染）。三层拼起来才是「数字人交付栈」。

**G6 ⭐ 许可红利**：三件套皆 MIT，可商用可闭源 → 无授权障碍，可直接进德勤商业交付（对比 Datawhale 非商用、HALO 不可 fork）。

---

# 六、口径纪律

- **Hermes v0.14 仍是德勤唯一 Agent 框架**（2026-06-29 决策），本篇属 **3D / 数字人 / Agent 工具层**线，**不参与框架选型**。
- 三个仓库的**效果描述均引自作者自述**，本机只独立验证了 Anyone3D 的**离线合成路线**；真实照片路线与另两个仓库**均未实跑**。

# 七、待续（按优先级）

1. **pixelcore**：手动把 `skills/pixelcore/` 复制进 `~/.openclaw/workspace/skills/pixelcore/` → 跑 `node skills/pixelcore/scripts/selftest.mjs`（自检本机能力）→ 用 `scripts/new-project.mjs` 起一个 480×270 侧卷平台器，验「零依赖 + headless Chrome WebGL2」在无 GPU 机上能否出图。**重点抄：260 个 ES module 的零依赖引擎打包法 + `round.mjs --handover` 的预算时钟/交接单。**
2. **blender-anything**：先补 **Blender 5**（本机 4.5.9，官方徽章要求 Blender 5）→ 用仓内 `examples/courtyard/clip.mp4` 离线试（地砖 80×50cm）→ 重点抄 **measured/estimated/guessed 标签与误差输出**（G2）。
3. **Anyone3D 真实路线**：拿何大人本人或同事的一张**授权肖像** + Tripo key（含计费同意）→ 跑完整真照片链路 → 与 Sam showcase 对比。
4. **磁盘**：根分区 815MB 可用仍然危险。可回收项（需何大人一句话授权）：`/root/.openclaw/extensions/qqbot/node_modules` **1.5G**（未在用的 QQ 通道依赖）、`/root/.openclaw/media/inbound` 旧图 215M、`/root/.local/share/pnpm` store 576M。
