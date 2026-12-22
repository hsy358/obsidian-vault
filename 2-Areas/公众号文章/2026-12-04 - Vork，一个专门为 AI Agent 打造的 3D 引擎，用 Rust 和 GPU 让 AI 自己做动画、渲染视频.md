---
title: "Vork，一个专门为 AI Agent 打造的 3D 引擎，用 Rust 和 GPU 让 AI 自己做动画、渲染视频"
author: "猩猩程序员"
publish_date: "2026-12-04 11:52:38"
saved_date: "2026-12-22"
source: "wechat"
url: "https://mp.weixin.qq.com/s/Ogo4d9zYZlOI1qWBv0z_ug"
---
# Vork，一个专门为 AI Agent 打造的 3D 引擎，用 Rust 和 GPU 让 AI 自己做动画、渲染视频
如果你经常使用 AI 编程工具，比如 Claude Code、Codex，可能会发现一个问题：AI 虽然能写代码、生成网页，甚至能帮你制作小游戏，但是一旦涉及 3D 建模、动画制作、特效和视频渲染，就比较麻烦了。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/fBPboXqcmavetprvoD6SnFZ0qZncTtkIPic2urrcLG6nAKV5XZPT2B85GwTsxiaUS3BqSXBiaTzBsuSWFIhK1mp5nY9sMFQdB8R9J1JicVY23ZQ/640?wx_fmt=png&from=appmsg)

传统工作流通常需要打开 Blender、Houdini、Nuke 等专业软件，再通过各种操作完成建模、动画和渲染。即使 AI 能帮你写脚本，也很难做到快速修改、预览和反复调整。

最近发现一个挺有意思的开源项目：**Vork**。它想做的事情就是让 AI Agent 直接通过代码创建 3D 场景、制作动画、添加特效，最后利用 GPU 完成渲染。

项目地址：https://github.com/voyager-so/vork

官网：https://vork.world/

## 一、Vork 到底是什么？

简单理解，Vork 是一个专门面向 AI Agent 的 3D、视觉特效和动态图形渲染引擎。

它使用 Rust 编写，底层通过 Vulkan 和 Metal 调用 GPU 进行渲染。

这里有一个比较重要的设计思路：**Vork 不是让 AI 直接生成一段视频，而是让 AI 写代码，通过代码生成真正的 3D 场景，再由渲染引擎输出视频。**

举个例子，你可以直接告诉 Claude Code：

帮我创建一个玻璃材质的国际象棋棋子，放在大理石桌面上，镜头缓慢环绕棋子，画面要有真实的光照和反射效果。

接下来 AI 就可以通过 Vork 创建场景、调整材质、设置灯光、安排摄像机运动，然后进行渲染。

如果第一次效果不理想，还可以继续让 AI 修改场景代码，再次渲染，直到达到预期效果。

整个过程有点像让 AI 自己操作一个 3D 制作工具，只不过它不需要通过鼠标和键盘操作复杂的软件界面，而是直接修改代码。

## 二、它和 Blender 有什么区别？

Blender 大家应该比较熟悉，它是一个非常成熟的开源 3D 制作软件，可以完成建模、材质、动画、渲染等工作。

Vork 和 Blender 最大的区别，并不是谁能做更多效果，而是它们面向的使用方式不一样。

Blender 更偏向传统的人工创作流程，设计师通过界面操作完成建模、调整材质和制作动画。

Vork 则是从 AI Agent 的工作方式出发，让 Agent 通过代码描述场景，再调用渲染引擎完成输出。

比如你想让一个物体旋转 360 度，在 Blender 中可以通过界面设置关键帧；在 Vork 中，AI 可以直接编写对应的场景和动画代码。

这样做有一个明显的好处：场景可以通过代码反复修改，也方便 AI 自动化执行。

当然，Vork 并不意味着 Blender 已经过时。对于复杂建模、人工精细控制和成熟的制作流程，Blender 依然有很大的优势。

## 三、Vork 不只是 3D，还支持 2D 动态图形

除了 3D，Vork 还支持 2D Motion Graphics，也就是动态图形制作。

例如：

- 制作动态数据图表。
- 给视频添加动态字幕。
- 制作产品介绍动画。
- 制作标题、文字和图形动画。
- 将文字、形状和视频组合在一起。
这意味着它不仅可以用来生成 3D 动画，也可以用来制作一些宣传视频、数据展示动画和产品演示内容。

对于开发者来说，这个能力很有意思。

比如你想制作一个数据可视化视频，只需要告诉 AI 数据内容、动画风格和展示方式，Agent 就可以通过代码组织画面，再交给 Vork 渲染。

## 四、Vork 的性能怎么样？

Vork 比较强调 GPU 渲染性能。

官网展示了两个比较有意思的测试案例。

第一个是渲染相同的十秒视频：

- Vork：47.1 秒
- Blender EEVEE：88.1 秒
按照官网给出的数据，Vork 快了约 1.87 倍。

第二个案例更加夸张：生成一百万只鸟，每只鸟都有自己的飞行路径。

在 NVIDIA L4 上，Vork 完成 192 帧、1080P 的渲染耗时 97 秒，而 Blender EEVEE 的预计耗时为 13 到 18 分钟。

需要注意，这些是项目官方公布的测试数据，不同场景、画质设置和硬件环境下，实际表现可能会有区别。

不过可以看出，Vork 的设计目标之一就是尽可能缩短 AI 修改场景之后的等待时间。

毕竟 AI Agent 生成内容时，往往需要经历多次修改和渲染。渲染速度越快，整个自动化创作流程就越顺畅。

## 五、如何安装和使用？

Vork 支持 macOS、Linux 和 Windows，不过对显卡有一定要求。

- macOS：需要 Apple Silicon，macOS 15 或更新版本。
- Linux：需要较新的 NVIDIA 或 AMD GPU。
- Windows：需要较新的 NVIDIA GPU。
如果使用 Windows，可以通过 PowerShell 执行：

```
irm https://vork.world/install.ps1 | iex
```

安装完成后，重新打开终端，创建一个项目：

```
vork init my-shot
```

进入项目目录：

```
cd my-shot
```

安装 AI Agent Skill：

```
vork skills add
```

然后就可以让 AI Agent 帮你创建场景。

也可以自己运行渲染命令：

```
vork render scene.json --profile std/previs --out preview.png
```

这里的 `std/previs` 可以理解为预览渲染配置，主要用于快速查看效果。

确认场景没有问题之后，再使用最终渲染配置：

```
vork render scene.json --profile std/final --out final.png
```

另外，Vork 还提供了 Cloud GPU 方案。如果本地显卡不满足要求，可以考虑使用云端 GPU 进行渲染。

## 六、Vork 有什么值得关注的地方？

我觉得 Vork 最值得关注的，并不是又出现了一个 3D 渲染引擎，而是它尝试改变了 3D 内容的生产方式。

以前我们想制作一个 3D 动画，需要学习建模软件、材质、灯光、动画和渲染等一系列知识。

现在有了 AI Agent，很多工作可以交给 AI 完成。开发者只需要描述想要的效果，AI 负责生成场景代码，渲染引擎负责把代码变成最终画面。

这也让 AI Agent 的应用范围进一步扩大。

例如，自动生成产品展示视频、制作游戏宣传动画、生成数据可视化视频，甚至构建自动化的 3D 内容生产流水线。

当然，Vork 目前还处于 Research Preview 阶段，许可证采用 Source-available 模式，免费使用不代表可以不受限制地用于商业项目，使用前需要仔细阅读许可证。

**总结一下：** Vork 是一个很值得关注的 Rust 开源项目。它把 AI Agent、代码生成、GPU 渲染结合起来，让 AI 不只是生成文本和图片，还能够通过代码真正创建 3D 场景和动态视觉内容。

未来如果 AI Agent 能够直接完成建模、动画、渲染和视频制作，那么传统内容生产流程可能会发生很大的变化。Vork 正在尝试朝这个方向迈进。
