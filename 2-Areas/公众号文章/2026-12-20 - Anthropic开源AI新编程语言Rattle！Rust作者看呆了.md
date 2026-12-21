---
title: "Anthropic开源AI新编程语言Rattle！Rust作者看呆了"
author: "GitHub猿"
publish_date: "2026-12-20 17:53:15"
saved_date: "2026-12-21"
source: "wechat"
url: "https://mp.weixin.qq.com/s/AZ1T0S8FYBT0kiHbqstYsA"
---
# Anthropic开源AI新编程语言Rattle！Rust作者看呆了


**大家好。我是GitHub猿。**

![](https://mmbiz.qpic.cn/mmbiz_png/Rvq8Ow69CYVBW8sicpZgJSfF1fMnaN5TibOz7nES2Y95Aic3HHpWFB8Xh1hEtU4U4ZIhD3ZGtuKDXEMCcicOSMmbfHMZQ2SpvkxFhAsuicl08g0c/640?wx_fmt=png&from=appmsg)

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Rvq8Ow69CYWGxcbmnyYvqrSqhntcbPdelKBG0JLug4pEX8icjBSe5eib6PekswOSvrq8ybatQJRDr9Vib5WOKaUuibKfLb5qH3J4kEIYmC4NQJU/640?wx_fmt=png&from=appmsg)

刚刚，Anthropic居然亲自下场，造出一门名为Rattle的全新编程语言！

主创工程师Sujay Jayakar和两位同事一起，一口气放出了151MB源码、7万多个文件。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Rvq8Ow69CYVauCpwLW1w6apicyQPuQMAJr58HiarRLaKzqicT9HX0IsSl5x0X13kn9jXIDeib2PIeC60QhQdLKQPlSU47LrjutfsWVicUzgFeic7I/640?from=appmsg)

它比Rust编译快10倍，性能硬刚C++，还能从底层x86字节码层面做到「数学级」的完全验证，甚至……它还能跑《毁灭战士》！

现在，Rattle已经在Github上开源。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Rvq8Ow69CYUjITrIlib6SuVnaHOGGV7eIHnKXejSoCRsPnd5t4IwS1M2a0PtG4mwJkNhDzosbIMWR6PGmYibL3icK97UvhwDzKNmD2rNibjUnEg/640?from=appmsg)

https://github.com/anthropics/rattle

Anthropic的野心是：他们要彻底打通AI自动编程的任督二脉！

![](https://mmbiz.qpic.cn/mmbiz_gif/Rvq8Ow69CYWEZn3VzDDNkb4JricPPlxYWkAk3j3M917aOxPgvq7Y0X86nuHNL8tP9aA9uJxVVGDEh7tD5bgfAUKszNQMX9lXpMaZhUhqchw8/640?wx_fmt=gif&from=appmsg)

![](https://mmbiz.qpic.cn/sz_mmbiz_png/UicQ7HgWiaUb3uEdSPKrwGNmZEOaaGyzVvZ8dTtE9jU1rFsda3llYbCZpmWfiazUYjWBLTGvlPpXucH8Q0lEUJN3Q/640?wx_fmt=png&from=appmsg)

**全新Rattle语言：快到离谱，还安全**

传统的编程，有一个「不可能三角」：**开发速度（编译快）、运行性能（跑得快）、内存与逻辑安全（不出Bug）。**

C/C++ 占了性能，但容易内存泄漏；

Python占了开发速度，但慢得像蜗牛；

Rust占了性能和安全，但编译时间太长。

**而Rattle的出现，似乎就是为了掀翻这块桌子。**

![](https://mmbiz.qpic.cn/sz_mmbiz_gif/Rvq8Ow69CYUIsJa66iasULcaPbBn9P3Ld6TeIT8LMm9pVXbpZxuSF8eZMAZRDFAQt0ibwMC6ngKbXjic9BMsUWUkxTt9uziaPJgGwmvG5Utqn70/640?wx_fmt=gif&from=appmsg)

**特性一：快到突破物理直觉的编译速度**

Rattle实现了极低的延迟，**从你修改代码（edit）到生成二进制可执行文件（binary），只需要100毫秒！**

你敲完代码按下保存，还没来得及眨眼，它就已经编译完了。**这个速度，要比以「安全但编译慢」著称的Rust快了整整10倍！**

![](https://mmbiz.qpic.cn/sz_mmbiz_gif/Rvq8Ow69CYUpovLyb2W7HMB7PEUpFvF45iauU31uM3YDIOXLHSCAxfxO6RibNGKvJR243Z7dhEFqutqGUYV6O3loj4mxtF3hOk2ibaIqHBHKPI/640?wx_fmt=gif&from=appmsg)

**特性二：数学证明级别的「完全可验证」**

写过代码的人都知道，没有Bug的程序是不存在的。但Rattle说：不，我可以有。

它是一个强大的证明系统，允许你编写「完全可验证的程序」。它能向下一直证明到**x86字节码**级别！

这意味着程序的正确性不是靠QA团队测出来的，而是通过严密的逻辑推导「数学证明」出来的。

一旦编译通过，在理论上它就绝对不可能出现你意料之外的底层逻辑错误。

**特性三：硬刚LLVM O3的极致性能**

通常来说，「可验证」和「安全」往往意味着系统要增加大量的检查，从而拖慢运行速度。

但Rattle的逆天之处在于，它的运行时性能与当前业界最顶尖的编译器优化水平（LLVM的O3级别优化）旗鼓相当！

**既要Rust的安全，又要Python的秒级反馈，还要C++的极致性能。Rattle这一波，可谓是「全都要」。**

一家大模型公司突然跑去造编程语言，瞄准的正是当下AI写代码最大的死结。

现在的Claude几分钟就能写出几万行代码，可一直很难真正接管操作系统、银行交易、云基础设施这类「零容错」的核心工程。

现在，Rattle的核心价值，就是**用数学证明给AI写的代码上一道「绝对保真锁」**。

只要能通过编译，就从数学上保证零崩溃、零内存越界！

![](https://mmbiz.qpic.cn/mmbiz_gif/Rvq8Ow69CYUuvPp8BcHxpBv7rdtDxK8ZQ1npwqQMTMU2GZ8vwicroI3d6XQfF1AOnZBcakhnChcjM2Xk5NnWB6b49xiaiaPLkNymrRXcRuibWwM/640?wx_fmt=gif)

比如，官方提供了**5组、10张高清渲染对比图，分辨率均为1280×720，其中**一张来自英特尔的工业级光追引擎，另一张来自Anthropic刚刚开源的新语言。

![](https://mmbiz.qpic.cn/mmbiz_gif/Rvq8Ow69CYUDPuFibzicecc6wtHgsYSmak8uicyjH7qQ7XzTkUnvG85RGXhicjGDia5gU7Oad0SOZTHQ7HD9tpBxxlCqQop5JPG4OvbkPBeDpkicA/640?wx_fmt=gif&from=appmsg)

你能看出区别吗？

最有意思的是，楼梯场景中，两种实现的每个颜色通道平均绝对差异仅为 **0.001/255**。即使是最复杂的大厅，也仅为1.9/255。

Rattle背后，还藏着一整套从光学方程到CPU机器指令的数学证明。

Anthropic 在证明光线追踪器正确性的过程中，意外发现了两个问题。

- **小镇场景**有64处不同颜色的物体表面发生微小重合。
- **大厅场景**有675个物体，在某个颜色通道上反射了全部入射光。
团队修复了这些问题，还专门开发了一个经过证明的场景检查器。

这是官方光追文档最底部一个容易被忽略的细节。

Anthropic还证明了，在渲染规范下，只要封闭房间的墙壁厚度超过规定的误差容限，阳光和天空光就无法泄漏进房间。

![](https://mmbiz.qpic.cn/mmbiz_png/Rvq8Ow69CYWZciafn3ap8YKLNxyHicP26vsLEckN7K2WxiaHicicNEogoqNGX9sJtyKMvRziaDahoaMNkaw6wAsLviaGFJiaUQtLnApHSgM8c5caT4o/640?wx_fmt=png&from=appmsg)

![](https://mmbiz.qpic.cn/sz_mmbiz_png/UicQ7HgWiaUb3uEdSPKrwGNmZEOaaGyzVvZ8dTtE9jU1rFsda3llYbCZpmWfiazUYjWBLTGvlPpXucH8Q0lEUJN3Q/640?wx_fmt=png&from=appmsg)

**既要绝对安全又要极致速度，跑赢传统C和C++王牌库**

过去几十年，所有编程语言都卡在「要安全还是要速度」的两难里。

Rattle最巧妙的突破，就是靠数学证明把鱼和熊掌全拿下了。

官方放出的两个实测Demo，直接印证了这套思路的威力。

第一个是几乎所有网站和软件每天都在用的`zlib`文件解压。

团队把Rattle代码一路优化到底层CPU指令，并且全程通过了数学证明。

42份文件测下来，Rattle的解压速度飙到每秒1880MB（1880 MiB/s），**达到同场最快传统C语言库\libdeflate\（1179 MiB/s）的1.59倍**！

官方实测图里，排在最上面的紫条和橙条就是Rattle，把底下灰色的传统C库和Rust库全甩在了后面。

![](https://mmbiz.qpic.cn/mmbiz_png/Rvq8Ow69CYXnVqmVE5k8fcgAj0DB6CBmib64GmtfGvHS3ps6KwOvPFddtKdDfmrJichnVw9hZCcTTxnZn9FF8dibwJpJAM4IKJjZm4QnQ63elg/640?from=appmsg)

第二个Demo更直观，团队用Rattle从头写了一个3D光线追踪渲染器。

不仅渲染算法全程经过数学证明，在写证明的过程中，系统还顺手揪出了3D测试场景里几百处肉眼难察觉的画面重叠和反光错误。

下面这两张阳光书房和古修道院，就是它渲染出来的官方原图，书架光影和积水里的石柱倒影纤毫毕现。

![](https://mmbiz.qpic.cn/mmbiz_jpg/Rvq8Ow69CYVuv64v7EHe8WTNXHguHkUMWA1On9CibTDkO0VXkhz9qfr9lOaKoInQjqaUkc2GSYHwJmJooA90Q0B0icWhQrtaC9DE9UjTlsuibs/640?from=appmsg)

![](https://mmbiz.qpic.cn/mmbiz_jpg/Rvq8Ow69CYWSDLUibZSIcosqrabMlnnzM0DluwW76MDpHZHicJcZPEicEwibRjUEUezoCChZRCGw3VYQyFmiaVlwDAGPns1OJRFXFHxlD7jbuI54/640?from=appmsg)

面对塞满1140万个几何体的古修道院大场景，带全套数学证明的Rattle，**比英特尔王牌C++光追库Embree还要快10%**！

![](https://mmbiz.qpic.cn/mmbiz_png/Rvq8Ow69CYXMibA4aO2Au3pRoZiaibQDTOtWqlCGSkKmymBVHBrA9AJuRqkCITXL6jC0NBXLzt8IffwwXxO32HaJeJg8RuliaK7hr6wFia77uESQ/640?from=appmsg)

![](https://mmbiz.qpic.cn/mmbiz_jpg/Rvq8Ow69CYX8x4HsSWdSicCib2HYed73YgoFrc65Q58DGAicJDm8N7mz9LtjSGuksUib8RYXXdXfYyGmxX0afn2vNicOzf3DwyW8YDIWnflUEhPY/640?wx_fmt=jpeg&from=appmsg)

![](https://mmbiz.qpic.cn/sz_mmbiz_png/UicQ7HgWiaUb3uEdSPKrwGNmZEOaaGyzVvZ8dTtE9jU1rFsda3llYbCZpmWfiazUYjWBLTGvlPpXucH8Q0lEUJN3Q/640?wx_fmt=png&from=appmsg)

**用数学公式造出虚拟芯片，开机Linux还跑通《毁灭战士》**

为了确保代码送到电脑芯片上也绝不出错，Anthropic在同一个仓库里，把底层的证明工具和芯片模型一并造了出来。

一套是内置了23万多条数学定理的自研证明引擎**AnTT**。前阵子Anthropic数学家联手Claude写出的1.4GB广义黎曼猜想证明，用它约10分钟就能核验完。

另一套更夸张，团队照着英特尔和AMD的芯片手册，**纯用数学公式写出了一颗虚拟x86处理器**！

这颗「数学芯片」真在服务器上当电脑开了机，官方仓库的`x86-examples`目录晒出了完整实测单：

![](https://mmbiz.qpic.cn/mmbiz_png/Rvq8Ow69CYXVeJvywxjhtb6rsiabpeIF0uKaXfzIWI1wyMVxgEOzpxMAcibuXJBOvibTibVCqh8M7EzxZliaa9jO0N5AdGyKK8nQAQxz7mvYF8ibQ/640?from=appmsg)

只花9分钟，它就从零启动了4核Linux 7.0系统。

接着又花15分钟，在刚开机的Linux里打开虚拟机，**像俄罗斯套娃一样启动了第二层Linux**！

![](https://mmbiz.qpic.cn/mmbiz_gif/Rvq8Ow69CYXkNJX9G5Mtj06kSo7ObTibbT426NyUoqzgKLmCc5dADQORic3yFk8BiaUyOIDTtzAmkhicOT6P7N3aqXhKsp4IBDvFJOGhskE1c6M/640?wx_fmt=gif&from=appmsg)

Python、Java、网页服务器全在上面跑通了，团队甚至还加载了经典射击游戏《毁灭战士》，稳稳跑出了玩家持枪击倒僵尸的70帧画面。

![](https://mmbiz.qpic.cn/mmbiz_gif/Rvq8Ow69CYWxaCTqmeKTfRWiaEMHd3ghVLcvkiaHicic1f8XGUvBGw4aSr5b9fDckoFv72Bss5E6VFQ9mUAqgiac98vPt9V0IHCGQen94OJ6ROnY/640?wx_fmt=gif)

![](https://mmbiz.qpic.cn/sz_mmbiz_png/UicQ7HgWiaUb351381bTy5MO2IN89mV41M88GEiaCCibDxJoaQjYV6HfRtafnmEmfM3R1p0tmkHgBOVuXBD6UJKpsQ/640?wx_fmt=png&from=appmsg)

**为什么是Anthropic？揭开「AI自动编程」的终局蓝图**

Anthropic明明是一家做大模型的AI公司，为什么突然跑去抢编程语言创始人的饭碗？

这就触及到了Rattle诞生的核心灵魂，也是让硅谷大佬真正感到兴奋的原因——它加速了RSI的到来！

Rattle不是给人发明的语言，它是Anthropic为自家的Agents定制的「终极武器」！

这套设计刚一公开，《Rust权威指南》联合作者Steve Klabnik半夜刷完源码就惊呼：「天哪，我自己正在造的新语言，大概有80%跟它一模一样！」

![](https://mmbiz.qpic.cn/mmbiz_png/Rvq8Ow69CYVwhElR98G9Y1HHo5zOdcttibXOib0E4wME2nNbjKySo4nJcyiaibQmJ5hSDu7Ff9zVpRGry2zAhHRZoibPUvACHvBcllH00MmhIsD0/640?from=appmsg)

可以说，这门语言本身就是AI接管软件工程的缩影。

官方文档`THREAT_MODEL.md`里写着，证明引擎全新的1.72万行核心内核，**「至今没有任何一个人类逐行读过」**，系统的漏洞攻防测试也是派Claude自己上阵完成的。

![](https://mmbiz.qpic.cn/mmbiz_png/Rvq8Ow69CYUiaTia3Oqicwx2EJ5xNXhWyHrgT4OicibVE4Ua9dRsnIp2GzMTQtcAU45OQqZYjx8ebicxcCsF4mAdbErCoLbowgN8tX3ibZdUqqd0p4/640?from=appmsg)

仓库根目录下还放着专门写给AI看的技能手册（`SKILL.md`），里面立下了严厉的「防偷懒家规」：

限时任务不准瞎猜时间，自己敲`date`看表；

**绝不准为了混过关，偷偷把题目要求改松，或者塞一行\proved = False\假装证过了！**

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Rvq8Ow69CYVxbAiaiauPV3uM73fE4tOGsYoyz9P6BvcPgCqK8lRJJAVRbVyrpY2x4pz8FOxf17lstCCqxiaciaJpbsnLEz3pvZicJ5hcEnNictI5g/640?from=appmsg)

尽管Rattle目前还只是研究预览版，但它捅破了软件工业的三层窗户纸。

**第一，终结痛苦的「人肉审代码」，把程序员变成真正的架构师。**

人类不再需要去读十万行代码，**只需把关开头的短短几行「任务要求」**，剩下的全由数学编译器兜底。

![](https://mmbiz.qpic.cn/sz_mmbiz_gif/Rvq8Ow69CYWfwQ2ABStNjVk7Y1MaIia99Od3rNvy8C5JSlDqwkFDyHXibYx2OElhJ0azFAU4JwR7kejja2L7Yd7Na2NepepAaeZkrX4BYoXp0/640?wx_fmt=gif)

**第二，给网络安全，指明了一条「用Token彻底重写」的新出路。**

过去几十年，全球基础软件大多建在C、C++和Python之上，安全团队永远跟在黑客后面没完没了地打补丁。

一旦这种「写完即证完」的语言走向成熟，未来完全可以花上几万亿Token，让AI把全世界最关键的底层基础软件重写一遍，从根源上把内存安全漏洞清零。

**第三，60年来编程语言第一次「为人服务」转向「为AI服务」，顺手筑起Claude的生态护城河。**

过去60年，从C、Python到Rust，所有语言都在迁就人类怎么敲键盘更顺手。

Rattle则是大模型巨头第一次专门围绕「AI怎么高速试错、怎么自证零漏洞」重造底层工具链。

放眼全球，最精通这门新语言的只有一个，那就是从头到尾在内部参与造出它的**Claude**。

![](https://mmbiz.qpic.cn/mmbiz_png/Rvq8Ow69CYU6S2rdOILZKlib1QlOIibk9q74yM7TYsluibl8qXrCdCsxodkgNl3npBXNWvlfUc7qqABHRThP3HCeic5icabpBwWnkvjQhDf9GDeA/640?wx_fmt=png)

当大模型拥有了专属的「自证编程语言」，AI接管核心系统软件的最后一道信任门槛，正在被彻底踏平。

---

## 📌 核实与纠错（2026-12-21 · 仓库实读）

**仓库**：`anthropics/rattle` · **Apache-2.0** ✅ · Rust · **★25,778 / fork 1,975 / issue 456** · 建仓 **2026-12-17** · **唯一 commit `Initial release` 后零提交** · repo 151 MB · 递归 tree 被截断但**已可见 49,412 个文件**（`.antt` 37,550 / `.rt` 5,564 / `.rs` 1,724）。README 第一屏即 `Research preview. Not maintained and not accepting contributions.` + ⚠️ **未安全审计，不可用于部署或验证不可信代码**。

**✅ 与官方逐字吻合（可信）**：town **64 处** z-fighting / hall **675 个**全反射物体（ray_tracer README 原文）；色彩通道平均绝对差 **0.001(stairs)–1.9(hall)/255**；AnTT **23 万+** 定理、广义黎曼猜想 **1.4GB** 证明项（官方注明**未同行评审**）；形式化 x86 模型上启动 4 核 Linux 7.0（**5,200 万步 ≈ 9 分钟**）、嵌套第二层 Linux、GCC/Python/Java/nginx/**Doom**；SKILL.md「**读 `date` 不许猜时间**」「**不许削弱契约或塞 `proved = False` 过关**」原文一致。

**⚠️ 需加口径（媒体夸大/简化）**：
1. 「编译快 Rust 10 倍」= README 的 **目标（aims for）**，非实测结论；
2. 「硬刚 C++」= **与 LLVM O3 同级**（competitive），非超越；
3. 「比 Intel Embree 快 10%」= 官方原文：大场景 **0.9–1.0x**（持平），**小场景反而慢 1.2–1.6 倍**，且基准脚本**未入库**、用的是更早版编译器；
4. 「zlib 1.59× libdeflate」= 官方措辞 **about 1.5x / preliminary**，只在单颗 Zen 5 调优、缺 streaming 与 preset dictionaries；
5. 「1.72 万行内核」= 官方只说**没人逐行读过**，未给行数；
6. 「数学级完全验证」= **前端（源码→MIR）仍被信任**，官方承认前端有已知 bug、含误编译。

**⚠️ 官方自曝、媒体完全未提的红旗**（`rattle/docs/THREAT_MODEL_DETAILS.md`）：前端与独立编译器对拍 26,000 程序后**查出数十个 bug，部分仍开放**；AnTT 内核**只被攻击了一个上午**、此后多次变更，发布后至少 **5 次错误答案（≥4 次是假命题的证明）+ 2 次 32 位溢出**；**缓存是 AnTT 自认最弱一环**，已知「被接受的假命题过半来自缓存」，仍有多条未关闭的绕过路径；产物**未开 RELRO**；验证只保证「对规格正确」，**规格本身可能写错**；模型 ≠ 真实硬件（假设 x86-64-v3 + Linux 按预期）。

**📎 完整核实笔记**：`2-Areas/AI-Agent-研究/2026-12-21 - Rattle（Anthropic）- 可证明的 AI 编程语言（依赖类型 × x86 形式化模型 × 证明助手）与德勤落点.md`
