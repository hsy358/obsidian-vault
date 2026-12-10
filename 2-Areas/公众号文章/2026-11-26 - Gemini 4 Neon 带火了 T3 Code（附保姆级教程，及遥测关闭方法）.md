---
title: "Gemini 4 Neon 带火了 T3 Code（附保姆级教程，及遥测关闭方法）"
author: "AI技术小飞"
publish_date: "2026-11-26 19:53:30"
saved_date: "2026-12-10"
source: "wechat"
url: "https://mp.weixin.qq.com/s/C1Ga6TKK8_IN3NACv-vjtg"
---
# Gemini 4 Neon 带火了 T3 Code（附保姆级教程，及遥测关闭方法）
上周 Gemini 4 Neon 发布后备受好评，但官方自带的 Agent 工具 Antigravity（反重力）太难用了。大家试了一圈发现，体验 Gemini 4 Neon 最好的，竟然是一个叫 T3 Code 的开源软件。

T3 Code 本身并不是一个独立 Agent，它是用来统一管理多个 Agent 的工具，像 Codex、Claude Code、Antigravity、Pi 等都可以接进去。你可以在一个会话里，随意切换多个 Agent 的不同模型使用。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzxY4micXJE2uQbaCeYGiapYicLbkeZ65YqPhrN9eMSk6lDFDzjLGIutkdqiazfvHcSDkgbUuq9AMWgWUDu7pMnYzr5mvxBXw24vSDE/640?wx_fmt=png&from=appmsg)

而且它走的不是反代那种违规的野路子，而是直接调用这些 Agent 官方的 CLI 工具。谷歌 Antigravity 的工程师 Patrick 还专门出来做过说明，这种接入方式是合规安全的。

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzw9gPfGhibMZibV5pmdVV97ENlgerqnibh104w9Y4gjichGjAFBUjcuruhziccJDDdtTTvNlj5KWCiaaYOdGVqbXRicTT77sU6CfInf9Q/640?wx_fmt=png&from=appmsg)

不过，真正让 T3 火出圈的，是项目的维护者 Theo 最近两天和中推科技圈的论战，以及后面牵扯出来的遥测风波。

我这两天研究了下 T3 Code 这个项目，也梳理了下 x 上的讨论。

我的结论是：**T3 Code 不错，Theo 这人不行。**

收集遥测数据根本就不是什么大事，开源社区并不盲目排斥遥测。这个比其它商业软件里，那些多到令人咋舌的埋点数据，已经好太多了。

而且开源软件的代码都是透明的，会有其他开发者监督。T3 Code 这次遥测的问题就是咱们中国的开发者发现的，算是给骄傲自负、满嘴脏话的 Theo 一记响亮的大嘴巴子。

挨锤之后 Theo 也老实了，连夜修复了最严重的问题，新版本也已经发布了。

所以我们还是回到这个开源项目本身吧。下面我会从四个方面来聊聊：它能解决哪些高频痛点、怎么安装及添加Agent（保姆级教程）、几个常见使用案例，以及怎么在 T3 Code 里彻底关闭遥测。

## 高频痛点

在我看来，T3 Code 能解决下面三个 Agent 使用中的高频痛点。

**第一个是，会话交接。**比如我在 Codex 做项目时，写到一半恰好遇到额度不够了，想切到其它 Agent 接着干，怎么把之前的会话内容同步过去一直是个大问题。在 T3 里就没这个烦恼，因为在一个会话中，你可以任意切换不同的 Agent 继续当前任务，它会自动生成一份交接文档，像下面这这样。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzzvuk8rcibaCfibib6T5gobk6I6yz46SJKS2IraEQV0vE69jDEOmF1ch2yWVjLAGBSVvicczwaDiclHuvesmUhEibBibon5bK8zZm8A4g/640?wx_fmt=png&from=appmsg)

**第二个是，让不同 Agent 的模型，同时独立执行同一个任务。**我们日常用 AI 时可能会有这样的疑问：我这个需求那个模型干的更好、怎么直观对比？在 T3 里，你可以把同一个提示词一次性发给多个模型，让它们各自在独立的沙盒环境中同时跑，方便你最后挑选。**这个案例我会在后面的“使用案例”中做重点说明，也是保姆级的，跟着一步步来就行。**

**第三个是，不同 Agent 之间可以互相委派任务。**我之前经常做的一个操作是：先让 Antigravity 里的高级模型（比如 Gemini 4 Neon ）去做方案设计这种需要动脑筋的活，输出一份 html/md 的方案文档。然后我再切到 Pi 里面，让我的本地模型（比如 Qwen3.8-27B） 按这份方案去执行。现在在 T3 里，我只需要说清楚谁去做方案，谁去做执行就行了。这个“使用案例”中也有，它很简单，你一看肯定就会了。

## 安装及添加Agent

**安装：**

软件大家去 github，或者官网直接下载就行了，我这里为了通用直接用官网了。

https://t3.codes/

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzwd2qQ98vaAt8YpKXQ7jTBkTczCrTSvh5P5hDz0JCTicUFy08fBOfd2eHOYke6ZcXxQsIxQnqM5h9fGNAxT3KdCUlyzpHBA4Ow0/640?wx_fmt=png&from=appmsg)

软件第一次打开是下面这个页面，这里我们先不做设置，直接点 “Start” 进去。

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzzt3chglTMMVvU4C52fic0ZVQpiaCXKmohlfa0HXUGgClsja1LJ4CGw77es9muQ1Q2ricbib51pODyNGosNJIJ4XNGJaiczO1BCwffM/640?wx_fmt=png&from=appmsg)

进去之后，点左下角的“设置” 按钮，在 “General” 页面下，拉到最下面先把语言设置成中文，方便后面操作。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzxF1Kwaib33qEb3ZbJAyLomeMt1AJn7NdblhZTkOLNWQWVklvFEC4ypXibEhWkpo3PyWtZUkroJ5CaEkkuDWRjbnDqB9Syx0t97Q/640?wx_fmt=png&from=appmsg)

在下面的“智能体提供方”这里，可以添加接入哪些 Agent。我这里因为之前在本地装过 Codex 和 Claude 的 CLI，T3 识别到后就自动接进来了。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzwROLhmwBvHlNl0d2mIVicq2Unibqcu38QpLBsf8rjBBmEl4lpkjxBozmjNgvicmM4Kbibc0FqqxZEO8WpqJnSvERkBWSP4AAC3jKc/640?wx_fmt=png&from=appmsg)

Codex 这边还有点问题，是因为 CLI 路径识别的问题，你的电脑上要是也装了 Codex 应用，应该也会出现这个问题。把下面这个路径复制到下图红框中“可执行文件路径”哪里就行了。

/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzx57ZBZXDicKhSv4Vt0ZQXucFrV65yJQgVCSx0ZAOyUYo49LUvWcLk8ovU4x4EHZNg6cgGCrYu2Oq9Gwx6cDvfjyrePibNmZI2qw/640?wx_fmt=png&from=appmsg)

我这里是 Mac，你如果是 Windows，看是否也会碰到这个问题，可以让你的 Agent 帮你找找。

**添加Agent：**

下面我用接入 Antigravity 详细说明下，其它的 Agent 也都大同小异。

第一步：在上图的页面里点击“添加提供方”，弹框里选择 Antigravity，一直点“下一步”。

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzxRYxGt52aEzr2KVXWtrvhupm04XZyMbArBCDxdXcJdsj8w98R7wMVm5T0HnBzbPr4m3jJDguB6kUzfm6s3r7h6wbOPJvfV668/640?wx_fmt=png&from=appmsg)

到这个页面点“添加实例”，注意登陆方式是“Google账户”。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzwfv8BR02gaf3WLibEl8gk4K6GHH4GC2B3DwQnL8sgEyicrU56zn0BXslGT7QVRmibG9I9rFiaFyIPDZXrErVicA0bv8SLiasLZYKupw/640?wx_fmt=png&from=appmsg)

第二步：回到“添加提供方”页面，点“安装 Antigravity”，它会安装对应的官方 CLI 工具。

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzxrwI0y3zmvzGYwbO8DFRkxMFx5q04VVzMibwfh1wKzIcJf2fcp8MnC8rDHJlkH26owHraUn2tMo9jL2yFrTUdbdKrTOYsMniaBQ/640?wx_fmt=png&from=appmsg)

第三步：点“登陆”，它会跳转到浏览器上，需要你完成谷歌官方的登陆操作，再返回就可以了。我后面又添加了 Cursor、Pi、OpenCode 的也都差不多。

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzyBWVUYibtvrZHLPfbCktjw3xdKwtWH3SyanlY5ejuNiaicWGsfRYHgDaboUiclekb6VxU0Mbdxmxy5mqXK9vsTAE7R0VtK6o2BGz0/640?wx_fmt=png&from=appmsg)

弄完可以新建会话做个小测试，看 T3 是不是真的调起 Agent 执行的。我测试时选的是 Antigravity 里的 Gemini 4 Neon，我去任务管理器里看了下，确实也有对应的进程。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzxibPMb7AtKHBfQwqMZ9dPd9rjNfBib81YckBg06QxeGnfGZYunU4xhewCEF1kNd1JcDBicz6lIaNjgk3UcKWY0PrmWvDMMADxzbM/640?wx_fmt=png&from=appmsg)

## 使用案例

我这里分享两个上面“高频痛点”提到的案例，它们也是我平时经常用到的。

**一、不同 Agent 的模型，同时独立执行同一个任务。**

这个稍微复杂些，它要求必须是 Git 项目才行，搞开发的应该对这个比较熟悉。不过T3 的会话页面上有专门的操作按钮，能直接对当前文件夹“初始化Git”，所以这个能力也不是程序员专属的，一共点两下就行了。

我下面全流程演示下把一个普通文件夹变成 Git 项目的过程，即使你不太懂技术跟着走一遍估计也就明白咋回事了。

**第一步：**添加项目

点软件主页面左上角“文件夹”这个图标，再点下面的“添加项目”。

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzwMog1khIw1eLj0MI4zzSicUicDsEEibR2bFGpXa7eY20X1dFCCozGicK7tCf41XALR3rA31EbM2XhXiajdY21uL3wpN3GOLXbE68hA/640?wx_fmt=png&from=appmsg)

然后在弹出框里，选择 “新建项目/本地文件夹“。后面两个搞开发的应该清楚，这里就不解释了。我这里选的是之前建好的一个本地文件夹“t3_test”。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzwMkyzibKfDsicIicTdVtYHRNcwBmZTASRVcBtbcxHSnH28Rs2gicwCxhINlDbXyYbgaicT5AVYlv3eic2jUmmnuibicV5HLiaIzib0mgGqY/640?wx_fmt=png&from=appmsg)

**第二步：**初始化 Git 项目

回到主页面之后，点会话右上角的 “初始化Git”，先把它变成一个 Git 项目。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzx7xur6WzicKjpN5DLqTgEEP84DHFUkJ0UWErOABibmQmVkfkTg8x9eW079ZR5lLSSN0Mz5yNFeaAldPL7ibnrqEByEPcuCibYu1DE/640?wx_fmt=png&from=appmsg)

然后再点“提交”，它要求先提交一次。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzxZ5cheMOQhk2dlphfW62Wtq8TF8mrjPdHUuyYWxib8IZjllYUCicW8mSmlqUJSWxOdfqoIUxSfrnH6hoib0JjFnpTf7Mmtbv3ibb8/640?wx_fmt=png&from=appmsg)

或者你在 T3 里打开右侧边栏，选择**终端**敲一下下面的命令是一样的，它会完成 Git 初始化和提交。

```
git init && git add -A && git commit -m "init"
```

**第三步：**选择“新工作树”

在聊天框下面选择“新工作树”，这样你选择多个模型做同一个任务时，T3 会给每个模型新建一个单独的 git worktree，也就是独立沙盒环境。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzwMVHyLgPTwAqzLXyj72uxY8sPr8xxoRrdrLL6mpHa6fFnvrhwKyGKuGSONodcibva3tPMgJDDxes6TwOSzRdzk2wTZCPDJmbic0/640?wx_fmt=png&from=appmsg)

上面三部弄好，就可以选择多个模型去干活了，选模型的时候要按住 Shift 键，然后点选多个模型。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzyRlIm85iaPrhAxWd954qdoJ8d30pCCrGfWJ9QF1HPGQF6sPubLNgXDl2d0PBLCZnHodRJNt3dGJniaS22XlJYgRJ6IG50ibmsABA/640?wx_fmt=png&from=appmsg)

我下面拿个 “番茄钟心流工作台” 的例子演示下，这个前段时间不少人在玩，可以帮助提升专注力。

提示词：

```
请在单个 index.html 中制作一个极简高颜值、带拟物微交互的「番茄心流工作台（Pomodoro Flow Workbench）」Web 应用，包含以下三个联动模块：1. 拟物化 3D 机械旋转番茄钟（核心视觉中心）：- 外观还原经典发条式红番茄计时器：饱满的亮面正红色番茄造型（带立体高光、阴影与顶部的翠绿色立体番茄蒂/叶子），从中间水平分为上下两个半球；- 上半球边缘正中有一个醒目的白色倒三角指示箭头（▼）；- 下半球表面有一圈随透视弧度排列的白色环形分钟刻度尺（0 - 55 分钟，每 5 分钟一个大数字如 15、20、25、30、35，中间带精细的 1 分钟小刻度线）；- 交互与动效：支持鼠标直接左右拖拽番茄下半球来“拧发条”设定时间（拧动时用 Web Audio API 合成清脆的机械齿轮咔哒声）；倒计时运行时，刻度环平滑匀速转动，同时配套数字倒计时显示、专注/休息状态切换及到点机械打铃声。2. 纯 Web Audio API 环境白噪音调音台：- 无需外部音频文件，纯代码实时合成并支持同时混音：雨声、木柴篝火噼啪声、咖啡馆环境音、以及机械钟表轻微的“滴答”白噪音；- 每个音轨配独立音量滑块与动态 SVG/Canvas 实时音频频谱波形可视化，开启番茄钟时可联动自动播放背景音。3. 今日三件要事（MIT）卡片：- 支持拖拽排序、勾选完成时的粒子撒花动效、以及点击某个任务将其设为“当前番茄钟正在专注的事项”（并统计该任务已消耗几个小番茄图标 🍅）。整体 UI 采用苹果风精致质感，布局舒展美观，顶部配有一键切换「暖阳日间 / 沉浸暗夜」主题的丝滑过渡动画。请输出完整、无省略、双击即可在浏览器直接运行的单个 index.html。
```

发送完之后在主页面右下角可以看到，有两个任务同时在执行了。

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzwx441U1BCic8evzvTn6IFbrjV79MicvGUCich29u27L4Gy0ibeJkXVezKY6uB30CNkcoetMAToITniargibLDhWiczHDp1YTtY6vR3oo/640?wx_fmt=png&from=appmsg)

做完之后，点击会话里的 index.html 文件，就会在 T3 Code 的右侧边栏自动打开。

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzwg00ZoGN6FtRUeDPEvuSMCPrNibNKEtOwWzEQdF4VE8Rl14iahBlHq7I2DPd9crowLGv7GOmPpPFXNiazkBIIfNq7e9ysrS4BFfE/640?wx_fmt=png&from=appmsg)

Gemini 4 Neon 做的：

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzzVXziaO9EpFVSJpd5mSdxzthsaghSJvxSFETNibWZ0UuVYfiakx07cEyycq6CBrtiaXzHnbtUyZiaqkEibvw0Kfg7QAvlNjxDWPbBWQ/640?wx_fmt=png&from=appmsg)

GPT-6.2 Sol 做的：

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzx3utj8ibjvficzIeesxc3icUcXoe1Al7llmOpTN3qFNVvUKrEf970kyibKTr9PnCp5m87MquJcZKmSI1XYI5STrrQRSow3ot1E1eI/640?wx_fmt=png&from=appmsg)

你可以只留下在自己喜欢的，直接在需要留下的那个会话里发给它：

```
把这个分支合并到本地的 main 分支
```

这样之前新建的“t3_test”文件夹里就有这个 html 的文件了，然后把不想要的那个删掉就行了。

对于开发人员来说，如果你这个本身就是远程 github 仓库的项目，修改完代码，会话右上角还有个提交、推送并创建 PR 的功能。

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzwzBdACAlLzHUnYOQtw9WhaQV5ogBO5BmGsiblECGF0KpPs6Jt9N8rlKOnaQxKtFDwKbHLRPjkAgwiaY9AXePHNnBe3cGbjA79EE/640?wx_fmt=png&from=appmsg)

下面再说下第二个使用案例，也就是前面提到的“高频痛点”里的第三个。

**二、不同 Agent 之间互相委派任务。**

这个简单，用自然语言描述，把话说清楚就行了。我还用上面的 “番茄钟心流工作台” 举例。

比如会话主模型我选的 Antigravity 里的 Gemini 4 Neon，负责执行的模型不用选，在提示词里写清楚，让那个 Agent 里的模型干就行了。

```
帮我简单制作一个 “番茄钟心流工作台”，你只做方案设计，执行交给 Pi 里的 Qwen3.8-27B-UD-Q4_K_XL 去干。
```

T3 会自动编排需要那个Agent 执行，你坐着等结果就行。

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzwR8zACSqk5fQ4SMlJ5LL0McBazwichkHlKYnM4DlC347icQ1fZKEbaC0tSuPVhER6ic817OM4Z7AhUjtEkDfSRTAFq73W822Eyv0/640?wx_fmt=png&from=appmsg)

活动管理器，Pi 进程已经被 T3 启动了。

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzxlnaic4cB8xVp5mDNib2R7eCNTNKNiaX4rDYXK7n8dJ21WfnIVNBr6tOic88Pr7tMXicJsr0uFYYtnFmLMqibbngGIUuEtsbbZibRniaU/640?wx_fmt=png&from=appmsg)

我这边也从模型部署软件的后台看了下，Qwen3.8-27B-UD-Q4_K_XL 确实在跑了。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzxXJgdtgln6XUNXrhg9Tja6YKWicGxR7GSMp1OHzsnYSCXOKBXakxmQZX2G9NZCN1qXfKkR6iaSRp5kJEdxmuDqqyaF4ELjxXeh8/640?wx_fmt=png&from=appmsg)

最后成品：

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzxmXSsbT5u7yz2A2mTqd7dg8rGZSfUMFSa6hlFA4sB8mGHPLiaUuIeF030z1B33W6EJmxqEO3ibM9AJu5LiapsM762QIQU16pPyT4/640?wx_fmt=png&from=appmsg)

## 遥测怎么关闭

感觉 Theo 还是不老实。默认开启遥测我能理解，很多开源软件背后都是初创团队做的，社区理解开发者需要基础统计数据来定位问题、打磨产品、甚至向金主证明真实活跃度以维持免费开源。

但他没有提供能一键关闭遥测的按钮，这个吃相就有点难看。虽然很多人已经提 issue 要求加上这个，但目前给的唯一关闭方式还是“自己配环境变量”，非得给大家增加点难度。我感觉是他心理问题，被锤后想扳回点啥😂

不过现在有 Agent 了关闭这个也很简单。直接发给它：

```
帮我在本机环境变量文里配置，并设置立即生效。export T3CODE_TELEMETRY_ENABLED=falseexport DO_NOT_TRACK=1
```

我也做了测试，T3 Code 遥测上报的日志记录在下面这个文件里：

~/.t3/userdata/logs/server.trace.ndjson

关闭前，每次会话聊天，都会上报一下。

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzwBtfRliczLjOOicrBDjLib2OrquDBUNq1gPsgPhtNkHhy8ctZK83fIxHKUoOBSvFQrr0BmsND046E7JAFq3r3mNDJMh9E20NbsUY/640?wx_fmt=png&from=appmsg)

我也去扒了下，它具传了哪些信息。从下面的数据里也能看出来，开源软件遥测真的没有上传啥敏感信息，都是一些最基础的用了啥模型、一些设备信息之类的。（这个需要一点抓包技巧，这里就不做说明了）

![](https://mmbiz.qpic.cn/sz_mmbiz_png/8vwTBjHrMzxGujRtTJTAFXiakT8Tp0MCkMSTETSvYLhDNc0OQ3EB8YOJEHBAessNJUNxic5FmoN9yG4X0iaKCZPq2hQ4GoMfhqpbhbtT4WE30c/640?wx_fmt=png&from=appmsg)

遥测关闭之后，我再在 T3 里对话，或者做其他操作，就没有上报服务器日志了。

![](https://mmbiz.qpic.cn/mmbiz_png/8vwTBjHrMzwN48oc1urU2gLzC0xYvicNv8dEMibicib9XPTiaK18aUBYJFTkxMkBrYPg9Z6XXpoohX2pcLbFC6VHeOibagtYbXuMBS5viaAgk5a4Ds/640?wx_fmt=png&from=appmsg)

你也可以用下面这个命令查日志看下：

```
tail -n +1 -f ~/.t3/userdata/logs/server.trace.ndjson | grep --line-buffered "ingest.t3.codes"
```

...

以上，希望能帮到你。

这次的文章确实有点“肝”了，调研、写教程、测试都花了一些心思和精力。技术博主总觉得不做出来点啥，不好意思发出来。你如果看到这里了，内容对你也有用的话，能给点鼓励和掌声吧。😁
