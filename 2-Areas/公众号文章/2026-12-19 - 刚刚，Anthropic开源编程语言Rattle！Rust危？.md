---
title: "刚刚，Anthropic开源编程语言Rattle！Rust危？"
author: "机器之心"
publish_date: "2026-12-19 06:47:45"
saved_date: "2026-12-19"
source: "wechat"
url: "https://mp.weixin.qq.com/s/m96-bUNpScQQuCWF_E1FQg"
---
# 刚刚，Anthropic开源编程语言Rattle！Rust危？
![](https://mmbiz.qpic.cn/sz_mmbiz_png/KmXPKA19gW889cR13aBX42evqQIRibKlicoCrHPEpT0tQiceNphESCa2eJTqstP8G0yqMTkeMFrOGue6kOyCKdTkA/640?wx_fmt=png&from=appmsg)

编辑｜Panda

今天凌晨，Anthropic 在 GitHub 上放出了开源仓库 anthropics/rattle，并迅速引爆开发者社区。

![](https://mmbiz.qpic.cn/mmbiz_png/5L8bhP5dIqFtnnAY8y9xlEqhkWecfWfhdMTxZibzsYU8sacice72B8aobLFnXgSPcH5bPl0TQQFVaDd3Fkjgia02vdJU60d9sq9O13pvUkuIAE/640?wx_fmt=png&from=appmsg)

上线几个小时，这个仓库就已斩获 7000 star，冲上 Hacker News 热榜并引发超过 300 条长评。

仓库地址：https://github.com/anthropics/rattle

正如开发者账号 LuminaBench 所概括的，Rattle 瞄准的是 LLM 编写绝大多数代码的未来：它要让 AI 用数学方式证明代码一直到原始机器码层面都是正确的。

![](https://mmbiz.qpic.cn/mmbiz_png/5L8bhP5dIqH0ztdQJ9ic7fPGNLRD7zW3Iho7q1qbr7iaafftddqkwRApbwHJPDQXiauExquUj9s7CE9ZWB41BU6v4sSLFBjaGXtqOlOPzVmxFs/640?wx_fmt=png&from=appmsg)

点开仓库 README，排在最前方的却是一盆冷水：研究预览版，目前不维护也不接受外部贡献，且未经安全审计，不可用于生产环境。这份声明丝毫没有浇灭讨论热情。拆开这个采用 Apache 2.0 协议的仓库后，人们发现 Anthropic 拿出来的并非语法玩具，而是一整套从依赖类型证明助手、自举优化编译器到 x86 处理器形式化模型的底层工程重器。

![](https://mmbiz.qpic.cn/mmbiz_png/5L8bhP5dIqFFRKQ7vMGicOnX8M9XQSrmHEficWbH0zvhQz9AIwU5pIfllgJmvCuJwYWQP1icr0aic8Uicc0MMGwG2LfKt0VfnenqOuPTq9bNicTOE/640?wx_fmt=png&from=appmsg)

三件套：把形式化验证焊死到 x86 字节

GitHub 记录显示，仓库建于美国时间 12 月 17 日，由 Anthropic 技术团队成员 Sujay Jayakar 完成首次提交。他在 𝕏和 Hacker News 上证实，Rattle 由他与 Ben Driscoll、Rohan Yadav 三人共同打造，提前公开是为了分享理念，并在继续开发的过程中收集社区反馈。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/5L8bhP5dIqGSnP99gAzBOMvUt9H6x5PqJ54sJfTicpicRdxTuwRkVxpyJ2N4DFj8uUVMq0rj06e1LkbnhGPP69PAHkB1b7kw4UFLkLBkZuib2Q/640?wx_fmt=png&from=appmsg)

官方将 Rattle 定义为一门类 Rust 的依赖类型系统编程语言，面向操作系统内核、驱动、语言运行时与分布式系统等底层场景，并定下三项目标。

- 端到端正确性，默认保证内存安全并可扩展至大型系统的功能正确性证明，一直覆盖到处理器上运行的可执行文件字节；
- 编译速度，目标是 debug 构建比 Rust 快 10 倍，增量模式下从修改到生成二进制文件低于 100 毫秒；
- 运行性能，配备完全经过验证的自举 O3 优化后端，性能对标 LLVM O3。

为了撑起这三个目标，仓库打包了三块相互咬合的核心组件。

第一块是 rattle 语言本体、程序逻辑与自举编译器。Rattle 在语法、类型系统、中间表示 MIR、标准库和借用检查器（遵循 Polonius 路线）上深度沿袭 Rust，并提供「Rust 方言」模式，让开发者能从普通 Rust 代码起步，不写契约即可获得内存安全证明。需要更强保证时，函数可通过 requires 和 ensures 挂上前后置契约。

例如动态数组 Vec 的元素访问函数只要由调用方证明索引未越界，就可省去运行时边界检查；即便写入 unsafe 代码块也会一并纳入验证，确保不含外部代码的已验证程序没有未定义行为。

第二块是 antt，即 Anthropic 自研的依赖类型论与证明助手，所有契约与证明均由它编写。

![](https://mmbiz.qpic.cn/mmbiz_png/5L8bhP5dIqG4seQsSbOeMyToAiaThuiaSK3iatNM7N9dDN3PRz1KgkaOaYzaMjdfVzgibBqxtslgSbqGzdw85xbGXeuUnp5z3ibnJ9ZAKn0LcBbY/640?wx_fmt=png&from=appmsg)

AnTT 实现直谓的笛卡尔立方类型论，明确面向「主要由 AI Agent 编写代码的大型验证项目」做了取舍：隐式参数与实例求解优先选择行为更可预测的算法，类型检查支持声明级并行与缓存，定义默认不透明以避免破坏缓存。据官方初步测试，在 16 核机器冷启动下，AnTT 约 6 分钟就能检验完几乎整个 Lean Mathlib 库（涵盖 230940 条定理中除 88 条外的全部内容）。

团队还将此前同事 Levent Alpöge 借助 Claude 完成的广义黎曼猜想 Lean 证明翻译成 1.4 GB 的 AnTT 证明项并跑通检验，以此展现其扩展到前沿数学研究的吞吐力（官方注明该证明尚未经过同行评审）。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/5L8bhP5dIqHZSD9NCTIWqLDzqaNK6LhL5wXwiaCCTW8K309GdSzG9pNBBxhxhfVpqy6aa1W22l7r3NuokWsNCxmWy6PZ5jTuib3X0k3bVemD8/640?wx_fmt=png&from=appmsg)

第三块是最令底层工程师意外的 x86-model。传统形式化验证工具通常停在源码或中间表示层，默认信任下游编译器与硬件；Anthropic 直接用 Lean 和 AnTT 写了一套 x86 处理器与 Linux 用户态进程形式化模型，对照 Intel 与 AMD 手册建模并补齐了真实芯片偏离手册的特化行为，采用 x86-TSO 内存模型。

这套模型可以实际执行：在官方演示中，它能从复位启动 4 核 Linux 7.0 内核直至进入 shell（5200 万步，约 9 分钟），能在虚拟机中嵌套启动第二个 Linux，还能跑通未修改的 Ubuntu 26.04 用户态程序，包括 GCC、带 NumPy 和 SQLite 的 CPython、开启 JIT 的 OpenJDK、支持 TLS 1.3 的 nginx 以及渲染 70 帧的 Doom。团队甚至在模型上跑起 Lean，检验了一条关于该模型自身的证明，全程耗时约 50 分钟、执行 7.2 亿步。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/5L8bhP5dIqETbGhe1fKaXFfXdP8ibWGNY6ufJUR5iamnDZwzF97xtIBXbBrRQDC7AQFOjHVJml1qKvrF8h0u7SqvkrHLjxEhVA0YL6cdiapM8o/640?wx_fmt=png&from=appmsg)

仓库根目录还自带 skills 目录，内置面向 rattle 与 antt 的两个 Agent Skills。Anthropic 从第一天起就默认：写代码和补证明的繁重工作，本来就是要交给 AI 模型来完成的。

跑得比未验证库还快？三个硬核 Demo

形式化验证在工程界长期叫好不叫座，痛点很关键：写证明太贵，且往往要牺牲底层优化，导致验证过的程序跑得比工业库慢一截。Rattle 仓库附带的三个演示项目，正是冲着打破这个刻板印象去的。

最轻量的是小型表达式编译器 exprc。它将含 64 位整数算术与位运算的表达式编译为 x86 Linux 可执行文件，规范是一个普通解释器，顶层定理仅一句话：无论 Linux 如何加载运行生成的字节，打印结果都与解释器返回值完全一致。

更具冲击力的是经过验证的 zlib 压缩与解压库。这项实验呼应 Lean 创始人 Leonardo de Moura 此前展示的 lean-zip：团队先用约 500 行 Rattle 按 RFC 标准写出精简参考解码器作为唯一真相，再提供三套实现，包括 lean-zip 算法复刻、更激进的查表与回溯规划算法，以及嵌入 6 个手写内联 AVX-512 汇编核的版本，三者全部证明满足同一份规范。连手写的内联 AVX-512 汇编代码，都被纳入了形式化证明的管辖范围。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/5L8bhP5dIqEhbrOD611zMQdPkD14FIkkBLeVCVRFPdFu7b3qSsDAkzE6JWwI8mw0ibM0DQbp0eUBVRe89Qjmgp3LZghmbibdHt9oeP9mmuYYI/640?wx_fmt=png&from=appmsg)

Rattle 官方验证版 zlib 与 libdeflate、zlib-ng 等主流未验证库在 42 个留出公开测试文件上的解压速度对比

在 AMD EPYC 9R45（Zen 5）处理器上，团队用 42 个未参与调优的留出公开文件做了初步评测，对比对象涵盖 lean-zip 以及 zlib、zlib-ng、zlib-rs、miniz_oxide、libdeflate 和 Intel ISA-L 六大未验证库。结果显示，Rattle 验证版 zlib 的整文件解压速度约为最快未验证库 libdeflate 的 1.5 倍。官方同时明确交代了测试边界：该实现仅针对 Zen 5 调优，且尚未支持流式处理与预设字典，意在展示验证代码也能达到顶尖速度，而非立刻替代生产库。

第三个演示是经过验证的光线追踪器，也是作者之一 Rohan Yadav 在 Hacker News 上最推崇的案例。这套验证分三层贯通：顶层在 AnTT 中形式化了计算机图形学经典渲染方程（实数域上的光传输积分），中层用约 170 行非确定性规范定义可接受图像的误差容限，底层则一直证到单精度浮点 IEEE 754 舍入误差界、8 路 AVX2 向量化、多线程 8 叉包围盒层次结构（BVH）与手写 AVX2/AVX-512 汇编核，同时排除数据竞争与死锁。

更有意思的是，形式化直接帮团队抓了虫。为了证明渲染方程存在唯一解，团队必须精确定义「非退化场景」条件，结果顺手在自家演示场景里揪出 64 处异色物体表面细微重叠导致的 z-fighting 缺陷，以及 675 个在单一颜色通道上完全不吸光的异常形状。在包含 520 万至 1140 万个图元的百万级场景中，Rattle 验证版光追的渲染总耗时约为 Intel Embree 4.4（开启 AVX-512）的 0.9 倍至 1.0 倍，小场景为 1.2 倍至 1.6 倍；不过大场景的 BVH 构建本身仍比 Embree 慢 4 倍至 5 倍。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/5L8bhP5dIqFlzXQ1rogGUsAdJtaia1W38gn5DrOqKYuaMO8ZfHS44hMjsqe8xHAkyQhVxVlgiaAoGAkHUZIYXuC2Xm2OHnjeCCOKD51CknnYs/640?wx_fmt=png&from=appmsg)

Rattle 验证版光线追踪器与 Intel Embree 4.4 在五组测试场景中的相对渲染耗时对比

下面展示了一些结果：

![](https://mmbiz.qpic.cn/sz_mmbiz_png/5L8bhP5dIqFEQIZCwHiaOEHyYEr2Ud3u0hQKk7oTtf3qusVfoxrv7y8WZ4fZeDicwfWNvMNgFTG2QuQSskyicLmBncu4hk5jla9ZwaCZ1HABDE/640?wx_fmt=png&from=appmsg)

「为什么要造新语言」与「开着 Anthropic 皮卡买零食」

三位创作者的履历解释了这个项目兼具工业系统与学术形式化基因的原因：

- Sujay Jayakar 曾任 Dropbox 首席工程师并主导同步引擎重写，后来联合创办后端平台 Convex 出任首席科学家，如今担任 Anthropic 技术团队成员 ；
- Ben Driscoll 是斯坦福大学计算机科学博士生、函数式语言 Morphic 作者，他在主页上直言自己最喜欢的语言是 Rust、最喜欢的证明助手是 Agda ；
- Rohan Yadav 刚获斯坦福大学计算机科学博士学位，主攻编译器与并行编程系统，目前在 Anthropic 研究应用形式化方法。

但在 𝕏 和 Hacker News 上，社区抛出了一个尖锐问题：既然已有 Rust、Verus、Lean 这些现成生态，为什么要另起炉灶造一门新语言？

面对网友 Anmol Wadhwa 的提问，Sujay Jayakar 回应称「这不是个愚蠢的问题」。他表示团队很乐意与现有语言合作推进形式化，希望此次开源的 x86 语义模型能成为有用的第一步；但对于 Rattle，他们从一开始就将其设计为可形式化语言，并原生配备经过验证的编译器。

![](https://mmbiz.qpic.cn/mmbiz_png/5L8bhP5dIqFzQWhFlosvYHGqic0oFoPx7JhA6HBzNIomiaJzOyVUCuabgXhZC0W6fnsWpKhMDgKE76nLGWrjKl22hUQAN2nAibqQUWrDCQVic6U/640?wx_fmt=png&from=appmsg)

他在 Hacker News 上进一步解释了为何不直接改造 Lean：Lean、Agda 与 AnTT 本质上都是函数式语言，难以自然支持直接内存操作和内联汇编并轻松跑出 Rust 级性能，往往还得依赖受信任的运行时，而 Rattle 的目标是能直接写浏览器、内核与驱动。

同行创作者的反应同样耐人寻味，主打「形式化证明加类 C 性能」的编程语言 Bend 作者 Victor Taelin 当天就被网友追问看法，调侃自己与 Anthropic 撞了车。他翻出一个月前写过的一段话：当时有风投告诉他，如果前沿实验室下场做同样的东西，独立团队不可能竞争得过，他对此自嘲「这让我不禁怀疑，未来是不是要开着 Anthropic 皮卡去 Claudsco（Claude 版 Costco）买 Daritos（Dario 版多力多滋）零食」。面对 Rattle 发布，他给出了一句兼具幽默与坦然的总结：「换句话说，毫不意外，而且老实讲，还有点兴奋。」

![](https://mmbiz.qpic.cn/mmbiz_png/5L8bhP5dIqH8Q2kraiaiaS0xECfOpet1uoX02jDo4KbiaheJ16vSFmdlHO002v4HH2bMrEPiaa0L8ODHdRzAMBYRtdKNBYXibTgVOcrTWwTOjJmc/640?wx_fmt=png&from=appmsg)

Rust 社区知名开发者、正在私下重写个人语言 Rue 的 Steve Klabnik 也现身 Hacker News 留言，称两者存在不少交集，期待进一步交流。

不过赞叹之外，社区的质疑同样尖锐。Hacker News 评论者 gr_norm 指出：证明助手与规范语言是信任根基，恰恰最不该交给 AI 随手「vibe code」，一旦底层规范写错，后续安全与对齐保证便无从谈起。还有开发者认为，如果实验室都在打造「未必打算让人类来学」的语言，行业必须补上「人类可理解性」这一支柱，否则人类看不懂契约就难以真正采纳；也有工程师坦言，押注私有公司主导的语言在治理上令人不安。

毫不遮掩的漏洞清单与 Anthropic 的真正野心

相比社交媒体上「Rust 要完了」的惊呼，Anthropic 自己在文档里显得极为冷静，甚至把当前信任基与已知漏洞摊得一干二净。

威胁模型文档明确指出，Rattle 目前只在中间表示 MIR 层定义了形式化语义，源码降级到 MIR 的前端尚未验证。Sujay Jayakar 在 Hacker News 上打了个直白的比方：如果前端把源码翻译成了错误的 MIR，工具链就会对着错误程序证明出「千真万确」的定理。

团队动用 AI Agent 对代码库展开攻击性审计，虽未在不含外部代码的已验证后端里发现误编译，但在前端、外部代码支持与契约中仍挖出数十个 bug，部分尚未修复。

作为根基的 AnTT 也是全新编写的，官方坦承「目前没有人逐行通读过它的内核」，此前测试中甚至已复现过利用过期缓存或自定义公理推导漏洞让假契约过关的情况。此外，验证止步于 x86 与 Linux 形式化模型，模型与真实硬件、内核的一致性依赖测试和 Claude 红队测试逼近，而非数学证明。在实用性上，Rattle 眼下仅支持无 glibc 的 x86-64 Linux，没有包管理器，依赖 Bazel 单仓库流程，暂无法排除栈溢出或堆耗尽中止，在 12 核 32 GiB 内存机器上从源码完整自举编译需要 4 到 6 小时。

不过，仓库顶部那句「不维护、不接受贡献」并不代表项目就此止步。被问及 Rattle 究竟是学术练习还是内部生产语言原型时，Sujay Jayakar 在 Hacker News 上回应称，现阶段意在验证理念并吸收反馈以指导后续迭代，「我的团队对 Rattle 非常投入，希望很快有更多进展可以分享」，并顺手留下了招聘邮箱。

把视野拉远，一个更值得追问的问题浮出水面：为什么一家大模型公司要在 2026 年底投入重兵，从类型论、编译器到 x86 模型全栈自研一门编程语言？

过去三十年，编程语言演进的主线始终围绕人类程序员的认知瓶颈展开，从垃圾回收、静态类型到 Rust 的所有权借用检查，都是用编译器替有限的人脑兜底。当 LLM 逐渐接管代码生成的主力位置，软件工程的核心瓶颈已经从「写代码有多快」转向了「验代码有多准」。 AI 几分钟就能吐出上万行底层代码，人工代码审查和单元测试根本追不上这个速度，安全漏洞也会以同等速率放大。

过去之所以只有航天、内核等极少数领域用得起 CompCert 或 seL4 级别的形式化验证，是因为人工写证明的成本高得惊人。随着模型推理能力攀升，补全冗长机械的证明义务恰好成了 AI 越来越擅长的事。反过来，正如 Hacker News 上不少观察者推测的，Rattle 把增量编译压向 100 毫秒以内，又把对错判定变成非黑即白的数学证明，本身就为编程 Agent 和强化学习提供了高密度的确定性反馈信号。从辅助证明前沿数学猜想到端到端验证系统软件，Anthropic 近期的一系列落子，底层指向的正是同一套「AI 生成加形式化验证」的新范式。

至于「Rust 是不是要完了」，答案显然还远未到那一步。一门系统编程语言从研究预览走向成熟生态，绕不开漫长的工具链建设、跨平台支持、生态互操作与开放治理，Rattle 连前端验证与包管理都还在蓝图里。但它确实划出了一道清晰的分水岭：上一代编程语言都在努力适配人类的大脑带宽，而下一代编程语言，正在把 AI 代理与数学证明器当成真正的第一公民。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/5L8bhP5dIqEFicl9eqbia7RaQsgcI5I8xbiaZTnZEFby05EIqHjcMhlc8xibhicZu6Qia8Z4ic0EqmeJpJjUVoacR3EF34Xu5OlgKLfULTXjNMyfVc/640?wx_fmt=png&from=appmsg)

© THE END

转载请联系本公众号获得授权

投稿或寻求报道：liyazhou@jiqizhixin.com
