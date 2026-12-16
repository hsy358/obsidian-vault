---
title: "AI 画的 CAD 图纸，终于能拿进 AutoCAD 改了"
author: "太阳鸟的AI宝藏库"
publish_date: "2026-11-29 23:02:33"
saved_date: "2026-12-16"
source: "wechat"
url: "https://mp.weixin.qq.com/s/iFQmSDJ_oAaA18ImbuTooQ"
---
# AI 画的 CAD 图纸，终于能拿进 AutoCAD 改了
![](https://mmbiz.qpic.cn/mmbiz_png/cMWCibqGeGWYrkPVwvYh844HlBicWMLRx8hINaOfu9JgktRG1KY1Y1OsrF7GT6PT3ZpZn8pHKAjBzmSEgMUKVdxljEDqSUtM8Pp3WYpTkWtiaQ/640?wx_fmt=png&from=appmsg)

大家好，我是太阳鸟！！

AI 画图的工具这两年出了不少，但我一直没见谁敢把它用在工程制图上。原因其实很简单：画着玩的东西，错了重生成一张就行；工程图纸差一毫米，加工出来就是废件。所以网上那些 AI 出图，给你的大多是一张好看的图片，工程师拿过来什么都干不了。

前两天我在 GitHub 上看到一个叫 OmniCAD 的开源项目，专门冲着这个问题去的。它不追求「AI 帮你出一张图」，它要的是 AI 画完之后，交到你手里的东西能直接进 CAD 软件，继续往下干活。

![](https://mmbiz.qpic.cn/mmbiz_png/cMWCibqGeGWaEPcUnY6ib51MMtiabQFb9Zq9HHVwV05XSUhTw8vZIEnibwoQfAJ2XBMzHqMcBBibAnB8hS0mic9NsicnsnsETNlWS9Dnr6cnz6WlOg/640?wx_fmt=png&from=appmsg)

▲ 项目演示：真实 DXF 几何的动画回放，不是 AutoCAD 实时录屏

01  交出来的不是图片，是能一根根改的图

具体说，它输出的格式是 DXF，二维工程图的通用交换格式。也就是说，AI 画出来的轴、法兰、墙线、门窗、尺寸标注，都是有图层的真实图元，你在 AutoCAD 里点开，每一根线都能选中、能改、能标。纯 DXF 的流程连 AutoCAD 都不用装，Python 环境就能跑；如果你装的是 Windows 完整版 AutoCAD，它还能直接出原生 DWG 和 PDF。

![](https://mmbiz.qpic.cn/mmbiz_png/cMWCibqGeGWYPMgqGFhamib1JYuLib51Hygt3JePmDH7aFYhnuuggQ4ozAnwITf5nfHlqdkY8Q8mpj3yjVw4WS8aUFkjnDiaLWVCbzslFtibfReA/640?wx_fmt=png&from=appmsg)

▲ 阶梯轴工程图：仓库公开的 AutoCAD 2023 原生出图案例

这一点是我觉得最实在的：AI 出的东西第一次接进了工程师真实的工作流，而不是停在「你看，AI 画的」这一步。

02  真正值钱的，是它把「验收」做成了流程

但真正让我决定写它的，是另一件事。

AI 干活最大的坑，是它自己觉得对。图看起来标注齐全、线条漂亮，你肉眼检查八遍也发现不了第三段轴径和标注数字对不上。人画图会手抖，AI 画图会「自信」。这个项目把检查这件事做成了流程里的硬环节，我叫它验收，它自己叫 OQA，本质是一样的：图不能靠「看起来对」通过，得拿实测数据说话。

画完之后它去量几何，实体坐标、长度、半径、闭合，实测值和标注显示值对得上才算数；改图的时候做差异检查，确认 AI 没有手滑伤到不该动的图元；交付文件绑一个哈希，审查过的版本被偷偷改过，旧证据就自动作废。连出图都不只打一次，同源图纸打印两遍做对照。

![](https://mmbiz.qpic.cn/mmbiz_png/cMWCibqGeGWYYYZZoyv1wUliaoSBbFgdn5ccelqMibObhZ7xUicyZBx28Q6LcoGy0hn7HcnqyE4rT4gm81r4D8PG7vnZlmCJBVB8yMJso9zdmVY/640?wx_fmt=png&from=appmsg)

▲ 证据驱动的验收逻辑：实测几何与要求比对，不合格不放行

我的看法是，这一步比画图本身重要。这半年我看过好几个同类项目，思路都是让 AI 写完代码、画完图之后「自我检查」，但提示词里的一句「请仔细核对」约束不了任何东西。把验证做成带证据的流程环节，几何数据、哈希、验收记录都落下来，不合格就是过不去，这才是 AI 干活从玩具走向生产的分水岭。上个月写过的那个把 AI 代码做成形式化验证的 skill，跟它是同一条路，只不过那条路在编程，这条路在制图。

03  普通人拿它，能干的其实是三件事

我的判断是三类场景。学生和刚入行的画作业图、练习图，给它一张参考图加关键尺寸，出来的就是能交的 DXF，省掉从零描线的功夫；工程师复绘标准件、画轴类法兰类零件图，参数明确的活儿它接得住，仓库里放了带参数复现的阶梯轴和法兰案例，机械、土木、建筑、食品工艺、车间布置五类图纸都写了对应的验收规则。

![](https://mmbiz.qpic.cn/mmbiz_png/cMWCibqGeGWb79yIB27BEON8YrTIcE0xzxdmJ0VyV6Ima8N1DE7nhK5xVU7QQNTdlYD00YeskZVLN5kVaQLWTYpibMXWTx4w7K5J9xgFoEC6w/640?wx_fmt=png&from=appmsg)

▲ 凸台法兰工程图：仓库公开的第二个 AutoCAD 2023 原生出图案例

第三类是改旧图，限定范围内的 DXF 修改和差异检查，改完还告诉你动过哪里。它对自己的边界划得很清楚：参数模糊、需要它自己拿主意的设计活儿，它会让你先把方案和参数补齐，缺数据的时候不擅自编数字。这一点在 AI 工具里少见，多数工具恨不得承诺自己什么都能干。

04  想试的门槛，以及必须先说清的边界

项目是 MIT 协议的开源仓库，配合 Codex 这类支持 skill 的 AI 编程工具使用，装一个独立的 Python 3.10 以上环境，把 SKILL.md 放进工具的 skill 目录就行。纯 DXF 流程零依赖 CAD 软件；要出 DWG 和 PDF 才需要 Windows 版 AutoCAD，官方在 2023 版上做过实测，其他版本没验证过。星数昨天是三百上下，还在早期，文档是中文的。

最后得把丑话说在前面。这种工具再好用，它也是绘图辅助，替代不了工程设计。它自己的定位表里写得很明白，从零做方案、结构计算、规范审查这一层，明确不在能力范围内。更要紧的是行业规矩：真正用于施工和生产的图纸，必须经过注册工程师审核签章，这条线 AI 替不了，也不该替。我建议的用法是把它当那个不用睡觉的绘图员，重复描线的活儿交给它，判断和签字留在人手里。

AI 画图这件事，从「给你看一张图」到「给你一份能接着干的活儿」，中间隔的就是验收这道关。这个项目把这道关修上了。

项目信息卡

项目：Haruhi764/OmniCAD-Skill ｜ 定位：给 AI Agent 用的二维 CAD 绘图 skill规模：星标约 273 ｜ Fork 40 ｜ 建仓 2026-11-19协议 / 环境：MIT ｜ Python 3.10+ ｜ 纯 DXF 流程不依赖 AutoCAD原生出图：Windows AutoCAD 2023 已实测；其他版本 / LT / macOS 未验证能力边界：L1–L2 推荐；L4 探索；L5（独立设计、结构计算、规范审查）不适用

---

> 🔗 **AI 深度解读**：[OmniCAD-Skill —— 证据驱动二维 CAD 制图与验收（OQA 三层证据 × 哈希绑定复核 × 交付物泄漏扫描）与德勤落点](../AI-Agent-研究/2026-12-16%20-%20OmniCAD-Skill%20-%20证据驱动二维%20CAD%20制图与验收（OQA%20三层证据%20×%20哈希绑定复核%20×%20交付物泄漏扫描）与德勤落点.md)
> 仓库实读核实：MIT / ★500 / 98 文件 / 有 CI + 43 项离线测试 / 验收引擎**零模型调用** / 复核证据绑 SHA-256 / 正式图纸「内部备注泄漏扫描」。
