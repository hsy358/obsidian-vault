---
title: "WorkBuddy + SupOS：一句话生成 3D 工厂，还能接上现场数据"
author: "极客之家"
publish_date: "2026-11-30 14:05:00"
saved_date: "2026-12-02"
source: "wechat"
url: "https://mp.weixin.qq.com/s/iqdey6qHnh9hH8KtcLtOQA"
tags: [工业AI, 数字孪生, 3D工厂, Agent交付契约, UNS统一命名空间, 场景包规范, supOS, 开源项目, 工业操作系统, 物理AI]
---
# WorkBuddy + SupOS：一句话生成 3D 工厂，还能接上现场数据
最近 Agent 能做的事情越来越杂了。写代码、做网页、生成小游戏都不算新鲜，我最近看到一个更硬核的玩法：让 Agent 直接生成一个 3D 工厂。

把需求说清楚以后，Codex、WorkBuddy、豆包工作、Kimi Code 这类工具都能交出一个能旋转、能缩放的场景。但大多还是演示性质，页面里的数是写死的，液位涨跌、设备报警也都是做给你看的，和设备连通的最后一步，这些 Agent 都实现不了。

我最近发现 supOS-Free 的 3D 数字孪生应用，这玩意儿是真的牛。它能把 AI 生成的场景包接进 supOS-Free 的数据系统，页面上的液位、压力、设备状态可以跟着现场点位走。

今天给大家分享一下，以后 AI 生成 3D 不再只是看效果，后面那截真数据，supOS-Free 也接上了。

# 先说 AI 现在能做到哪一步

官方给了一个汽车零部件车间示例。数控加工、机器人焊接、动力总成装配、精密检测、AGV 物流都放在同一个画面里，左边还能看到生产区域、设备状态和小时产量。

![](https://mmbiz.qpic.cn/sz_mmbiz_gif/38IO1MnhnawpPm6h6rD4LttHjqdB54WDGPwdmXTSorOzlE3PcGHRZP4bjAv2gXvds0SVcClxqsBsNBB2EbIkOjSYk3ufcIabs0GXgibpbe9M/640?wx_fmt=gif&from=appmsg)
单看这一段，其实已经很像那么回事了。

但经常玩 Agent 的都知道，生成出来和真正能用，中间还差一大截。3D 工厂也是一样，AI 可以把原料罐、输送泵、管线都画出来，可它不知道厂里真实的原料罐 A 是哪一个，也不知道页面上的「液位」应该读哪个点位。

模型里叫原料罐 A，设备台账里可能是另一个编号，采集点位那边还有一套自己的编码。哪个液位挂哪个罐，哪台泵对应运行状态，报警阈值按哪个工艺条件来，AI 都猜不到。

接错以后更麻烦，页面看起来还在动，实际读的可能是另一路数，生产现场没人敢信这种东西。

# supOS-Free 怎么接真数据

supOS-Free 没有自己做一个 3D 建模器，它给 Agent 定了一套场景包规范，让 AI 按规矩交付。

这个思路我觉得挺眼熟。我们平时让模型输出固定 JSON，是为了后面程序能读。supOS-Free 干的事有点像把这个思路放大到了 3D 场景：设备叫什么，页面有哪些字段，哪个部件能点，都在包里写清楚。

Agent 交出来的场景 ZIP，可以理解成一个「场景安装包」。里面除了三维页面，还有场景清单、对象和字段清单、点位说明。

我们可以直接这样提需求：

```
生成储罐区 3D 场景，展示液位与输送趋势，并标记超限告警，按 supOS-Free 场景规范打包。
```

supOS-Free 这边负责现场数据。设备、传感器、工业网关、MES、ERP 这些数据先存进 UNS，UNS 可以先理解成全厂点位的地址簿。

3D 数字孪生应用再把场景包装进来，解析出设备、字段和能点的位置，然后把页面上的「液位」指到 UNS 里的真实点位。

安装上有个前提：

> 电脑里要先有 supOS-Free，再装这个单独的 3D 应用，它不是平台里的一个内置开关。

# 储罐区是怎么绑数据的

官方有一个储罐区与液体输送的演示。

里面有原料罐、反应釜、成品储罐、输送泵、调节阀、在线过滤器和输送管线。左边看液位，右边看过滤器压差和趋势，底下还能按物料路径切换设备。

![](https://mmbiz.qpic.cn/mmbiz_png/38IO1MnhnazSgtAQpA0AkbPcBsuibw9iaF9EjUhexXGyibRISl0xBFmRg7ibSWxZbksPxiaJbSdeVjhEldibicELtGdAJPSrUWHqXkRbvHP56SribeY/640?wx_fmt=png&from=appmsg)
这张图右上角标着「演示数据」，这个要说清楚，我们看的是它的接入方式，不是把这些数当成真实工厂数据。

我更想让你看下面这张绑定图。

![](https://mmbiz.qpic.cn/mmbiz_png/38IO1MnhnawCHwokvFoj0RIibUDvTSSOf7LNWicib86FgMMVofxFoIuW3iaCianE3YDP5icpsQHjFAB1UDmWusofsQVEHgdYZVOvvDIJPTZic5HYPo/640?wx_fmt=png&from=appmsg)
图里有两个细节：

「入口压力」已经绑到了对应点位，源值显示 33.2024 kPa，下面那行点位自动刷新频率，设的是 3 秒。

这比做出十张漂亮场景图都有用。它说明页面上的数不是写死的，接好点位以后，数据会按配置刷新，页面才有机会跟着现场走。

# 报警怎么落到具体设备

只把数据接进来还不够。报警来了，值班的人得知道是哪台设备、哪个部件出了问题。

正常状态下，离心泵机组是下面这个样子。每个部件都有自己的监测指数，驱动电机、轴承组件、弹性联轴器、机械密封这些都能分开看。

![](https://mmbiz.qpic.cn/sz_mmbiz_gif/38IO1Mnhnaz9m2shphsOnhvDo6aK9XHfwn6JQ2MgM3Z38DqcMicbZqCsaFzsSSp4842rzYkprQFqpb0K04lgTXK5Z4l7pEF5jZdezJUxpa48/640?wx_fmt=gif&from=appmsg)
超限以后，页面会变成这样。

![](https://mmbiz.qpic.cn/mmbiz_png/38IO1MnhnaxvbliajA641v2NZTg6YYKh9qF9a9NaWu3GDHvSu5nxe1d9ZoA1oP1gl27cR4ZsJ6vRg238BYLKZhHBEdX8HL9fGe6rTo89wVt8/640?wx_fmt=png&from=appmsg)
轴承组件的振动指数到了 87.5，对应部件直接标红，右侧同步出报警记录。当前值、报警条目、发生时间都在同一个页面里。接到现场点位以后，这种页面非常有意义，报警来了，不用先翻设备表，再对照点位表找半天。

# 先试一个小罐区

这类东西最容易犯的错，就是一上来想做全厂。

可以先把范围缩得很小：一个罐、一台泵、一条管线。只接液位、流量、压力、泵状态这几类关键点位，再配一个超限报警。

先把设备台账和点位对齐，再让 Agent 按规范生成场景包。导入 3D 应用以后，把页面字段逐个绑到 UNS 点位，最后看数据刷新和报警定位能不能闭环。

第一遍重点看四件事：**模型名字和台账名字对不对得上，点位有没有接错，刷新频率够不够，报警能不能指到具体部件。**

这些在小场景里跑通，后面复制到一条产线、一个车间，心里才有底。

像高炉这种场景，对象和工艺关系都多。一上来就做它，很容易又退回「先把画面做出来」的老路，小场景跑通之前，别急着铺大。

# 我的看法

如果你只是想看看 AI 现在能做到什么程度，官方这些示例已经够看一圈了。车间、储罐区、高炉这些场景，Agent 都能生成得有模有样。

如果你手里真有工厂场景，或者正在做工业数字化，我觉得这套东西可以重点看看。它把几件原来分开的事串起来了：AI 生成场景，supOS-Free 管现场数据，3D 应用把两边接上。

我看完最大的感受是，它把 3D 模型往实际使用那边推了一步。接上点位以后，页面就不只是拿来做演示，可以看状态、追报警。

下面这个视频就是接入之后的样子。这是一个高压催化反应釜的联动机组场景，釜体核心、搅拌驱动、冷却盘管、安全泄压阀这些子系统都能逐个展开，每个部件挂着自己的实时参数。

中间压力冲到 6.46 MPa，联锁高报触发，整屏直接变红，泄压阀全开，联锁动作一条条列出来。这些数和报警都是从点位上走的，不是场景包里写死的。

supOS-Free 和 3D 数字孪生应用都免费，想验证的话成本低很多。感兴趣的话，可以去 supOS-Free 官网下载平台，再装 3D 数字孪生应用。规范文件和场景案例都在官方文档里，先拿一个小场景跑一遍就行。

***点击下方卡片，关注极客之家***

这个公众号长期分享实用开源项目。如果你不想逐篇翻阅历史文章，可以直接关注微信公众号“极客之家”，通过后台留言与我们互动交流。

![](https://mmbiz.qpic.cn/mmbiz_jpg/38IO1MnhnayTzAP8h4zOVbnkF7twdicoxpoXxGyfVYgPoUU7keeIyOoqI9icSmKsyjAJCb3RZfXb4QuD2QI86xGhAxVtQIflsIjNgE9IHyYv4/640?wx_fmt=jpeg&from=appmsg&watermark=1&wxfrom=5&wx_lazy=1&tp=webp#imgIndex=15)
