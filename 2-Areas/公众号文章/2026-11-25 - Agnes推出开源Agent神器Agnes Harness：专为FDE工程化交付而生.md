---
title: "Agnes推出开源Agent神器Agnes Harness：专为FDE工程化交付而生"
author: "AI寒武纪"
publish_date: "2026-11-25 17:00:00"
saved_date: "2026-11-30"
source: "wechat"
url: "https://mp.weixin.qq.com/s/aPdk7uifWnz3e0o18RMzkQ"
repo: "https://github.com/AgnesAI-Labs/agnes-harness"
tags:
  - Agent-Harness
  - FDE
  - 企业交付
  - 决策模型
  - TTT
  - RSI
  - Ledger
  - 插件化
  - AGH
  - AI-Agent-研究
  - 德勤借鉴
related_notes:
  - ../AI-Agent-研究/2026-11-30 - Agnes Harness (AGH) 分析 - 账本权威内核 + 双系统 + 受治理 RSI 与德勤调度内核对照.md
---

# Agnes推出开源Agent神器Agnes Harness：专为FDE工程化交付而生
![](https://mmbiz.qpic.cn/mmbiz_png/kJjlNiczXgKpajOiag1TiagU1dEjg7LiaAYSZIkdQp2L5aqLvqjdaVvfs2FulWtWsLVTeVa2nl4npgPPDVCiaFwY1JSuRZ9pUTO2nmMaEIlibslJ8/640?wx_fmt=png&from=appmsg)


现在的企业AI项目，最累的不是算法科学家。而是FDE（前线部署工程师）。

你在电脑前写Prompt、测Demo，效果好得像魔法。一旦被派到客户现场，把AI接进实际业务，噩梦就开始了。

客户的系统是十年前自建的，业务规则有厚厚一本例外条款，现场设备型号五花八门。

通用大模型在聊天框里无所不能，到了车间或者业务审批流里，点错了要重来，卡住了在死循环，每走一步都要呼叫云端API。最后算下来，响应慢得没人愿意用，Token账单贵得老板肉疼。

更可怕的是，这个客户踩过的坑，去到下一家，Agent依然接着踩。

每一次交付，都像是一场从零开始的轮回复读。

企业需要AI，但企业更需要把控自己的业务。谁来选模型，工作流怎么走，敏感数据怎么隔离，哪些步骤必须人工审批，这些权利，企业不可能完全交给一个公有云上的统一入口。

要让每一家企业拥有自主的智能体系，核心关键就是现场的FDE。而FDE缺的，是一个能扛住现场复杂环境的工程底座。

最近我发现Agnes AI开源的 Agnes Harness，就是专门为解决这个问题来的。

![](https://mmbiz.qpic.cn/mmbiz_jpg/kJjlNiczXgKrRlmLZX4D6xCeyQPfKPpAIZqFefLAg4lZRRFEx936KHj5eWDquX7XtMmTaA8mT7O2FjsuWhE92FT8icCpAEbHcukRiaRRGGUNSg/640?wx_fmt=webp&from=appmsg)

它是一个专为FDE打造的企业级Agent基础设施。

Agnes Harness开源地址：

https://github\.com/AgnesAI\-Labs/agnes\-harness/tree/main

### Agnes Harness是什么

Agnes Harness是Agnes AI专为面向FDE场景做的开放式智能体运行与扩展框架。它用统一的运行架构，把模型、工具、Skills和业务系统连起来。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/kJjlNiczXgKrHgfjiczV7QRjAkaBtLf2nQhWnKtQWbnSzNPITFORm50cLdklqL4fjibjMBnQdibOXdAgicJTnWI8NWzZtkVtdERd2OVRqmadlBBQ/640?wx_fmt=png&from=appmsg)

我来总体简单解释一下Agnes Harness特点：

要解决落地难题，先得解决成本和响应速度。

很多企业Agent跑起来慢，主要是因为大材小用。

明明只是判断一个按钮该不该按，或者判断设备读数是否稳定。

这种简单的二选一，偏要原封不动调一次几百亿参数的大模型。

等它磨磨唧唧推理几秒钟，黄花菜都凉了。

Agnes Harness把决策分成了两套系统。

大脑是常规的大语言模型，负责理解复杂的业务意图，做全局任务规划。

小脑是一个9B参数的决策模型，叫做 Agnes Sys1。

Agnes Sys1在本地或者单机就能跑。

专门接管高频、机械的即时判断。

比如工具选择、流程跳转、请求路由。

常规操作只要毫秒级响应，不必每次回传云端。

这就省下了大笔调用开销，大幅压缩了等待时间。

去到客户现场，设备输出的数据格式变了，怎么办？

不需要把模型拉回去重新全量微调。

Agnes Sys1会在接收任务时，根据当前输入现场做小步自适应。

它只更新模型最末端极少数参数。

搞定眼前这一次任务，随后恢复基线，绝不让上一个任务的偏差污染下一次执行。

![](https://mmbiz.qpic.cn/mmbiz_png/kJjlNiczXgKr5icvliaNusS8WOb9oicN36LSJVWhDBvBWa4QytRv6V3HWAZGAgQrkAvuUREqhtUdRFfQBaCOA2wcodJPhHY65icUuuwpACGo3NIY/640?wx_fmt=png&from=appmsg)

快是第一步，记性好更重要。

很多项目部署完，Agent就像金鱼，只有七秒记忆。

今天执行任务因为网络抖动卡住了，人工救回来。

明天遇到同样的问题，它依然不知道怎么绕开。

Agnes Harness引入了 RSI（递归自我改进）机制。

每次任务跑完，系统会回溯事件账本。

哪一步调用超时了？

哪一次工具选择失败了？

RSI会自动复盘，找出流程里的阻碍，提出优化方案。

经过验证有效的操作，会被系统自动沉淀成 Skills 和版本化的 Playbook。

下一次执行类似任务，直接调用成熟手册，不走弯路。

未来更好理解Agnes Harness，下面几部分我来详细拆解一下

### 企业自己决定AI怎么用

Agnes Harness支持企业自己选模型，自己配业务流程，自己管数据和权限。模型接入是开放的，能力通过插件扩展。权限管理、执行审批和运行记录，让企业知道智能体在做什么，能碰哪些数据，积累下来的业务经验，也留在企业自己手里。

在我看来，Agnes Harness 真正有意思的地方，在于它具备四个核心优势：白牌化、可定制、可插拔、可复用。

FDE 深入企业实际业务场景后，不用每接一个客户就从零搭建一套 Agent 基础设施，而是可以基于 Agnes Harness 的开放架构，按需选择模型、组合工具与 Skills，将不同的业务需求封装成可插拔的功能插件，再接入企业现有的工作流、业务系统和数据能力。

这样一来，FDE 不仅可以快速搭建贴合客户业务需求的专属 AI Agent、网站或应用，还能将验证有效的能力沉淀下来，经过适配和核验，在下一个项目中继续复用。

对于企业而言，前端可以是自己的品牌，业务流程按照自己的规则运行，数据和权限也由自己管理。

交付的不只是一个 AI 工具，而是一套真正属于企业自己的 AI。

### 插件：在一个项目里做好的东西，下个项目接着用

Agnes Harness把模型适配器、工具、业务运行方式、角色和Skills，封装成可以安装的插件。

FDE按不同客户的需求挑选和组合。

客户现有的业务系统，通过插件和MCP接进来。

前后端也能扩展，可以给不同岗位做专属的智能体和操作界面。

插件有版本管理，能追踪能力的变化。升级的时候，不影响正在执行的任务。

在一个项目里验证过有效的工具和Skills，可以沉淀成标准化的能力，在后续项目里继续用。

这样每一次交付，都会成为下一次交付的基础。

### 大模型和决策模型分工

一个任务里，不是每一步都需要复杂推理。

理解复杂需求、制定计划、处理异常，交给大语言模型。

下一步该调用哪个工具，该等待还是直接执行，这类状态明确的判断，交给决策模型。

这就是System 1和System 2的双系统分工。

常规步骤响应更快，大模型也少调用几次。

Agnes Sys1 1.0是配套的决策模型。

9B参数，单机就能部署。

面向工具选择、流程判断、请求路由和有序评分这类任务。

在常规任务中可以做到亚秒级决策。

这里有一个例子

Agnes做了一个机器狗的仿真测试。

任务是在室内找到一扇门，穿过去。

传统做法里，Agent要频繁调用视觉接口看视野，把画面发给模型推理。大量时间花在请求和等待上。

引入决策模型以后，Agent直接判断门在不在视野里，距离够不够，毫秒级完成连续动作。

同样的任务，耗时缩短了32.9%。

### 决策模型怎么适应新任务：TTT

今天接这台设备，明天换另一个任务。

决策模型没见过的格式和语境，怎么办？

Sys1的办法是TTT，Test-Time Training，测试时训练。

输出判断之前，它先从当前材料里自动构建可以验证对错的辅助任务，做少量参数更新。

这样模型在这一次请求里，就适应了眼前这个现场的格式和语境。

更新只发生在末端RMSNorm的缩放参数上。

下一个请求开始时，模型回到基线状态。

### 经验怎么留下来：RSI

TTT管的是决策模型在单次请求里的适应。

RSI管的是整个Harness系统的长期改进。

RSI是Recursive Self-Improvement，递归自我改进。

它从任务的执行反馈里，找出反复出错和效率低的环节，提出改进。

改进先验证。

验证有效，才沉淀成Skills和版本化的Playbook，给后续相似的任务用。

下面是他们做的三个案例。

**案例一：复杂设备入库验收**

第一次做复杂设备入库，Agent可能因为不熟悉秤台稳定的判断，或者操作顺序错了，最后超时。

这一次，RSI记录下了秤读数的正确提取时机，归纳出一份操作手册。

下一次任务，Agent按验证过的流程执行。

从首次运行的30分钟超时，到8分钟内完成。

**案例二：机械臂高精度抓放**

抓放易碎或精密零件的时候，Agent常常因为速度太快、动作不规范而失败。

通过自我进化，原本要多次试错的任务，可以复用经验，一次完成。

成品质量有保证，失败重做带来的额外计算费用也少了。

**案例三：行李扫码分拣与称重验收**

这是行李房的自动化验收任务。

Agent要扫码识别易碎行李的归属并分拣，还要给另一件行李实测称重，判断是否需要暂留。

第一次执行，扫码和分拣完成了。

但设备操作有冲突，称重的时机也不对，始终没拿到有效读数。

RSI经过多轮分析和优化，逐步调整了设备调用顺序、称重前置条件和读数校验方式，把有效的流程沉淀成可复用的经验。

优化后，Agent测得行李重量12.60公斤，确认超过标重4.60公斤，触发暂留条件。

9项评测全部通过，后续三次独立复验也都通过。

有一点要说清楚。

经验复用之前，要做适配和核验。

一个客户的完整方案，不能原样复制给另一个客户。

### 智能体连到物理设备：MHS

智能体进入工业、机器人、实验室这些场景，FDE的交付对象就从软件系统延伸到了物理设备。

MHS，Model Hardware Standard，模型硬件标准，给智能体和可编程设备之间建立标准化的连接。

机器人、机械臂、传感器都可以接入。

结合大语言模型的任务理解和规划，以及决策模型的快速判断，Agnes Harness围绕任务目标组织设备调用和执行流程。

人可以用自然语言或语音下指令，由它协调不同设备一起完成任务。

对现有的具身智能模型和算法来说，视觉理解、动作生成和底层控制仍然是它们的能力范围。

MHS在上面补充的是任务编排和设备调度。

![](https://mmbiz.qpic.cn/mmbiz_jpg/kJjlNiczXgKpZfhHCX1hSIc3OiaZE78Uxrsqjbr1Dib4eia9ib341N9U78JvmlWAXZ0qNwEOiasbxVpYoaibibU3Rz3tS6OuAKmFZYy6mIcm8FDLqB0/640?wx_fmt=webp&from=appmsg)

### Agnes Harness跑分

Agnes Harness团队做了一轮覆盖九项基准的阶段性自评，和部分公开基线对照。

结果如下。

MHS-Benchmark、WorkBuddy Code、AGH-Benchmark、BigCodeBench-Hard V1、τ-bench text-v1、DeepPlanning，这六项取得对照组最高成绩。

AppWorld-dev上，和Codex持平。

复杂任务规划DeepPlanning得分87.07。

复杂代码任务BigCodeBench-Hard V1通过率40.69%。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/kJjlNiczXgKp7CS2oWnsZ4cQTqk8FlnQia7DVgbyf4QZPiaZZnNibQyr4iajxSfcJTWbGxic1tRNYHK1HZSAqnNeX8ATKesj8rgLsYXUws81XYvV8/640?wx_fmt=png&from=appmsg)

这是团队自己做的评测，对照的是部分公开基线。

分数能说明它在这些任务上的表现。

放到你自己的业务里怎么样，要用你的任务去跑。

### 我自己部署上手了一下

最近朋友公司问我，能不能做一个退款助手。

正好拿来练练手。

第一步，先部署Agnes Harness。

现在有了Agent，部署很简单。把Agnes Harness的GitHub地址扔给任意一个Agent，让它帮你部署就行，比如DeepSeek harness、Claude Code、Codex。

前提是已经装好Node.js 24.10及以上版本和pnpm 10.34.5。

我用的是Claude Code部署。部署好后，界面长这样：

![](https://mmbiz.qpic.cn/sz_mmbiz_jpg/kJjlNiczXgKqsJQkicLFsamC2KqNIIRxPpBuYmGHkfBEo3G2sdibxfhn4E4jERxItvicTSibWhMcKHDtROW2nk6HELpotLfoRWekMEkc2fD7RKhU/640?wx_fmt=webp&from=appmsg)

模型我接的是DeepSeek的API，也可以直接用系统提供的demo模型。

决策模型也需要配置一下：

![](https://mmbiz.qpic.cn/sz_mmbiz_jpg/kJjlNiczXgKrGqJsCmPHzsMTpmDH1rzOrLHicFq3lhe6JVa1JlJ4cp6ZxJ82hyI3fibJvoEXPVjus47ibbzxhkzbQa5ZBWpo4BibnEicpWaH7ucoY/640?wx_fmt=webp&from=appmsg)

朋友给了我两个客户的退款场景。

客户A：30笔订单，一份规则。7天退款窗口，VIP延长到15天，定制商品不退，超过500元要审批，重复申请拒绝。

客户B：同样30笔订单，字段名、日期格式和规则都不一样。14天窗口，定制商品退80%，超过1000元要审批。

每份数据里埋了16个边界情况，比如恰好第7天，实付恰好500元，标价600实付450。

数据带标准答案，用脚本逐单打分。

我分三步做。

第一步：不做准备，直接让Agent按规则核对客户A。

![](https://mmbiz.qpic.cn/sz_mmbiz_jpg/kJjlNiczXgKrQSXPAqW6RPkZz9tIHFBPuk83pNY5SibwIYCFGI4Up8osXvC2pK6RYC9gKOlKwrws7YD4xQBAolDDaf4RibGqa3a3icz4U2L2FPE/640?wx_fmt=webp&from=appmsg)

第二步：让Agent把方法沉淀成插件，我审阅后发布，再用插件跑客户A。

第三步：用同一个插件处理客户B。

结果就出现不适配，插件不执行的情况，它没有可配置的规则文件或参数，所以按它的判定逻辑强行套用客户 B 的数据只会得出错误结论

这一步印证了前面说的那句话：经验复用之前，要做适配和核验。

只需要做一个适配就行

![](https://mmbiz.qpic.cn/sz_mmbiz_jpg/kJjlNiczXgKp4YZbtzwG4y5sLEkJibEoPg0M0vRrhK0AAYDRdjvCYYibJhlEahHGCEMkV3TWOFUKiaztFenZE0zicWYDs5l8MlrnOe8dxLvKVlbw/640?wx_fmt=webp&from=appmsg)

以上过程我是当朋友面演示的，其实开始我也没把握，直到看到可复用的插件，算是松了一口气。

![](https://mmbiz.qpic.cn/mmbiz_jpg/kJjlNiczXgKrLo2Z0wTdtq0WpCLHl2mJjux0p8IJODeBSRJCos6XOmy2iceldPziboIhic65VfoKGVhw0NIuzibmguQvg3oKTZbdeyG3MTQFLSPk/640?wx_fmt=webp&from=appmsg)

结果效果非常好，整个过程速度极快，使用体验非常丝滑。

### 写在最后

如果你是企业里负责AI的人，这四个问题，可以问供应商，也可以问自己的团队。

一次任务花多少钱？

多久完成？

需要多少人工介入？

流程变了，要投入多少维护？

Agnes Harness通过推理分工、上下文优化和已验证流程的复用，减少常规步骤里的重复计算和试错。

具体效果，以你的实际任务和部署条件下的结果为准。

如果你是FDE，或者在做行业服务和SaaS，手上有熟悉的客户场景，可以挑一个试试。

Agnes Harness开源地址：

https://github\.com/AgnesAI\-Labs/agnes\-harness/tree/main

Agnes Harness 技术报告链接：

https://github\.com/AgnesAI\-Labs/Agnes\-Harness\-Technical\-Report\-Nov\-2026

Agnes Sys1 1.0 决策模型技术报告链接：

https://github\.com/AgnesAI\-Labs/Agnes\-Sys1\-1\.0\-Technical\-Report

--end--
