---
title: "PPT生成 TOP 10 Skill"
date: 2026-11-09
type: wechat-article
author: "乐说有理（老付拆AI）"
account: 乐说有理
publish_date: "2026-11-09 20:00:00"
saved_date: "2026-12-31"
source: "wechat（贴图号格式：正文主体为 2 张长图，已转录并本地化图片）"
url: "https://mp.weixin.qq.com/s/zEu9JZfoS8ULFHl29Kf8Gg"
tags:
  - PPT
  - Skill
  - Agent-Skills
  - 大纲规划
  - 可编辑PPTX
  - HTML幻灯片
  - 图片胶片
  - 成稿质检
  - 工具选型
local_images:
  - images/2026-11-09_PPT生成TOP10Skill_01_分工与Star数.png
  - images/2026-11-09_PPT生成TOP10Skill_02_选型路线图.png
status: 已核实（2026-12-31 GitHub API 逐一核对 8 个仓库：全部真实存在；**原文仓库名 `cc-slidedv` 有误，正确为 `cc-slidev`**；★ 数为 2026-11-01 快照，现已更新；guizang-ppt-skill 为 AGPL-3.0）
---

# PPT生成 TOP 10 Skill

PPT生成 TOP 10 Skill。做PPT，卡住的不一定是生成文件。可能是大纲没理顺，讲了半天没有结论，也可能是样式混乱、每页都塞满字。

*这期整理10个社区专项Skill，覆盖大纲规划、说服叙事、演示方法、视觉样式、生成输出和成稿检查，不再罗列通用Agent自带的文档技能。*

*图1看各自分工和GitHub Star，图2按需要选择路线：要继续修改PowerPoint，选可编辑PPTX；要整页视觉胶片，选图片路线；要动态演示，选HTML路线。*

*注意：图片装进PPTX，不等于里面的文字和图形都能单独编辑。*

*你做PPT最需要补的是大纲、样式，还是可编辑文件？*

*#老付拆AI #PPT制作 #Skill #AI幻灯片 #AI工具*

![原文图 1｜10 个 Skill 的分工与 Star 数](images/2026-11-09_PPT生成TOP10Skill_01_分工与Star数.png)

![原文图 2｜按需求选生成路线](images/2026-11-09_PPT生成TOP10Skill_02_选型路线图.png)

---

## 附一：图 1 全文转录（TOP 10 清单）

> 标题：**PPT生成 · TOP 10 Skill** —— 大纲、样式、生成，各有分工（社区专项 Skill 精选 · 非默认文档技能）

| 序号 | Skill 名称 | GitHub 仓库地址 | Star 数（2026-11-01 快照） | 角色 / 分工说明 | 分类 |
|---|---|---|---:|---|---|
| 01 | presentation-creator | mblode/agent-skills | ★ 178 | 规划故事主线、逐页大纲与演讲备注 | 大纲规划 |
| 02 | slide-deck-builder | SkillMedev/skills | ★ 20 | 组织论证顺序，让标题直接说出结论 | 说服叙事 |
| 03 | presentation-design | rhuss/cc-slidedv | ★ 55 | 按受众安排讲述、层级与信息密度 | 演示方法 |
| 04 | visual-design | rhuss/cc-slidedv | ★ 55 | 为幻灯片选择配色、图解和图片 | 视觉设计 |
| 05 | guizang-ppt-skill | op7418/guizang-ppt-skill | ★ 29,059 | 用杂志风或瑞士风生成网页幻灯片 | 风格生成 |
| 06 | baoyu-slide-deck | jimLiu/baoyu-skills | ★ 27,140 | 按大纲与风格生成逐页图片胶片 | 图片胶片 |
| 07 | frontend-slides | zarazhangrui/frontend-slides | ★ 31,678 | 生成动态 HTML 幻灯片，也可将 PPT 转网页 | 网页演示 |
| 08 | ppt-master | hugohe3/ppt-master | ★ 71,913 | 生成可编辑 PPTX，支持模板与原生元素 | 可编辑 PPT |
| 09 | scientific-slides | K-Dense-AI/scientific-agent-skills | ★ 55,603 | 按科研逻辑组织报告、图表与演示 | 科研汇报 |
| 10 | slide-quality | rhuss/cc-slidedv | ★ 55 | 用 12 项清单检查信息、字号与可读性 | 成稿检查 |

> ★ 为**所属 GitHub 仓库总数**（非该 Skill 单独计数）；按任务精选，非星数排名。图尾署名：**老付 x AI · 2026-11-01**

---

## 附二：图 2 全文转录（选型路线图）

> 标题：**先理顺内容 → 再选生成路线**（PPT 文件 / 图片胶片 / 网页演示，先分清）

**01 内容怎么讲？** 先确定你的内容目标，再选择对应的生成方向。
- 要逐页大纲 → `presentation-creator`
- 要说服听众 → `slide-deck-builder`
- 要控制信息密度 → `presentation-design`

**02 样式怎么定？** 先统一视觉方向，再选下面的生成方式。
- `visual-design` → 配色 / 图解 / 图片

**03 最后要交付什么？** 根据你的使用场景，选择合适的输出路线。
- 要继续编辑 PowerPoint → `ppt-master` → 可编辑 PPTX
- 要整页视觉胶片 → `baoyu-slide-deck` → 逐页图片 → 图片型 PPTX / PDF
- 要在浏览器里演示：
  - `guizang-ppt-skill` → 杂志风 / 瑞士风 HTML
  - `frontend-slides` → 动态 HTML / PPT 转网页
- 要做科研汇报 → `scientific-slides` → 科研结构与图表；按需选 PPTX / Beamer

> ⚠️ 图片型 PPTX，不等于文字和图形都能单独编辑。

**04 做完再检查** 再打开实际交付文件，核对内容、图表与版式。
- `slide-quality` → 信息密度 / 字号 / 层级 / 对比

> 文末提问：你更需要大纲、样式，还是可编辑 PPT？
> 署名：老付 x AI · **文档调研，未逐项实测** · 2026-11-01

---

## 附三：2026-12-31 核实补记（GitHub API 逐项核对）

| # | Skill | 仓库核实 | 今日 Star | 许可 | 最近推送 | 备注 |
|---|---|---|---:|---|---|---|
| 01 | presentation-creator | ✅ `mblode/agent-skills` | **281**（原文 178） | MIT | 2026-12-30 | `skills/presentation-creator/` 存在；仓库 2026-01-12 建仓，1807 文件，含 evals 与 references |
| 02 | slide-deck-builder | ✅ `SkillMedev/skills` | **31**（原文 20） | MIT | 2026-10-13 | `skills/slide-deck-builder/SKILL.md` 存在；该仓是 967 文件的**通用 Skill 目录**（每个托管 Skill 一份 MIT SKILL.md） |
| 03/04/10 | presentation-design / visual-design / slide-quality | ⚠️ **仓库名有误** | **56**（原文 55） | MIT | 2026-11-07 | 真实仓库是 **`rhuss/cc-slidev`**（无 d）；`rhuss/cc-slidedv` → **404 不存在** |
| 05 | guizang-ppt-skill | ✅ `op7418/guizang-ppt-skill` | **31,915**（原文 29,059） | ⚠️ **AGPL-3.0** | 2026-10-30 | HTML 幻灯片 + WebGL 预览；**非 MIT** |
| 06 | baoyu-slide-deck | ✅ `jimLiu/baoyu-skills` | **28,872**（原文 27,140） | MIT | 2026-11-20 | **本机已装**（v1.117.4） |
| 07 | frontend-slides | ✅ `zarazhangrui/frontend-slides` | **35,344**（原文 31,678） | MIT | ⚠️ 2026-06-23 | 已 6 个月未更新 |
| 08 | ppt-master | ✅ `hugohe3/ppt-master` | **87,887**（原文 71,913） | MIT | 2026-12-31 | **本机已装**（且已改造为「7 子 skill 路由 + 5 阶段编排」总入口） |
| 09 | scientific-slides | ✅ `K-Dense-AI/scientific-agent-skills` | **62,276**（原文 55,603） | MIT | 2026-12-28 | 仓库 177 个科研 Skill，含 beamer 模板与 PPT 设计指南 |

**核实结论**

1. **10 个 Skill 全部真实存在**，只有 **`cc-slidedv` → `cc-slidev`** 一处拼写错误（图中写的仓库地址 404）。
2. **★ 是仓库总数不是单 Skill 星数** —— 原文自己标注了；因此 `cc-slidev` 三个 Skill（★56）和 `mblode`（★281）看着"小"，是因为它们是**多 Skill 集合仓**，不是冷门。
3. **许可唯一需要注意：`guizang-ppt-skill` 是 AGPL-3.0**（其余 7 仓均为 MIT）。若未来要在客户闭源交付物里引入其代码，需按 AGPL 处理；**只当"提示词与工作流"参考则无碍**。
4. **原文自陈"文档调研，未逐项实测"** —— 引用时不能写成"实测好用的 TOP 10"，只能说"社区检索到的 10 个专项 Skill 清单"。

### 与本机已有 PPT 技能栈的对照（2026-12-31）

| 原文 TOP 10 | 本机状态 |
|---|---|
| 08 ppt-master | ✅ 已装（`skills/ppt-master`），且已扩为「需求路由 + 5 阶段编排 + 标准 7 件套」总入口，下挂 `ppt-skills/`（consulting-deck-os / editable-architecture-ppt / education-training-deck / knowledge-to-deck / ppt-production-engine / ppt-quality-review / image-to-editable-ppt） |
| 06 baoyu-slide-deck | ✅ 已装（v1.117.4）；同族还有 `baoyu-infographic` / `baoyu-comic` / `baoyu-cover-image` |
| 03/04/10 cc-slidev 三件套 | ❌ 未装 —— 但**已有等价物**：`ppt-skills/ppt-quality-review`（成稿检查）、`diagram-generator`（图解）、`mck-ppt-design` + `elite-frontend-design`（视觉方向） |
| 01 presentation-creator | ❌ 未装 —— 本机 `ppt-master` 的「需求 → 选题」阶段已覆盖逐页大纲 + 演讲备注 |
| 02 slide-deck-builder | ❌ 未装 —— 本机 `ppt-skills/consulting-deck-os` + `knowledge-to-deck` 覆盖"结论先行式"论证结构 |
| 05 guizang-ppt-skill | ❌ 未装 —— ⚠️ AGPL-3.0；能力上与 `frontend-slides` 重叠 |
| 07 frontend-slides | ❌ 未装 —— 本机 `elite-frontend-design` / `remotion-best-practices` 可覆盖网页型演示 |
| 09 scientific-slides | ❌ 未装 —— 本机无科研汇报刚需；且 `ppt-master` 已支持 Beamer 模板 |

> 📌 **结论**：原文清单的价值不在"再装 8 个"，而在**它给出了一条选型判据**——
> **先内容（大纲 → 叙事 → 信息密度）→ 再样式（配色/图解/图片）→ 再定交付形态（可编辑 PPTX / 图片胶片 / 网页）→ 最后成稿检查**。
> 这条四段式正好可以反过来检查我们现有 `ppt-master` 的路由是否覆盖完整。
