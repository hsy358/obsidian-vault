---
title: "Google 开源了具身 Agent 方案：把大模型、仿真和真机连起来"
author: "具身Agent"
publish_date: "2026-11-19 17:00:00"
saved_date: "2026-12-15"
source: "wechat"
url: "https://mp.weixin.qq.com/s/nSzgPOt7YPSa0AGk8KP9dg"
---
# Google 开源了具身 Agent 方案：把大模型、仿真和真机连起来
11 月 17 日发布的 **Antigravity Robotics Plugin**，把硬件接入、感知、规划和仿真验证组织成 Agent 可以使用的技能。

**从系统架构看，这套方案最值得借鉴的是：Agent 把任务落实为程序，程序连接机器人；仿真与真机产生的反馈，又帮助 Agent 修改程序。**

在 Google 展示的传送带分拣应用中，开发者给出任务描述和现场图像，Agent 搭建仿真、编写并测试控制程序，开发者随后将程序部署到真实机械臂上。

![](https://mmbiz.qpic.cn/sz_mmbiz_gif/zBXylMy1OfM2GylqI5wlak47PDTmhe1IQicORia7z8p0XN1FxPDF7c1OibWE5gJ17XHQfYSym9RDbBzodVCUAlTOQ9CURRPYkKOLDglsR3FjzY/640?from=appmsg)

对应的真机演示：YAM Pro 机械臂从传送带抓取零食，并分类放入盒中。来源：Google 官方。

## 01模型、工作台、机器人插件，各管什么？

理解这套方案，先分清三个角色。

**Gemini 提供模型能力。** 在官方推荐配置中，Gemini 4 Hydrogen 负责理解指令与图像、进行空间判断、规划任务，以及生成和修改代码。

**Antigravity 提供 Agent 的工作环境。** 模型需要通过它访问项目文件、运行终端命令、调用工具、组织子 Agent，并查看执行结果。模型给出的判断，由工作台里的工具执行流程落实。

**Robotics Plugin 提供机器人领域的工具与操作方法。** 硬件接入、相机与机械臂标定、目标定位、运动规划、仿真构建、控制器迭代等工作，被组织成 Agent 可以使用的技能。里面既有操作说明，也有 Python 脚本、设备接口和 MuJoCo Studio 界面扩展。

![](https://mmbiz.qpic.cn/mmbiz_png/zBXylMy1OfPQ2aMkpN55WYkLwMPgjh0V1T3LDYD4AL5ibwiaicsAHDDlFs5ta4D4NZsVXyKZZIBMianBwysjFPoKJeCcKv1LRgnmWVTYh6V8XFM/640?from=appmsg)

按职责归纳的系统架构：程序承接任务、连接机器人，也是 Agent 可检查、可修改的对象

再往下，才是实际执行的控制程序、仿真器和机器人硬件。

这里开源的是 Robotics Plugin 这一层，采用 Apache 2.0 协议；Gemini 模型、Antigravity 宿主和外部依赖各有自己的提供方式与条款。理解这条边界，也就知道这个仓库能直接复用什么、接入其他系统时还需要补什么。

## 02一句任务，怎样走到机械臂上？

继续看分拣任务。

“把两类零食放进不同盒子”只是一个目标。要让机械臂完成它，系统还要获得摄像头画面、识别目标、确定空间位置，规划抓取与放置过程，最后把动作转换为关节运动。

这套插件将这些步骤拆成可以组合的能力。

例如，目标定位技能可以调用视觉模型识别物体，再结合相机标定与几何方法，把图像中的位置映射到机器人可使用的空间坐标。运动规划技能进一步处理机械臂能否到达、路径是否会碰撞，以及夹持物体后需要怎样绕开障碍。

Agent 可以根据任务，把这些能力组织成可执行的控制程序。程序运行时持续读取观测、调用规划与控制接口，并检查动作结果。

**Agent 把任务意图落实为可执行程序，程序再调用感知、规划和设备接口。任务逻辑因此可以被查看、修改和复用，也可以进入仿真与真机的验证流程。**

这也解释了一个容易混淆的问题：大模型参与机器人控制，并不要求每个伺服周期都调用一次大模型。

控制程序运行时，也可以调用视觉模型识别目标、提供判断；需要按固定节奏持续执行的设备控制，则由本地控制器承担。

FR3 的公开实现就有独立的本地高频控制进程。模型和 Agent 可以在较慢的节奏上理解任务、分析结果与调整程序；底层控制则在本地持续运行。

物理连接仍然依靠设备接口、厂商 SDK 和驱动。上层的 Agent 能力，建立在这些具体的机器人软件与硬件能力之上。

## 03两条闭环，怎样衔接起来？

**第一条是执行闭环：观察环境，决定并执行动作，再根据新观测调整。**

物体位置变了，需要重新定位；机械臂靠近目标时，需要检查偏差；放下物体后，需要确认结果。这条闭环让控制程序能够根据环境变化继续工作。

**第二条是开发闭环：生成程序，运行试验，分析结果，再修改程序。**

抓取反复失败，Agent 可以检查感知流程、调整接近方向、修改阶段安排，然后重新验证。这个过程改变的，是下一轮用来执行任务的方法。

![](https://mmbiz.qpic.cn/sz_mmbiz_gif/zBXylMy1OfMf0qlm9IrrbhicLS8G44Ycr7DdDtLMQjcic7NSUven4SHpZQwklFDyDiaYA7r1HD7oww9JSpoMmcdka6xCku9uqdUYhRElEibJqC8/640?from=appmsg)

开发闭环中的仿真试验：同一分拣任务先在 MuJoCo 中运行与验证，左下角为腕部相机画面

执行闭环可以持续运行；开发闭环则在需要调试、改变任务或改进程序时启动。

**同一个控制程序，在执行闭环中被运行，在开发闭环中被修改。执行产生的观测、视频和测量结果，又成为下一轮修改的依据。**

MuJoCo 在这套结构中的作用，也就清楚了。它提供一个 Agent 可以调用的物理实验环境：建立场景、运行控制器、观察物理结果，再测试修改后的版本。相应的评测工具还支持扰动测试、失败重放和新旧控制器比较，为修改提供依据。

在连接仿真与真机时，插件为 SO-101、YAM 提供了统一的设备桥接。上层控制器可以复用测量与命令接口，下面再切换到已经适配的仿真或真实设备。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/zBXylMy1OfNiaPiaUzGMxvYibO0Gb0yQup65So7pKVEOPv69eYWqboILYxKR2PKicN54Tycvbz29kOmxsAoP91Kggu9GQQkCUBXlkPAmtAEQynE/640?from=appmsg)

官方信息图：接入、感知、规划、执行、验证五步，同一份控制器连接 MuJoCo 仿真与真机

这减少了两套控制代码之间的重复工作。真实的摩擦、标定误差、传感器条件等差异，仍需要在部署时处理；仿真通过，也仍要接受真机检验。

这里的迭代，主要发生在场景、任务逻辑、感知流程和控制程序层面，不能直接等同于模型权重已经持续学习。不同硬件的适配与长期运行效果，仍需在具体设备和任务上验证。

## 04它对具身 Agent 的启发，在哪里？

**机器人能力，可以在软件层组合和调整**

插件把操作方法、代码和工具入口组织起来，Agent 根据任务选择并组合这些能力，形成可执行程序。

分拣规则变化，可以调整任务逻辑；抓取步骤不合适，可以修改执行程序，再通过仿真与真机验证。对于现有硬件能够完成的任务，开发者可以沿着这条路径逐步适配应用。

对具身 Agent 开发者来说，值得借鉴的是怎样把机器人能力组织成可调用、可检查、可组合的接口，并让执行反馈能够用于改进程序。

**一个应用，可以贯通数字流程与物理执行**

Google 还展示了一个肥皂商店：Agent 帮助构建网页店面，并连接双臂机器人，在收到订单后摆出包装盒、拣选指定的肥皂，并从打印机取出感谢便条。

订单属于软件系统，商品和包装属于物理世界。通用 Agent 可以参与两侧的软件开发，再把它们组织成同一个应用。对开发者来说，机器人能力由此可以进入更完整的业务流程。

这也是为什么，评价具身 Agent 不能只看模型是否认出了物体，或者机械臂是否成功动了一次。还要看任务理解、软件编排、物理执行和结果反馈，能否共同完成用户真正需要的工作。

**项目与官方发布**

1. 项目仓库（Apache 2.0）：https://github.com/google-deepmind/robotics-antigravity-plugin

2. Google Developers Blog 官方发布：https://developers.googleblog.com/gemini-hydrogen-for-robotics/

3. Antigravity 工作台能力：https://antigravity.google/docs/features

**关键实现**

4. 感知与规划：skills/rgb-object-localization、motion-planning、visual-servoing

5. 迭代与评测：skills/iteration/SKILL.md、sim2real-gauntlet/

6. FR3 本地高频控制：skills/fr3-duo-control/scripts/fr3_arm_controller.py

7. 仿真与真机桥接：skills/mujoco-playground/scripts/playground_sim2real.py

具身Agent — 深度解构物理AI的前沿与边界
