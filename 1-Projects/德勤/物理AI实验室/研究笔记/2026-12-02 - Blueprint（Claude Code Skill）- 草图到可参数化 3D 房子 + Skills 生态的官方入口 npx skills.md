---
title: Blueprint（Claude Code Skill）—— 草图到可参数化 3D 房子 + Skills 生态的官方入口 npx skills
date: 2026-12-02
type: research-note
owner: 何大人（何四燕）
source: 微信公众号「搞机小帅」2026-11-27 17:47
source_url: https://mp.weixin.qq.com/s/ADMZ44WrpR_bWZm472lOdQ
repo: https://github.com/Nyxera0x/blueprint
skills_cli: https://github.com/vercel-labs/skills
verified: 2026-12-02（GitHub API + README 逐行核实）
tags: [Skills生态, npx-skills, Claude-Code, Skill, 参数化建模, 图纸理解, 文档解析, 验收判据, 上下文工程, 统一寻址, Agent工作流, 开源项目]
related:
  - /root/vault/1-Projects/德勤/物理AI实验室/公众号文章/2026-11-27 - 我如何把任何草图变成一个你可以走进去的3D房子.md
  - /root/vault/1-Projects/德勤/物理AI实验室/研究笔记/2026-12-02 - Scenario for Blender 源码级拆解 - 本地 MCP Server 的六层工程实现.md
  - /root/vault/1-Projects/德勤/物理AI实验室/研究笔记/2026-12-02 - WorkBuddy + supOS - AI 生成 3D 工厂如何接上真数据（场景包契约 + UNS 统一寻址）.md
  - /root/vault/1-Projects/德勤/物理AI实验室/公众号文章/2026-11-09 - 杨梅工业实践：图纸理解难题拆解和应对思路.md
---

# Blueprint（Claude Code Skill）—— 草图到可参数化 3D 房子 + Skills 生态的官方入口

> **写于 2026-12-02**
> **两个收获，一个关于方法论，一个关于生态**
> **① 方法论**：这篇的价值不在 3D，在**"结构化中间层 + 可自动执行的收敛判据"** —— 这两样东西跟我们做的 SDD / 质量门禁 / 元智 OS 交付契约是同一族。
> **② 生态（更值钱、且立刻可用）**：`npx skills` 是 **Vercel 官方（vercel-labs/skills，⭐41,869，MIT）** 的开放 Agent Skills 工具 —— **您 workspace 里那 40+ 个自建 skill，可以标准化、加锁、发布、分发**。

---

## 一、事实核实（2026-12-02）

| 项 | 核实结果 |
|---|---|
| **Nyxera0x/blueprint** | ⭐ **340** / fork 46 / open issues **0** / Python / **License MIT** / 建仓 **2026-11-24**（**仅 8 天**）/ 最后推送 2026-11-24 |
| **vercel-labs/skills** | ⭐ **41,869** / fork 3,728 / open issues 800 / TypeScript / **MIT** / 建仓 2026-01-14 / **最后推送 2026-12-02（今天还在动）** |
| **安装方式** | `npx skills add Nyxera0x/blueprint -g -a claude-code`（需 Node.js ≥ **22.20**） |
| **依赖** | Blender **4.2+**（作者用 5.2）/ Python 3 + pillow（读平面图还需 opencv-python、numpy）/ ffmpeg / 素材来自 **Poly Haven（CC0）** |
| **许可对比** | blueprint = **MIT**（可自由商用/改造，保留版权声明）<br>Scenario for Blender = **GPL-3.0**（copyleft）<br>→ **一周内看的三个 3D/AI 项目里，这是唯一"想抄就能抄"的** |
| **作者环境** | 全文用 **Opus 5.5** 跑完；显卡 **RTX 2060 SUPER 8GB**（属下限配置） |

---

## 二、核心范式：**草图 → 数字 → 参数化建造**

原文的关键判断：

> "我尝试过的每一个 AI 渲染图都给了我一幅漂亮的房子图，但那房子根本不存在。**你只要要求移动一面墙，你就会得到另一栋房子。**"

**所以他不索要图片，他要求"像木匠那样建造"** —— 地基、柱子、横梁、椽子、每一块地板、每一块榻榻米、每条障子里的每一根木条，全部在 Blender 里以**代码**形式存在。

**这个范式就是"结构化中间层"**：
```
输入（笔速写 / 平面图 / 参考图）
   ↓  ① 先读成数字（米制）：房间、墙、开口、尺寸、家具
   ↓  ② 再按阶段生成独立物体，每件带标签
   ↓  ③ 渲染 → 与参考图并排 → 列差异 → 修 → 再渲染（直到无差异）
结构化中间层（可编辑、可计数、可寻址的参数化模型）
   ↓
成片（建造动画 + 走进去 + 落点音效 + 配乐对齐）
```

**和《杨梅工业实践（图纸理解）》是同一件事的两面**：那边讲"怎么把一页图纸拆成有名字、有边界、能回到原图的区域"，这边讲"拆完之后怎么用代码把它建出来"。**中间层是共同的产物。**

---

## 三、六条可直接抄的方法论（★ 按可用性排序）

### ★ 1. 「差异清单为空才停」—— **最值钱的一条**

原文步骤 6 的原话：

> "Render each view at 960x540 and 32 samples. **Put the reference next to it and list what differs: proportions, materials, light, what's missing, what pokes through. Fix the list and render again. Stop when the list is empty.**"

**这条是"生成式产出如何验收"的标准答案**，而且非常工程：
- 判据不是"我觉得还行"，而是**机器/模型可枚举的差异清单**
- 清单有**固定分类**（比例 / 材质 / 光照 / 缺件 / 穿模）
- 终止条件是**空集**，不是"差不多"

> **→ 直接对应您的"把验收标准变成可自动执行的检查项"（SDD / 质量门禁）。**
> 我们现在缺的不是"要有验收标准"，而是**验收标准要能被自动枚举成一张 diff 清单，并且以空集为通过条件**。这条可以直接写进元智 OS 的节点验收协议。
> **面试可讲**："生成式任务最难的是验收。我见过跑得最稳的做法是：把参考和产出并排放，让模型列差异，**修到清单为空为止**——判据从'感觉'变成'集合为空'。"

### ★ 2. 「尺寸标签优先于像素」—— 解析优先级原则

步骤 3 原文：
> "Find the scale. **Trust the dimension labels over the pixels.**"

配套还要求："List every room with its corners in metres, every wall with its thickness, every door and window with its width and height. **List the furniture the drawing shows and where it stands. Tell me what doesn't add up.**"

**两个要点**：
1. **结构化标注 > 视觉推断**：有标注就用标注，别去猜比例尺
2. **"Tell me what doesn't add up"** —— **先让模型做一致性校验和矛盾检测，再动手建**。生成前先暴露"图上读不通的地方"（原文例子：图像模型画了 14m 宽 = 745px、670px 高，非正方形，模型仍按标签建出真正的 14×14）

> **→ 映射到知识工程**："读数值时优先用结构化字段而不是从图上估" = 我们的 RAG 里"**结构化元数据优先于向量相似度推断**"；
> "先告诉我哪里不成立" = 我们的**知识一致性校验 / 矛盾检测**环节 —— 这正是今早那份知识工程 JD 职责 5「一致性评价」的落点。
> **而且"先校验后生成"这个顺序，AI 交付项目里经常被跳过，是最容易翻车的地方。**

### ★ 3. 「每个零件独立物体 + 打阶段标签」

步骤 5 原文：
> "**Every part is its own object** [...]. **Tag every part with its stage** so a film can fly them in by stage and count them."

- 阶段标签：`foundation / frame / floors / walls / shoji / interior / roof / garden`
- 实际产出：**2444 个部件** —— 木架 557 / 木板与榻榻米 609 / 障子与玻璃 477 / 墙 364 / 屋顶 264
- 标签同时服务两件事：**分批飞入（动画）** + **可计数校验（counter overlay）**

> **→ 分类体系 + 可计数 = 知识资产的可验证性**。跟我们昨天看的 supOS 场景包"对象与字段清单"、Scenario 的 evidence 记录是同一族。
> **一个标签同时承担"编排"和"校验"两个职责**，这是很划算的设计。

### ★ 4. 「参数化寻址：side + (u, v)」

步骤 5：
> "**Build the 4 wings with one function: address each by its side and (u, v)**, so the roof's hips and valleys fall on the diagonals."

同一个函数 + 坐标寻址 → 四翼屋顶的山墙与 valleys 自动落在对角线上。
配套步骤 3 里："doors are read on a metre grid"（门按米格读取）、"walls traced from the plan's fill at its scale bar"（按比例尺描墙）

> **→ 这就是昨天 supOS 笔记里的 UNS「统一寻址 + 中心辐射式」的另一种形态**：**不要点对点建模，要寻址**。
> 落到元智 OS：人 / Agent / 工具 / 知识 / 任务 / 产物都要有**同构的寻址方式**（主体 + 坐标 + 阶段），否则跨系统协作必然退化成泥潭。

### ★ 5. 「先做资源画像，再做定向优化」

步骤 9 原文：
> "**Find what eats the memory. List the meshes by polygon count and the textures by size, then fix the biggest ones for the film only.**"

实测数据与解法：
| 症状 | 定位 | 解法 |
|---|---|---|
| 首帧带运动模糊的画面崩（显存不足） | 场景 **3200 万多边形**，其中 **3000 万来自 Poly Haven 的 9 棵针叶树** | 针叶树**扫描减面 8×**（剧照仍保留整树） |
| Cycles 斜角动画吃显存 | 斜角让 Cycles 把每个飞行部件当**变形网格**，每步模糊都存顶点 | **关键处理前把斜角烘焙进网格** |
| 结果 | 峰值显存降到 **5.5 GB** | — |

> **→ 三个通用动作**：① 先做**资源画像**（按面数/纹理大小排序），再动刀；② **降级只作用于动画版本，剧照保留高质量**；③ 几何改动**烘焙**而不是每次实时计算。
> **这条对 Physical AI / 边缘部署特别有用** —— 边缘主机显存有限，"先画像再优化"是唯一靠谱路径。

### 6. 「事件与配乐对齐到 0.65 秒」

步骤 10：把每个落点配上声音（石声/木声/纸声/金属声/枫树沙沙/雨），用 ElevenLabs 出曲并**按段落切成节拍**，找到渐强点，**对齐到波浪那一刻** —— 文中实测：曲子的渐强在 **14.0 s**，波浪在 **13.4 s**，所以音乐**延后 0.65 s** 起；成片 **24 秒 / 1,335 个声音**，母带 **-14 LUFS**。

> → 细到 0.65 秒的对齐 + 量化母带标准。**这条不是给我们抄的，是提醒我们：交付物的"完成度"是有客观标准的（LUFS、采样、时长、部件计数），别用"看起来还行"交付。**

---

## 四、★ 生态收获：`npx skills` 是 **Vercel 官方**的开放 Skills 工具

这条比上面所有方法论都更可落地。

**核实**：`vercel-labs/skills` —— "The open agent skills tool - npx skills"，⭐ **41,869**，**MIT**，**今天还在更新**。

**能力面**（README 实测）：
```
npx skills add <repo> [--skill <name>] [-a <agent>] [-g]   安装（-g 全局）
npx skills find [query]          搜索
npx skills use <src>@<skill> --agent claude-code   用而不装
npx skills init [name]           创建 skill 模板
npx skills list / check / update / remove / install / sync
```
- **支持 78 个 Agent**：OpenCode、Claude Code、Codex、Cursor + 75 more
- **技能发现站**：[skills.sh](https://skills.sh)
- **锁文件 `skills-lock.json`（v2）**：记录每个 skill 的 **`computedHash`** + **commit SHA**
  - **哈希算法规范公开且带测试向量**：逐文件取（路径 + `\0` + 内容长度 + `\0` + 内容）做 SHA-256；文本文件 CRLF→LF；二进制不动；按路径 UTF-8 字节序排序；排除 `metadata.json` / `.git` / `__pycache__` / `__pypackages__`；软链接按其指向计，破链/环/越界的软链接排除
  - Git 源还会锁定 **commit SHA**（不是 ref）→ 源仓库变了，restore 仍匹配原哈希
  - **锁文件可以提交进仓库**，CI/换机用 `npx skills install` 还原
- **`npx skills sync`**：从 npm 包同步（`package.json` 的 `skills` 字段，有 RFC #2323）

> **→ 对您的直接价值（三条，按优先级）**
> 1. **您的 40+ 个自建 skill（`/root/.openclaw/workspace/skills/`）可以标准化成可分发的 Skill**：用 `npx skills init` 生成规范骨架，`SKILL.md` 走统一 frontmatter 约定（您现在每个 skill 已经是这个结构了，**基本零成本**）。
> 2. **版本完整性可以升级**：您 TOOLS.md 里已经手工记了 "Prompt SHA256 完整性校验"，`skills-lock.json` 的 `computedHash` 是**行业标准版**（含测试向量、可互操作）。建议把这一层纳入 vault/交付规范：**skill 的内容哈希 + 来源 commit 一起锁**。
> 3. **一次编写，多 Agent 复用**：支持 78 个 agent，意味着您的 skill 资产不再绑死在 OpenClaw 一个宿主上 —— 这对"个人能力资产化"和对外分享都是加分项。
>
> 顺带：您已经在用 `openclaw skills check` 查 skill 健康度 —— **和 `npx skills check` 是同一生态语言**，说明这条路线是行业共识方向，不是偏门。

---

## 五、边界与风险

| 项 | 判断 |
|---|---|
| **成熟度** | blueprint 建仓仅 **8 天**（2026-11-24）、⭐340、**0 issues**（可能还没人提 issue）→ **未经过时间检验**，只当方法论样本，别当依赖 |
| **成本** | 全文用 **Opus 5.5** 跑完三个房子 + 六轮渲染迭代 → **推理成本不低**。企业内落地前要做成本测算（也正好呼应我们做的"模型分档决策"那套） |
| **硬件门槛** | 8GB 显存是**下限**（作者用的 2060 SUPER），文中出现的"降级"路径本身就是硬件妥协的产物 |
| **依赖链** | Blender 4.2+ / Python 3 / pillow / opencv-python / numpy / ffmpeg / Poly Haven(CC0) 素材 → **部署清单要写全**，否则第一步就卡 |
| **可移植性** | skill 里的 `fetch_assets.py` 要往 `~/.claude/skills/blueprint/` 放素材 → **换机器要重跑**，CI 环境要预置 |
| **许可（最好的消息）** | **MIT** —— 与 Scenario for Blender 的 GPL-3.0、Datawhale 的 CC BY-NC-SA、Apple HALO 的 All Rights Reserved 完全不同。**方法与代码都可以合法借鉴和商用改造**（保留版权声明） |

---

## 六、与 vault 已有内容的连线

| 已有笔记 | 本篇补上什么 |
|---|---|
| [[2026-11-09 - 杨梅工业实践：图纸理解难题拆解]] | 那边**拆**（区域/表格/图框），这边**建**（参数化 + 阶段标签 + 参数化寻址）→ **"结构化中间层"的完整闭环** |
| [[2026-12-02 - WorkBuddy + supOS - AI 生成 3D 工厂如何接上真数据]] | 那边的 **UNS 统一寻址** ↔ 这边的 **side + (u,v) 参数化寻址**；那边的 **场景包契约** ↔ 这边的 **2444 部件 + 阶段标签 + 计数** |
| [[2026-12-02 - Scenario for Blender 源码级拆解]] | 那边的 **上下文预算 + 工具契约六件套** ↔ 这边的 **"差异清单为空才停"**（都是"怎么让 Agent 的产出可验收"） |
| [[2026-11-30 - Datawhale Dive into Embodied AI]] | 那边讲 **sim2real 等价安全**，这边讲 **8GB 显存下的资源画像与定向优化** → 边缘部署预算 |
| **元智 OS / 德勤 AI Native** | **"差异清单为空"= 节点验收协议**；**side+(u,v) = 统一寻址**；**资源画像先行 = 边缘部署成本控制**；**npx skills = 您的 skill 资产化路径** |

---

## 七、给德勤提案的三条落点（可直接引用）

1. **B1 验收协议**：生成式交付物的验收判据 = **可枚举的差异清单 + 空集通过**（参考 blueprint 步骤 6）。我们的 SDD 验收标准要升级到这一形态。
2. **B2 统一寻址**：任何"多系统协作"的底座都要有 **主体 + 坐标 + 阶段** 的同构寻址（参考 side+(u,v) 与阶段标签）。
3. **B3 资源预算前置**：物理 AI / 边缘部署的方案里要写"**先画像再优化**"的具体动作（面数排序 → 定向减面 → 烘焙 → 降级仅用于动画版本）。

---

## 🔍 相关文档

- [[2026-11-27 - 我如何把任何草图变成一个你可以走进去的3D房子]]（原文归档）
- [[2026-12-02 - Scenario for Blender 源码级拆解 - 本地 MCP Server 的六层工程实现]]
- [[2026-12-02 - WorkBuddy + supOS - AI 生成 3D 工厂如何接上真数据（场景包契约 + UNS 统一寻址）]]
- [[2026-11-09 - 杨梅工业实践：图纸理解难题拆解和应对思路]]
