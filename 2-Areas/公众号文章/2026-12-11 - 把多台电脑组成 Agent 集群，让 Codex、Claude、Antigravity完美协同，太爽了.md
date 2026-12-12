---
title: "把多台电脑组成 Agent 集群，让 Codex、Claude、Antigravity完美协同，太爽了"
author: "苍何"
publish_date: "2026-12-11 19:24:39"
saved_date: "2026-12-12"
source: "wechat"
url: "https://mp.weixin.qq.com/s/1NrT_ogmpIRdH3GojNWIQQ"
---
# 把多台电脑组成 Agent 集群，让 Codex、Claude、Antigravity完美协同，太爽了
这是苍何的第 638 篇原创！大家好，我是苍何。

最近以 Orca 为首的 ADE 工具（Agentic Development Environment）非常火。

ADE 你可以简单理解为，把 Claude Code、Codex、Antigravity 全放在一个工作台，并行的调用一群不同的 Agent 为你干活。

其实早在半年多前，我自己的产品 WesSight 同样也是做的这个事。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/zw8bZHsVSaClM1cNiaiaTtqyXtzia3ObPk3pxe0L7g5fJ2xI7EU9KfdUoRtUJ0Xb96ca1LDjUXjRvBP9x8JcJkfVAZpe3znsK3L6w3kXna33Y8/640?from=appmsg)

我试过 T3  Code 和 Orca，在很长一段时间，我都很佩服他们的设计，以及对 ADE 的理解。

T3  Code 更为简洁和容易上手，比较适合单纯用来做个人独立开发产品或者小的任务需求。

![](https://mmbiz.qpic.cn/mmbiz_png/zw8bZHsVSaCiah7fZVkYfSiakZiaGr54k6BxKSVLZibfWzIZ3IoWmiaEfscqVDGHqxBbh3F9p7hxPtVy6IserT2YVhD4rOvm2iaaUUNHD4RNubW0I/640?from=appmsg)

Orca 的优势是 worktree 和 bot，但上手比较复杂以及不那么友好的交互体验。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/zw8bZHsVSaBLgD92PMjSnq4bRwz5gEHQkvWIic7DZEeEEauRVjPPTEwokhJORwwYQYXUVc0OVzQ5G6GNO14RnSkJeFZear8qicxAfSZTVLYHM/640?from=appmsg)

ADE 是站在 Harness 之上，想解决的是人和 Agent 之间如何协作、调度、交接和验收的问题，但貌似以上工具都没很好解决这个问题，特别是同时开多个窗口任务，人的注意力就成为了瓶颈。

特别是对于团队协作，人和 Agent 如何更好的配合以及上下文，T3  Code 和 Orca 就显得有点无助了。

而且对于不少朋友本地如果没有 Claude、Codex 这些账号，ADE 工具也用不起来。

我最近尝试切了新的工具，叫 Mira，简直让我大为震惊，我愿称为真正的 ADE，给了一种全新的人机协作体验。

这个是我同时开了十几个 Agent 开发的小游戏平台，从产品设计到开发、测试、代码审查全是各类 Agent，比如 Codex 负责产品设计，Antigravity 负责开发，Claude 负责总指挥和代码验收/。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/zw8bZHsVSaARPiauBW3gh3rsW6j7tK8ico8fyweTbmMo71tyjJkzc18VXPN4fEaJJ8ErFIUYeNOB7OKM4eJicQ9UVRWhsJtrvdNDbef4zx4zrQ/640?from=appmsg)

这个看板，是设计 Agent 设计完方案之后，同时安排了十几个开发 Agent 并发的在跑小游戏制作，以及聚合平台的开发。

我特地录了个屏，大家可以感受下，全程是 Mira 指挥这些 Agent，自己派活，自己去跑，我给的指令是，最终给我验收成品。

我在 Mira 里面建了一个频道，把这些 Agent 都放在了一个群里。

![](https://mmbiz.qpic.cn/mmbiz_png/zw8bZHsVSaC0xrjicMnnqkAcbUicLT4ekNpvcpU3PemPmS4lmAPgrBHVD7TPA378pGBlocX5C47mCxbaNtU7SDXsRrzQ5jYypXey1VAcRjM0Q/640?from=appmsg)

每个助手，我单独配置了 Agent 和模型，以及对应的技能。

![](https://mmbiz.qpic.cn/mmbiz_png/zw8bZHsVSaCG7EMk9OqaJZic4B5uEx1ySiceaUj238oUv2hPXLGtnCdia0U2H6OPz5XRToQeLhODSn6ywkBZIHpWWbvIJVHmrNnAUBE1ictM5Rc/640?from=appmsg)

主流的都支持，还能自己配 APi，不想配的也可以用官方提供的。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/zw8bZHsVSaD5w0SRgiaF7iagEOs734506UaDpsKfqQcx5JYYvrEoicVibK1gTp2HBMvHiauYQACuoPbIEuGLpramEXsQ9AIRL7C2fxL2GpEyt4gM/640?from=appmsg)

里面默认的助手 Mira Bot 充当了大总管，这个要配更强一点的模型，具备统筹策划的能力，我直接配置的是 Claude Opus 5.5。

如果你的号被封了，或者额度用完了亦或者还没有号，也可以直接在 Mira 里面使用个人额度。Opus 5.5、Fable 5.2 都是可以随便用的。

![](https://mmbiz.qpic.cn/mmbiz_png/zw8bZHsVSaCkS0xArtEUsmPUp9OickbNCrOAfibCCccY0nxFHJb8py1sibWbzjTB9ZHh2YlYvQtk8iatqFaRXSiciaGicicYZeUkeeoBRV50icvFLTxM/640?from=appmsg)

你如果买了 Codex、Claude、Gemini 的订阅，你完全是可以使用本机账号的。然后用量额度可以自己在上面看。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/zw8bZHsVSaClu4PrVxgFhDTSJAqyicrJPxPl3LKtwpQWLWF2rRcAorY81iafPr7FCibjM5ciaRcshicTfkPZcibRz7lupXUmlicJWE4U3icMr1fDfJk/640?from=appmsg)

最后只需要我来核查一下是否符合要求，我的注意力由十几个最终就只变为了一个最后确认结果，而且并发开发，速度是真快啊，一下就做好了十几个游戏加平台。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/zw8bZHsVSaC1iaibwoWzBOaRC7VS3W16rk1ez9vPZrY0MLJ2ibr08gaNeUq900CHcbGibOK0AVMRqgQwIGXMBreFWaKMqkibMGSiaZPA3D8iczID7Q/640?from=appmsg)

但是如果是单纯的多 Agent 并发跑，这个并不是什么特别牛逼的点，因为如 Orca 这些也照样能做到。

我真正为之兴奋的是，团队和 Agent 集群之间的合作。

我想想，该怎么表达。

如果你同时有几台电脑，或者有一台手机智慧多台电脑跑不同的 Agent 任务的需求，那请相信我，你一定要试一试。

Mira 把不同的主机电脑都作为一个空间，同一个账号登录后，就能丝滑的切换到所有的空间，而且，这个几乎是 0 延迟，这点 Orca 有时候连接还会卡一会。

然后你还可以把这些不同的空间组网，直接@一下，就能让不同空间下的 Agent 干活。

![](https://mmbiz.qpic.cn/mmbiz_png/zw8bZHsVSaAFfwKSXWibiaTAy8sTO7ID1cRU1qbSro4rZqCwmYJY0IKzc3sepMwDgluImdemPuJEDDYOsqDCrZvrK9JegsBgRQ9Bv5VGmeOiaM/640?from=appmsg)

这个就很有意思了，比如你可能有些机器配置好，跑点复杂的 Agent 或者模型任务，有些适合沉淀隐私数据上下文，用这种方式，就相当于，配了一套 Agent 集群。

我现在已经把我的 macbook、macmini、MacStudio 全部组网，非常享受这种感觉。

在 Mira 里，分人和 Agent，你邀请你团队伙伴来你的空间，给他指定特定的助手，配权限和额度，他就可以直接使用你设置的 Agent 帮你一起干活。

比如我在 Mira 里建了一个视频制作团队，把编导、动画制作、剪辑、多平台同步这些 Agent 都放在了群聊，我还邀请了另外一个人类来负责帮我执行。

![](https://mmbiz.qpic.cn/mmbiz_png/zw8bZHsVSaBPBvJEoQdYgMbeO506zvib06y04EeOwBKOb9JNhiaTBRtwcUywiaNcuniasEuWJpY0uPoic1fQMbicAtwxGkrCprBx8XrjGxyzkI98Y/640?from=appmsg)

虽说现在 code to vidio 很厉害了，但我觉得，人在里面始终是需要的，包括判断、审美这些落点，没有人，Agent 自己做不好。

比如我现在要出一期 DeepSeek harness 的保姆级教程的视频，我直接在这个频道（群）里面@我的 AI 秘书 Mira Bot。

它就会安排编导去根据我预设的 skill 调研选题，帮我出脚本。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/zw8bZHsVSaCq6Zf6w930gg0Dp56B4jpC3icJw5PhH9Yo6ayCeOicEZneNibKj1kJic1BQkUUPO7GjGeObdlylHGicYcDic75IsFoz7icJGWZgibdTwc/640?from=appmsg)

脚本出来后，想要立马可用是不可能的，AI 写的东西，多少还是味道大，是需要人来进行多次调整的。

如果，有这么一个对语言很敏感的人，就比如苍何，来帮你手动调，你一定会很开心吧，那么，现在 Mira 中，你@一下人，他那边登录的 Mira 账号，他就能看到这个消息，他能回复你，也能指挥编导去重新写稿，他也能自己改，然后发你看。

![](https://mmbiz.qpic.cn/mmbiz_png/zw8bZHsVSaACVVMbRt6OUxKyNzZkCB18znqEd3m7ibUgNyPlsFStFZricFZiaVVnJWlv7hjQNqJiaD0arz1s8uBpXHHzFwxw67xt0tNTgcDog7k/640?from=appmsg)

这里的 he cang 就是我的小号，但未来可能会是一个很优秀的伙伴来负责这个事，也就是说，你们团队和一堆的 Agent 就在这个空间下的当前频道，就能很好的协作完成视频的创作。

在经过多轮的修改后，稿子终于能用了，就可以@视频制作来做视频，他也会调用我调好的技能，但这个工作以前是我自己一个人，反复调，直到满意为止，现在我也可以让一个更懂视频，更有审美的人，来辅助我一起。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/zw8bZHsVSaBbsj68dD6lUxu9c0p66ZVbILGIx4CYia9EdTkLublpocfyVDcWaHR7YTYOmib3icGJGEPUaoicf7KXtYibicPdRPbIMEo8aDpLJyhvg/640?from=appmsg)

而这些助手的权限、token 额度，甚至可以直接用我本机的，也可以用空间的，还能用我个人的。

你可以把你的额度分享给团队成员共用，转多少是自己可以定的。

![](https://mmbiz.qpic.cn/mmbiz_png/zw8bZHsVSaAjm2fAPVibwzHCmmVPj4YxbOvy4VeKrpSj1CzYLREcesthicyfOP9ft0I5llasQflyagkBZ9VIDF0cc18NsFnMTETV6iaFACoqcI/640?from=appmsg)

可以在空间加协作或者观查成员，其中协作的成员免费是 2 个，plus 的话空间最多能加 6 人。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/zw8bZHsVSaAApqbiaLoV4icOSrZqCFkVkYcL2ibbJol9KawDdyjV6zgoy70WpcllibeyVnfK4ovFmv7PweKSJuUX0bgCuEelO2ciatuVcjOWI8YY/640?from=appmsg)

人和 Agent 之间如何协作、调度、交接和验收。在 Mira 里面我看到了不错的形态。

我已经在减少使用 T3 Code 和 Orca 了，甚至我把在 Orca 中建的视频团队都搬到 Mira 了。

导入也挺方便的，能一键导入 cc-switch 模型配置。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/zw8bZHsVSaB8s2wtx01qmE9KIfiaTPYqR8JEUiamOxR9o9Ry6qZkV3UJO4k3LacqEM5onC2QibicmeohqgxgmsghDZAsuvVypmnibI0HIbjTOeuc/640?from=appmsg)

Claude. Code、Codex、T3 Code、Orca 也能一键导入到 Mira。

![](https://mmbiz.qpic.cn/mmbiz_png/zw8bZHsVSaA9LT2WWuM2uHV3FqicYvWx1JehcBNfuTYnf1diaMEhJcaQP4Zh7Zr9FDnNicxN7klias7LZ72dXCYH9LiaAhUsYIdtdqAcoSsPtmTY/640?from=appmsg)

可以自行选择导入方式。

![](https://mmbiz.qpic.cn/mmbiz_png/zw8bZHsVSaCP4BT2V2ddyfuiaK9cgWMfqlteOT94mw3UUC9aDJJgsO0q0qZqRcekhwJCmzr0PxRjketJRcTOFdicvvNy9BM40Ec7X0RbzsBCo/640?from=appmsg)

Mira 我使用下来可以说是 ADE 界的天花板了，不氪金也完全能用，但你本地得有自己的订阅，但如果，你想用 Claude、Codex 这些，又搞不到账号，你也可以在 Mira 上氪金，他们号称比官方价便宜。

如果你感兴趣，可以去试试。

你可以用我的邀请码：7PY5ZAB9，我们都能获得额度，然后去多吸一口肥波，哈哈哈。

Mira 地址我也贴一下，防止有人搜错了。

> Mirasim.ai/r/a-7py5zab9

我买了 10 刀的 token，配合着自己本地的订阅在用，挺舒服的，主要我的 Claude 是 por 没法用 fable 5.2，适当奖励自己吸上一两口，舒服。

Mira 还是有蛮多功能值得探索的，篇幅有限，也没办法一次全部分享完，期待下次有更多好玩的能再分享给大家。

越往后，感觉注意力管理会成为人和人拉开差距的地方，我们需要 Super Agent，对于绝大多数任务，应该是由更强大的总控 Agent 管一群执行 Agent，自行拆并行工作流。

主控先决策，最后再由人来判定。

这个过程，如果需要团队配合，怎么分配资源和上下文，如何跨空间合作，我不知道终极答案是什么。

但，我在 Mira 里看到了很不错的形态，

---

## 🧭 小助核实补充（2026-12-12）

> 研究笔记：`2-Areas/AI-Agent-研究/2026-12-12 - Mira (原 Mirasim) - Agent Workspace 三层模型 会话互联协议 额度治理与德勤落点.md`

### ⚠️ 必改的 3 处

| 文中口径 | 2026-12-12 实况 |
|---|---|
| 「Mira 地址：Mirasim.ai/r/a-7py5zab9」 | **旧域名**。2026-12-02 已改名 **Mira**，主域名 **mira.pro**（`mirasim.ai` 仍 301 到同站）→ 对外分享请用 `mira.pro` |
| 「协作成员免费 2 个，Plus 最多 6 人」 | **Free = 本机 ≤3 人**；Space Plus = 6 人（额外席位 $6/月）；**云协作空间 = 5 协作席位 + 最多 100 观察者，单空间含所有者最多 25 人** |
| 「额度分享给团队，转多少自己定」 | 需补四条硬约束：**最少 50 额度**、**转入后归空间所有、不能转回个人**、**成员退出余额留在空间**、**有效期 6 个月**；且**额度来源之间「绝不静默自动回落」**（用完一种不会自动切另一种） |

### ⚠️ 文章没说的三件要紧事

1. **Mira 是闭源商业产品**（运营主体 Mirasim, Inc.，官方 FAQ 明写「Is Mira open source? No.」）→ 与 Orca / T3 Code（均 MIT）不同，**不能进客户交付物，只能抄架构与协议**。
2. **中国大陆 / 香港 / 澳门不开放协作空间（云端）**：连接会被拒绝，**平台模型（Mira 额度）在这些网络下也不提供**；本机工作台 + 自有账号照常可用 → 国内落地的路径是「本机工作台 + 自己的账号 / API key」。
3. **分享链接会泄密**：官方隐私章写明「拿到链接的人都能看这段对话，**包括其中打印出的路径和凭据**」→ 不要把带凭据输出的会话直接发链接。

### ⭐ 文章没讲、但对交付最值钱的三段（已核验）

1. **会话互联协议**：Agent 之间不是靠人手搬运上下文，而是 5 个工具（`list_sessions` / `read_session` / `send_session_message` / `read_session_message` / `start_session`）+ 一整套硬限流（消息 ≤8KB、摘要 ≤2KB、连发 ≤30 条、**接力链 ≤24 跳**、**乒乓熔断 12 条/5 分钟**）+ 消息账本落盘 `~/.mirasim/messages/`（90 天，不上传）。
2. **「目标空间」编排模型**：把对话收敛成一份**只读规格**（预期结果 / 验收标准 / 范围 / 边界 / 不包含的事项 / 关键决策与假设 / 未决问题）→ 人确认 → 拆任务图（看板 + 关键路径）→ 执行 → **按证据核对验收标准**。
3. **额度与审计治理**：空间额度 4 种分配方式（不限 / 固定均分 / 定期均分 / 按人均分）+ 按累计用量的个人上限 + 组织层（席位池 + 额度池 + **审计日志导出 CSV** + SSO/SCIM）+ **「以管理员身份进入」必须留痕并通知空间成员**。
