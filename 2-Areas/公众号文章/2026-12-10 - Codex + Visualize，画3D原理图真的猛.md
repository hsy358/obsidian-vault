---
title: "Codex + Visualize，画3D原理图真的猛。"
author: "开源日记"
publish_date: "2026-12-10 15:33:16"
saved_date: "2026-12-10"
source: "wechat"
url: "https://mp.weixin.qq.com/s/GOwIHgRLDC_AS_9lV6GLnw"
---
# Codex + Visualize，画3D原理图真的猛。
大家好，我是熊叔，今天我们继续逛 GitHub。

平时上班啃文档、写方案，或者业余自学，碰到复杂原理你一般怎么搞懂？

比如 Agent 是怎么协作的、TCP握手流程、锂电池和V6发动机内部怎么运转的，只看文字描述总是觉得不够劲。

直接问 AI，它也可以给你出图，但是大多都是静态的，看不清楚。

最近刷到一个开源项目 Visualize，正好能解决这个问题。

只要给它一句话，它就可以根据内容切出3D物理模型或者2D算法图，并且还会顺便生成带有离线语音的交互课件，下面就是官方制作的涡扇发动机动态演示。

![](https://mmbiz.qpic.cn/sz_mmbiz_gif/VDCUoW3UiblK4iaxFyn3QvXLdWRShh2jbOJWhM6lic9Op8tSibww5mhwiciaBKLg3ib9tdNhotC2iaKcLE8H5mfPucye8EfEYzmsy48zQn7RXlhPIYI/640?wx_fmt=gif&from=appmsg)

仔细看就知道，这个图是动态的，看着很生动。

做出这个效果也很简单，在 Agent 里面问AI「喷气发动机是怎么样工作的」，就可以打包出一个完全离线的单文件HTML。

熊叔打开官方给的涡扇发动机3D HTML页面，整个界面如下图所示。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/VDCUoW3UiblLicIKogY13F4vp5W8zTQClFct7gDzB0VIuY4NibldLlOpET2XmYqL6BicWvVYzCMb0ibyJB2gOhtfVbrwfr4jtXiblWoEEmqCfBPWI/640?wx_fmt=png&from=appmsg)

顺着这张界面往四周看。

顶部有 7 个步骤切换和实时运行参数，涵道比 8:1、风扇推力 80% 跟着模型动态跳动，底部能一键切换客机和战斗机形态，还自带语音讲解和互动测验。

这套效果，拿来做科普或自学都很够用。

它内置了两套渲染引擎，会按你的提问自动分流。

一套专门画发动机、光刻机这类复杂设备，底层用 3D CAD 引擎，配合 Three.js 和 GLSL，能把里面的气流、火焰都实时算出来画给你看。

另外一套是关于LRU缓存、TCP握手、Transformer注意力机制等抽象原理的讲解，界面为2D交互面板，风格为博朗式的简洁工业风。

先看物理硬件这边，官方示例库里放了不少成品，比如这套六缸内燃机的曲轴联动剖面。

![](https://mmbiz.qpic.cn/sz_mmbiz_jpg/VDCUoW3UiblJEMD1AB8lpfby3kqMMKQPkavGyS4eIOCeV0KvZqkhoTewMpu9HN8f92CfaicAH66zAauXztDK2nic0ZZaasEfIHYhyZLSHdg64w/640?wx_fmt=other&from=appmsg)

还有极紫外光刻机内部的光路，鼠标一点就可以 360 度拆开来观看。

![](https://mmbiz.qpic.cn/mmbiz_jpg/VDCUoW3UiblKsn7udOCxq89LQa3kEpZyPQMicibMZuveuwicF4fWoSFj3ZlZMVqJVXaG5GzIPXWJPyjuCghj2EeJmlM6qmQ7SgZxGWb35BTzNn8/640?wx_fmt=other&from=appmsg)

前面几张是物理硬件的效果，另外一套2D交互面板引擎，熊叔随手在本地跑了一次。

这次我丢了一个开发面试里常考的问题，让它解释一下 TCP 三次握手和快速重传。

题一发出去，后台就自动切到算法引擎，最后打出一个 177 KB 左右的离线 HTML，切到第 4 步「丢包与乱序」时画面长这样。

![](https://mmbiz.qpic.cn/mmbiz_png/VDCUoW3UiblLdBibm78RNBVtzFp0sZ10FjfPG4BfQcvmlyfgfZ0ahOuX9HEElbssbBicg7OV2yq18TVesEMBo9kxXtnSRSyTibGO9micucbaloLQ/640?wx_fmt=png&from=appmsg)

图里可以看到，101 号数据包在半路丢了，后面紧跟着的 102、103、104 全被收进了底部的乱序缓冲区，101 的位置明明白白留出一个红色 GAP 空洞。

继续点到最后一步「快速重传」，触发 3 次重复 ACK 后整个过程更直观。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/VDCUoW3UiblJ5ibp8CERhZWHFGRrL2Nj2scyoncufRN3DADbhwqOBBSEDFicNJJDn4I4ic5UhIb9XeYZibXUBLQ0QC7zqd4ps80b62BdRAib4ZFuQ/640?wx_fmt=png&from=appmsg)

这时右上角的参数面板也会跟着模型实时跳数，拥塞窗口 CWND 减半到 5 seg，省下的 RTO 超时等待直接算出来是 272 ms。

左上角又加了一张互动测试卡，切到底部「Packet Loss」再把 Tune 里的 RTT 拉到 40 ms 以上，如果通过了就会出现验证提示，比直接啃 RFC文档要直观得多。

有人要好奇了，那它怎么防止 AI 胡说八道？

它后台强制跑一套 6 步流水线，流程看下面这张图。

![](https://mmbiz.qpic.cn/mmbiz_png/VDCUoW3UiblI1FNe4epBZNwHTmh7TcrF6lkN8YILVkHS0y9TWSlMjYL2aACM8ib2YEjcv8ibvbpMnOhQCqE6fVm7LGKSCoq8dMc7E4mvc2tTlA/640?wx_fmt=png&from=appmsg)

先把数学模型搭好并验证没问题，再用这个模型来生成画面、计算数据和设计互动题。这样所有内容都有统一的依据，不会出现画面是一回事、数据又是另一回事的情况。

再启动无头Chrome验收，如果有错误、出现NaN或者文字重叠的情况就直接打回重做。

最后另开两个互不串通的独立审查员，一个审代码逻辑，一个看页面截图，两边都点头过关才配音出稿。

前面熊叔做 TCP 三次握手案例时，两个独立审查员就已经配合上了。原本第一次无头 Chrome 检查已经亮起绿灯，没想到这两个审查员还是同时打回，要求重新修改。

审逻辑的查出纯握手 ACK 错扣了序列号，看画面的从截图里挑出 SERVER 卡片右边缘切边了、标注气泡压住了标题，硬是返工修到第二轮才一起放行。

## 怎么安装上手

直接打开 Codex，让它帮你安装。

```
安装 https://github.com/Aaryan1524/Visualize.git
```

等个几十秒钟就可以装好了，然后打开一个新的对话框，输入下面这句话。

```
BASH/visualize explain how a V6 engine works
```

注意第一次配音的时候会自动下载一个大小为90MB的 Kokoro 离线语音模型，之后即使断网也可以继续播放声音。

最后会产生一个HTML文件，可以直接双击打开查看。

## 写到最后

熊叔也简单测过了，给大家说说感受。

先说速度，它不追求快，图的还是稳和准。我拿 6 步 TCP 课件实测下来，从仿真、浏览器验收到两轮返工，整个过程花了不少时间，Token 消耗也挺大。

最后输出的 HTML 推荐分辨率为 1280×800 以上，只能在电脑上看，想在手机上看要想想其它办法。

如果经常做技术科普、写课件，或者是想要把一些复杂的东西说清楚，那就值得一试。

有需要的可以试试看。

开源地址：https://github.com/Aaryan1524/Visualize

最后点击下面卡片，关注开源日记。

持续发现有趣的开源项目，感谢阅读，我们下期见。
