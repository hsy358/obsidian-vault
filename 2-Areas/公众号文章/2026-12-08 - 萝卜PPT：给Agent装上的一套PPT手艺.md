---
title: "萝卜PPT：给Agent装上的一套PPT手艺"
author: "善忘技术夹"
publish_date: "2026-12-08 08:17:42"
saved_date: "2026-12-14"
source: "wechat"
url: "https://mp.weixin.qq.com/s/7M0ILlKIT0sx334Fo_QrVg"
---
# 萝卜PPT：给Agent装上的一套PPT手艺
做 PPT 这件事，我最烦的不是排版，是"改不动"。

交付一份 PPT ，对方说"第三页那个图不错，其他不动"，然后你打开文件发现文字全是图片，表格是画的，双击报错。那种感觉就像别人拿胶带把你的方案贴在墙上——看着整齐，撕下来就是烂的。

所以当我在 GitHub 上翻到 zhouwei713/luobo-ppt 的时候，第一反应不是"哦又一个 AI 生成 PPT 的工具"，而是：这个作者把 PPT 这件事里那些"说不清但很烦"的规矩，写成了代码。

它叫萝卜 PPT ， MIT 许可，版本号走到 2.9.0 。

## 它不是软件，是一份写给 Agent 的手艺

这点得先说清楚，不然容易误会。

luobo-ppt 不是一个 exe ，不是一个网页服务，仓库根目录放的就是 SKILL.md 。你没法双击它打开什么。装法是把它塞进 Agent 的技能目录：

npx skills add zhouwei713/luobo-ppt

或者 clone 到 `~/.claude/skills/luobo-ppt`、`~/.agents/skills/luobo-ppt`、`~/.gemini/skills/luobo-ppt`、`~/.cursor/skills/luobo-ppt`，也可以直接跑 `bash install.sh`（ Windows 那边给的是 install.bat 和 install.ps1 ）， Claude 桌面端还能直接上传 ZIP 。

装完之后， Claude 、 Codex 、 Gemini CLI 、 Cursor 、 Copilot 都能用。你跟它说一句话，它开始干活。

这个设计的聪明之处在于： PPT 的难点从来不是文件格式，是审美和判断。把格式这层交给 python-pptx ，把"这页要不要用漏斗版式"交给 Agent ，两者分工。脚本干确定性的活， Agent 干需要脑子的活。

依赖也不复杂，装之前先看一眼： Python 3.8+、 python-pptx 、 Pillow 、 numpy 、 lxml ，再加一套中文字体。 LibreOffice 是推荐的，不是必须的。`python3 scripts/setup_check.py --install` 能自动把该检查的都检查一遍。

## 两条路，一台引擎

它干两件事，路线不同，引擎是同一台。

一件是从零生成。你给它一个题目、一篇文章、一份口播稿或者一个大纲，它先写结论式标题和口播备注，再排版、配图、加动画。文章转 PPT 的时候，它会先出一版只有标题的"幽灵稿"让你确认——这个设计我很喜欢，因为改标题比改排版便宜十倍。

另一件是照参考图美化。你给它一份朴素的 .pptx ，再给一张参考图，它把原文一个字不改地搬进统一的配色、版式、图标和插画。

看起来是两件事，实际上共用同一套设计引擎。 deck.json 存每页内容， style.json 存风格，两个文件合成 plan.json 做版式规划，然后出插画、组装原生 pptx 、渲染预览、自动检查、五维自评，再交付。

脚本负责确定性的活， Agent 负责理解内容和审美判断。这条分界线划得很干净，这也是它能同时吃"从零做"和"照着改"两种活的原因。

![](https://mmbiz.qpic.cn/mmbiz_png/giaZ5wiazUJx7YjAf6GX2jHJnRrJW7RSLFqMzIwsc75dAnwP35aTL9JibDmLAh3rdzmWSn8vxuTak3pdprByQGwZOTpWIciaONyxXK2Bpk2hiah4/640?from=appmsg)

换句话说，你不用挑"生成器"还是"美化器"，装一个就够。这点上比很多分家卖的东西省心。

## 一个字都不能少

这是我最想聊的部分。

美化时最怕什么？ AI 顺手帮你"优化"了措辞，删了一个限定词，多加了一句总结，看起来更顺了，其实是你同事明天要背锅的东西。

luobo-ppt 的做法是：动笔之前先把原稿每段文字存一份，改完逐页核对，少一行字就报错，并且点名哪页哪句。不是给人看的提醒，是直接失败的检查。

比这个更狠的是容量约束前置。每个版式都标了容量——漏斗最多 5 层，每层说明不超过 26 个字。超了，在大纲阶段就提醒你，而不是排到一半发现第 7 层糊成一片。

自动检查那边管硬伤：丢字、溢出、字压页脚、对比度不够、强调色用过头。查完再做五维自评——统一、层级、细节、传达、节奏。

没装 LibreOffice 也能自检。它按排版数据直接画每一页， 12 页大概 10 秒。你就当有个特别较真的同事替你先把稿子看了一遍。

说实话，这些约束在别的 AI PPT 工具里我是没见过第二份的。大部分产品做的是"生成完给你看"，它做的是"生成完先自己拦自己"。这个区别不小。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/giaZ5wiazUJx4FsGRCuBJWOf4fxNoIlt6u0uyX0KYPEIFFDuGPWQl1qSkgnVJ88Zv27ImebAk4OicMZ6LWSjgsO1C9Dj70Cq7v4yeibwUONJxEo/640?from=appmsg)

## 14 套风格，和换装逻辑

风格是有名字的，可以直接报：薄荷清新 mint-fresh 、商务蓝 business-blue 、暖橙活力 warm-orange 、深色科技 dark-tech 、雾紫柔和 lavender-soft 、纸感手记 paper-notes 、黑金述职 black-gold 、几何色块 geo-blocks 、钴蓝字体 cobalt-type 、黑灰荧绿 ink-lime 、蓝粉柔雾 pastel-mist 、蓝线发布 wave-launch ，一共 14 套。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/giaZ5wiazUJx7tS78qRP48rlH6WTtRAg1kLO6tmqxicVMAYnBB4dB6fGFF4F8N4v1Zp7ic6tQ33FpKwc2icDRXgicNDAGaO4SHia1InFaic5ue7H7uU/640?from=appmsg)

有意思的是，就算你一个模型都没配，它也能跑。背景、装饰、插画都有程序化画法。要配图的话， Agent 会先问你一句：现场接个生图模型，去公开图库搜实拍图，用你自己的照片，还是程序化插画？

这个提问本身就挺体面——它不替你乱选。搜图也只收能商用的， CC0 、公有领域、 CC BY 、 CC BY-SA ；配了 key 还能用 Pexels 、 Unsplash 、 Pixabay 。照片按图位裁好加圆角投影，需要署名的单独列一份来源清单。

单张生图失败也不至于整份崩，它会自动退回程序化插画。这种降级设计挺重要——不然你等了半天模型，拿到一张空白页。

别的细节也能看出用心。公式：高中数学导数复习课那种原稿， 12 个公式编辑器公式在 LibreOffice 里全空白，它会转成普通文字公式，换个软件照样看得见也能改。公司模板：给 .pptx 或 .potx ，母版上的 logo 、色条、页脚每页都在，内容只排在让出来的位置，红色封面和深色模板会自动换成看得清的字色。动画：翻页统一淡入淡出，口播卡片、步骤、数据点一下出一条，标题和背景始终在页面上，汇报类默认只翻页。

产出是可编辑的原生文件——文字是文本框，表格是真表格，图表是 PowerPoint 原生图表，双击就能改数据。 PowerPoint 、 WPS 、 Keynote 都能打开。

它本质是 skill 不是 exe ，能力跟着 Agent 本身走。你用个半吊子模型带着它，效果就是半吊子的。

"一个字都不改"说的是机制设计——逐页核对加报错，是一道拦门，不等于每一份 PPT 都能美化到惊艳。好看与否，跟参考图本身给得好不好也有关系。

依赖也是真的： Agent 得能执行命令、能装 Python 依赖，最好有 LibreOffice 。这些不齐，装完可能就跑不动。

我把这些摊开讲，不是泼冷水，也不是唱衰。工具的价值本来就在边界清楚的地方——知道它什么时候能顶事、什么时候别指望，它才真的能顶事。

想试试的话，先拿一份自己最烦的旧 PPT 喂给它，让它照一张你喜欢的参考图美化一版，看看那个"少一个字就报错"的检查会不会拦下你。

项目地址： https://github.com/zhouwei713/luobo-ppt
