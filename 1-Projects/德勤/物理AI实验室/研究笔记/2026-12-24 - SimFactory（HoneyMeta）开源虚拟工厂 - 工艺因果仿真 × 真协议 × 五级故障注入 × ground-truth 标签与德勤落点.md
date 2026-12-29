---
title: SimFactory（HoneyMeta）—— 开源虚拟工厂（工艺因果仿真 × 真协议 × 五级故障注入 × ground-truth 标签）与德勤落点
date: 2026-12-24
type: research-note
subject: github.com/HoneyMeta/SimFactory（AGPL-3.0 / Python + Vue3 + three.js / 2026-11-12 建仓 / ⭐31 fork 10）
tags: [数字孪生, 虚拟工厂, 工业AI, 仿真, OPC-UA, Modbus-TCP, MQTT, 软PLC, 故障注入, ground-truth, 工艺模型, 交付包, 混合产线, 安全写入门禁, 许可红线, 德勤项目]
related_notes:
  - ../公众号文章/2026-12-24 - 开源虚拟工厂，让工业 AI 提前完成仿真测试.md
  - 2026-11-17 - Apple HALO - 感知式人形机器人全身动作（纯仿真数据 + 零样本 sim2real 91%）与德勤 Physical AI 借鉴点.md
  - 2026-12-22 - Talos Engine（Cadarn）- Rust 写的 AI 原生游戏与训练仿真引擎（Argus 可见性层 × 确定性验收 × 数字孪生插件）与德勤落点.md
  - 2026-12-12 - World Labs Atlas - 自回归视角合成统一 3D 重建与生成 与德勤 Physical AI 落点.md
  - 2026-12-22 - Vork（Voyager）- Rust 写的 AI Agent 专用 3D VFX 渲染引擎（可证伪验收 × 场景即代码 × 基准诚实披露）与德勤落点.md
---

# SimFactory 分析（2026-12-24）

> **一句话**：HoneyMeta 的 **SimFactory**（前身 HoneyFactory）是一个**开源虚拟工厂**——用**工艺模型**算出整个厂的点位，通过**真 OPC UA / Modbus TCP / MQTT** 服务器把信号发出去，让 MES、SCADA、工业 AI **在"像真厂一样的"环境里被开发和测试**。
> ⭐ **它最值钱的一条不是渲染，是「ground truth」**：故障区间、零件谱系、真实缺陷全部被记录 → **可以直接给 AI 算法打分**。这是我们工业/政务交付里最缺的一环——「拿什么当答案」。
> ⚠️ **许可红线：AGPL-3.0（copyleft + 网络条款）** → 不可链接进闭源交付物，定位为「独立部署的第三方仿真环境 + 自研接口层」，法务须确认。

---

## 0. 事实核实（2026-12-24 抓取）

| 项 | 核实结果 |
|---|---|
| 仓库 | `github.com/HoneyMeta/SimFactory` ✅ 真实存在（前身 **HoneyFactory**，改名保留兼容） |
| 建仓 / 最后推送 | **2026-11-12** / **2026-12-24**（当周仍在推，⭐31 fork 10 issue 1 → **6 周龄早期项目**） |
| 许可 | **AGPL-3.0**（GitHub API `license` 字段确认 `AGPL-3.0`，非 NOASSERTION）→ 🔴 copyleft + 网络使用条款 |
| 语言 / 栈 | Python（FastAPI + **asyncua** + **pymodbus** + **amqtt**）+ Vue 3 + **three.js**；Electron 桌面壳 |
| 主页 | https://honeymeta.com/virtualfactory/ |
| 姊妹项目 | **SmartMOM**（同团队开源 MOM/MES，SimFactory 厂区的标准交付包就是 SmartMOM 的接入格式） |
| 商业分层 | **SimFactory Training Edition（智能仿真工厂 实训版）是商业加购，不在仓库里** → 开源仓给的是「基础设施」不是完整产品 |
| 定位 | 教学平台 + 工厂仿真 + 调试投运（commissioning）+ 工业 AI 测试床 |

### 0.1 公众号原文性质（须记一笔）

- 公众号「**Rove Bot**」2026-12-24 12:00 发出，是**微信「贴图号」格式**（`appmsg_type = 9`）→ 正文主体是 **5 张长图**，文字只是摘要。
- 已抓图落盘 `1-Projects/德勤/物理AI实验室/公众号文章/images/2026-12-24_开源虚拟工厂_0{1..5}.png`，并做图内文字转录（正文见同目录公众号文章笔记）。
- ⚠️ **公众号截图里的端口是自定端口**（OPC UA `48473`、MQTT `18871`、Modbus `1500`/端口 `5020`、MQTT client `11871`），**官方 README 默认值是 OPC UA `4840` / MQTT `1883` / Modbus `5020` / Web `8800`** → **对外引用一律用官方 README 口径**，别拿截图端口说事。
- ⚠️ 公众号自己最后一句就写明「**前期仿真测试不能替代真实工况验收**」——这句要抄进我们的交付物免责段。

---

## 1. 核心机制：四条「为什么它的数据能拿来训练/验收 AI」

### 1.1 ⭐⭐⭐ 因果信号，不是随机假数据

> 官方原话：**"Causal signals. Every point is computed from process formulas, and stations influence each other (a colder pour produces more cold shuts downstream, a worn tool grows the bore size)."**

每个点位由**工艺公式**算出，工序之间**互相影响**。具体工艺模型（README 实读）：

| 域 | 模型 |
|---|---|
| 铸造 | 感应炉**能量平衡**、**球化处理**（nodularising）、**砂处理系统控制**、**铸件缺陷模型**（含**冷隔** cold shut） |
| 机加工 | **Kienzle 切削力**、**Taylor 刀具寿命**、**刀具磨损 → 缸孔尺寸增大**、**孔径测量检验（borescope）+ 检出概率 POD** |
| 通用块 | source / process / batch / buffer / conveyor / inspection / rework / assembly / split / sink / warehouse / worker pool / transport fleet |
| 随机性 | 参数为**分布与公式**、数据表（工艺路线、BOM、投产计划）、子模型、班次/休息、产品与订单、**换型矩阵**、**Weibull 失效**、有技能的工人走到需要他们的机床旁 |
| 动作级信号 | 机加工中心/造型线/机器人的**动作级信号**（门、夹紧、主轴、NC 程序段、气缸行程）带**毫秒时间戳**；动作故障（漏气的气缸导致节拍变慢） |

公众号图里给出的两条因果链（可直接当汇报示例）：
- **浇注温度下降 → 冷隔风险增加 → 检测发现缺陷**
- **刀具磨损 → 缸孔尺寸增大 → 尺寸检测异常**

### 1.2 ⭐⭐⭐ 真协议：写进去就是改仿真

| 服务 | 默认地址 | 官方说明 |
|---|---|---|
| Web UI / REST | `http://<host>:8800` | `/api/...`、WebSocket `/ws/<plant>`、OpenAPI 在 `/docs` 与 `/redoc` |
| OPC UA | `opc.tcp://<host>:4840/vfactory/` | NodeId `ns=2;s=<plant>/<device>/<point>`，AnalogItemType 带 EU 与量程，**HistoryRead 24h**，Alarms & Conditions 事件 |
| Modbus TCP | `<host>:5020` 起 | 一厂一端口、一设备一 unit、保持寄存器从 **1000** 起、默认 **float32 ABCD** |
| MQTT | `<host>:1883` | 内置 broker；`vfactory/<plant>/<area>/<device>/<point>`，写入走 `.../set`、回执 `.../set/ack` |
| MES 专用 | 同一 broker | `vfactory/<plant>/_mes/part`（零件事件）、`.../_mes/event`（生产日志） |
| 交付包 | `GET /api/p/<plant>/delivery.zip` | `points.xlsx`、`layout.dxf`、`models/*.glb`、`README.md` |

公众号截图里那个点位在三协议上的**同一语义多地址**映射，是这套东西的工程核心：
```
OPC UA : ns=2;s=Foundry-Housing/OPC1/Monitoring/Spindle1/ActualSpeed
MQTT   : vfactory/Foundry-Housing/machining/OPC1/Monitoring/Spindle1/ActualSpeed
Modbus : Unit 1 holding registers 4x 1002 float32 ABCD
```
**一个点位，三协议三地址，写任意一处，其余处同步变化** → 这正是真厂集成该有的样子。

### 1.3 ⭐⭐⭐ 五级可控 + 网络故障

- **协议 × 设备 × 点位** 三维故障注入：`disconnect / bad quality / delay / jitter / loss / frozen / stuck / drift`（断连、坏质量、延迟、抖动、丢包、数据冻结、卡死、漂移）。
- **网络模型**：链路、交换机、网关故障会**沿设备→网关路径同时作用在三种协议上**；网关在链路断开期间**缓存 MES 报表**。
- **协议设置项**：Lenient Typing（int32 ← float32、字符串 `"12.5"` 强转）、Out-of-Range Writes（拒写 → OPC UA `ReadOutOfRange` / Modbus 异常码 `03` / MQTT 失败回执）、Modbus 字节序 float32 ABCD。
- 注入界面还能选**「同时影响 MES 网关消息（`_mes`）」**。

### 1.4 ⭐⭐⭐ Ground truth（**本篇最值钱的一条**）

官方原话（信号中心界面内嵌）：

> **"No active communication faults. Fault intervals are recorded as ground-truth labels in datasets. You can also schedule them in the Scenario timeline and test scripts."**

翻译成人话：
- **每个零件的完整谱系与真实缺陷都被记录** → 可以拿 MES 或 AI 算法去对「到底发生了什么」打分；
- **每一段故障发生的时间区间**就是数据集里的 **ground-truth 标签** → 异常检测模型可以按区间对账；
- 场景（scenarios）= **定时故障 + 操作员动作** → 可在时间轴与测试脚本里调度。

⭐ **这就是「拿什么当答案」的答案**。我们做工业/政务 AI 交付最缺的正是这个：**仿真数据必须有真值，否则只能演示，不能验收**。

---

## 2. 控制层与软 PLC（比想象的重）

- **自研软 PLC**：自己的编译器 + 虚拟机，跑**梯形图**与**结构化文本（ST）**；在线监控、forcing、断点、单步、运行中下载、**PLCopen XML 导入导出**、I/O 时序图、交叉引用。
- ⭐⭐ **Siemens 风格工程**：OB1 / OB100 / OB30、FB+实例 DB、FC、全局 DB、PLC 数据类型、变量表；**设备组态 CPU 1211C–1215C + 信号板 + 模块 + 自动地址 + 系统与时钟存储器**；工程树、块接口、监控表与强制表、诊断缓冲区、下载预览。
- ⭐ **指令行为在 CI 里与 PLCSIM Advanced 的录制对照校验**（"checked in CI against recordings made on PLCSIM Advanced"）—— 这是「指令语义对不对得上真 PLC」的**可执行对拍**，和我们既有「对拍闸门」范式同族。
- **规则检查 14 条**（如缺联锁、停止按钮被接成 NO）、SFC → 梯形图转换、SCL 导入导出（给西门子编程软件用）、PLCSIM Advanced 连接器。
- **实体 PLC 可接管虚拟工位**：经 Modbus / OPC UA / **S7** 接管。
- **继电器/接触器电路仿真器**：复相量节点分析（交流+直流）、断路器/熔断/过载/接触器/定时器/按钮/限位/电机/变压器/整流；**14 种故障 + 维修 + 上锁挂牌**；GB/T 4728 风格符号、**10 MΩ 万用表双表笔**、接线任务用**网络等价性** + **通电测试**判定。

> 💡 对德勤的价值：**「PLC 指令语义对拍」和「接线任务用网络等价性判」** 两条都是「可证伪验收」的新解法——不靠肉眼、不靠 LLM 评语，靠**电路/网络语义等价**判真假。

---

## 3. 混合产线与真机接入（⭐ 最贴 Physical AI）

### 3.1 ⭐⭐ 混合产线四块模型

> 官方：`device`、`shadow`、`real_station`、`handoff`

- 真设备与真工位可以跑在**同一条虚拟产线**里；
- 设备离线时，**虚拟替身自动接管**（handoff）；
- 外部 PLC 可跑在**监控模式**，并给出 **real-vs-virtual 偏差表**；
- 软 PLC 可**作为 S7 服务器**给 HMI / SCADA 用。

### 3.2 设备接入面（很宽）

S7、Modbus TCP/RTU、OPC UA、MQTT、Mitsubishi SLMP、Omron FINS、HTTP/JSON、串口文本；点表来自设备模板 / Excel / OPC UA 浏览。

### 3.3 ⭐⭐ 自有协议接入范式

**设备适配器 SDAP v1（JSON over stdio 或 WebSocket）+ Python / Node.js / C# / C++ 四语言 SDK（Apache-2.0）+ 一致性检查（conformance check）+ 服务端够不到的设备走边缘 agent**。

### 3.4 ⭐⭐⭐ 工业写入门禁七件套（**直接抄**）

> 官方 Safety 段实读：**默认只读**；写入需要**时限写许可（write permit）且绑定到 PLC 程序** + **限值** + **联锁** + **看门狗** + **安全值** + **审计日志** + **「Stop all writes」总闸**；**硬件急停必须独立布线**。

⚠️ 但官方同时写明：**"Tested against protocol simulators only, not yet on real equipment."**（只在协议模拟器上测过，**尚未在真机上验证**）→ 见 §6 红线。

---

## 4. 交付包、投运与实验方法学

- ⭐⭐ **标准交付包**：`points.xlsx`（点表）+ `layout.dxf`（平面图）+ `models/*.glb`（3D 模型）+ `README.md`——**与 SmartMOM 的接入包同一格式** → 说明这是**行业可交换格式**，不是自造私有格式。
- ⭐⭐⭐ **raw-site mode**：把标签**按真实集成商口径重命名**（`S7.PLC2.DB10.DBD4` 这种），用来**测「AI 辅助打点映射」并对答案键**（"test AI-assisted tag mapping against an answer key"）。
  → 💡 这对我们是**新解法**：用**答案键**评测「打点 Agent」，与我们已有的「可证伪验收 / 哈希锁」同族，但更贴现场。
- **测试脚本**：步表 + 断言，跑在 REST / OPC UA / MQTT 三条通道上，可 UI 里跑也可**无头跑并出 JUnit XML 给 CI**。
- **API**：token 带 scope、厂区限制、有效期、IP 白名单；OpenAPI 在 `/docs` 与 `/redoc`。
- **实验方法学**（可直接抄成我们算法验收的统计口径）：**重复实验 + 95% 置信区间**、**全因子设计**、**多目标优化（遗传算法）**、**「fork from now」what-if 分叉运行**、**场景（定时故障 + 操作员动作）**、**带 ground-truth 标签的数据集**、**报告可导出 Excel/PDF/Word/PPT（可用客户模板）**、**3D 里走 SOP 流程**。
- **分析**：按设备的时间分解、WIP、交付周期、按周期 OEE、**瓶颈漂移分析**、Sankey 与 Gantt、能耗（峰值需求 + 分时电价）。

---

## 5. 教学侧（开源仓给的是"基础设施"，教学是商业版）

- 内置课程 8 门（工厂与设备基础、传感器与执行器、生产运营基础、PLC 控制基础 15 课、生产线仿真与优化（机加工）、铸造运营、MES 基础…）
- 课型：PLC 练习、按 KPI/预算/限值打分的产线任务、故障诊断、测验、**「指设备」**、MES 任务；教师可自建课程
- 班级：花名册导入、**每生一个沙箱（空闲即睡）**、自动评分 + **防作弊**、教师复核、故障注入、实时班级进度、成绩册导出
- 故障排查工单：接单 → 现场调查 → 诊断 → **上锁挂牌** → 维修 → 试车 → 写维修记录；**带安全否决项**评分；与标准路径并排回放；表单编辑器**保存前自动校验每种故障变体**
- 教师工具：班级看板（谁卡住、卡在第几步、卡多久）、单个或全班注入故障、暂停/广播/重置班级、评分权重可调 + **改动有审计轨迹**、A4 记分表带签字栏
- ⭐ **AI tutor 只给提示不给答案**（可选）、AI 辅助评分建议 → 「不越权给结论」的 AI 设计范式
- 教学 MES 在 `vfmes/`（工单、派工、报工、OEE、质量、SPC、追溯、库存）
- 设备级组件 **38 种**、训练场景 **24 个**（电机自锁 → 包装线；恒压供水、机器人握手、伺服轴、传感器台）
- 平台：角色 admin/engineer/只读 guest/teacher/student/组织管理员 + 审计日志；自托管或 **SaaS 模式**（账号/组织/席位/课程/成绩在服务器，厂区跑在桌面客户端）+ 席位离线签名授权文件 + TOTP 运维控制台；`VF_VISITOR=1` 访客试玩 30 分钟临时学生账号

---

## 6. ⚠️ 红线（汇报必须带上）

| # | 红线 | 说明 |
|---|---|---|
| R1 | 🔴 **许可 = AGPL-3.0** | copyleft + **网络条款**：**修改或集成后以网络方式提供 → 触发开源义务**。→ **不可链接进闭源客户交付物**；定位为「独立部署的第三方仿真环境（不改、不链接）+ 我们自研接口层」，且**须法务确认**；读方法、自研实现是安全路径 |
| R2 | 🔴 **安全机制未在真机验证** | 官方明写"仅在协议模拟器上测过" → **不可用于真机写入场景**；「写入门禁七件套」只作为**设计范式**借鉴，不作为产品能力承诺 |
| R3 | ⚠️ **早期项目** | 建仓 6 周、**⭐31 / fork 10 / issue 1** → 文档英文为主、破坏性变更频繁 → **引用锁 commit/tag**，不承诺版本 |
| R4 | ⚠️ **公众号端口 ≠ 官方端口** | 截图 `48473/18871/1500/11871` vs README `4840/1883/5020` → 对外一律用官方口径 |
| R5 | ⚠️ **它是"工业 AI 的测试床"，不是"工业 AI 算法平台"** | 里面没有工业算法，只有**可验证的仿真数据 + ground truth 标签**。汇报时不能说成"它提供工业 AI 能力" |
| R6 | ⚠️ **教学是商业版** | 课程/班级/评分/实训台属 **Training Edition（商业加购）**，仓库里只有基础设施 → 不可承诺"开箱即用的教学平台" |
| R7 | ⚠️ **数据出境** | AI 功能走 **OpenAI 兼容端点**（`VF_LLM_BASE_URL` / `VF_LLM_API_KEY` / `VF_LLM_MODEL`，**可接 Ollama 本地**）→ 政务/金融必须指向内网模型，否则引用就带走数据 |
| R8 | ⚠️ **它不是具身/机器人** | 是**产线级**仿真（软 PLC / 机器人单元 / AGV 是被仿对象），**不是**机器人本体控制栈 → 别与 HALO / Datawhale / Vork 混成一条线 |
| R9 | ⚠️ **"Ground truth"只在仿真世界内成立** | 真厂验收仍需实测；公众号自己都写了「前期仿真测试不能替代真实工况验收」 |

---

## 7. 德勤落点

| # | 落点 | 依据 |
|---|---|---|
| **C1** | ⭐⭐⭐ **把「ground truth 标签」写成我们工业/政务 AI 交付的验收基线条款** | 故障区间 + 零件谱系 + 真实缺陷被记录 → 我们的交付物必须能回答「**拿什么当答案**」：已知真值 + 可回放 + 可自动打分 |
| **C2** | ⭐⭐⭐ **仿真数据必须保留因果链，禁止"看起来像"的随机数据** | 每点由工艺公式算、工序互相影响 → 我们生成式仿真/数字孪生数据的交付条款要写「**每个输出可追溯到输入与公式**」（同「观测区 vs 推断区」的思路：不可追溯的区不得作实测证据） |
| **C3** | ⭐⭐⭐ **端到端走真协议，不走 mock** | 真 OPC UA/Modbus/MQTT 服务器，写入即改变仿真 → 我们的边缘执行器/设备接入交付必须做**真协议端到端测试**（含写入副作用与拒写行为），不只做接口 mock |
| **C4** | ⭐⭐ **混合产线四块模型 = 物理执行器的降级模式范式** | `device / shadow / real_station / handoff`：真机 → 影子 → 接管，且外部 PLC 可跑**监控模式 + 真实-虚拟偏差表** → 政务/金融「离线降级」诉求的现成设计（与我们 B5 本地优先+可切云呼应） |
| **C5** | ⭐⭐ **raw-site mode = 用「答案键」评测打点 Agent** | 把标签按真集成商口径重命名后对答案 → 我们现场交付里的「AI 辅助打点/点位映射」可照此做**有标准答案的评测**（可证伪验收的同族新解法） |
| **C6** | ⭐⭐ **交付包格式要标准化且可交换** | `points.xlsx + layout.dxf + models.glb + README` 被同生态的 MES 直接消费 → 我们的交付物格式应选**行业可交换**的，而非自造私有格式 |
| **C7** | ⭐⭐⭐ **工业写入门禁七件套写进我们执行器的写操作条款** | 默认只读 · 时限写许可**绑定到程序** · 限值 · 联锁 · 看门狗 · 安全值 · 审计日志 · **Stop all writes 总闸** · 硬件急停独立布线 → 我们物理/工业侧 Agent 的**写操作门禁**直接抄 |
| **C8** | ⭐⭐ **把实验方法学写进算法验收口径** | 重复实验 + **95% CI** + 全因子设计 + GA 多目标 + 「fork from now」what-if → 与我们「95% 区间全含 0 也要照实说」的纪律配套：**先说置信区间，再说点估计** |
| **C9** | ⭐⭐ **「单一模型多视图」+ 24h 回放** | 3D / 平面 / 流程 / 架构四视图 + 最近 24 小时回放 → 我们的交付物应做到**同一份模型多种投影**（3D 几何 ↔ 点表 ↔ 时序 ↔ 架构图），且可回放 |
| **C10** | ⭐ **开源核心 + 商业增值** 的商业分层参照 | 开源给基础设施，课程/实训/评分是商业版 → 我们「什么留白、什么收费」的切法可参考 |
| **C11** | ⭐⭐ **软 PLC 指令语义 CI 对拍（PLCSIM Advanced 录制）+ 接线任务用网络等价性判定** | 又两种「不靠 LLM 评语判真假」的验收形态 → 补我们「内核不做模型判断」在工业域的证据 |
| **C12** | ⭐ **AI tutor 只给提示不给答案** | 「不越权给结论」的 AI 设计范式 → 我们给客户交付的 AI 助教/分析助手同理：**给证据与提示，不替人下结论** |

### 7.1 与已有笔记的串法（一句话版）

- **与 Apple HALO（11-17）互补**：HALO 是**家居域**的纯仿真数据引擎（第一视角语料 300 小时），SimFactory 是**工业域**的因果仿真 + 真协议 + 真值标签 → 合起来是「**两个物理域各有自己的数据引擎**」。
- **与 Talos（12-22）互补**：Talos 给「每秒确定性指纹」的**运行时自证**，SimFactory 给「**协议级真值 + 故障区间标签**」→ 两者都在解决「拿什么当答案」。
- **与 World Labs Atlas（12-12）互补**：Atlas 的 **covisibility** 区分「观测区 vs 生成区」，SimFactory 的 **raw-site mode** 把真厂标签**重命名**后对答案键 → 同一原则的两种工程实现。
- **与 Vork / OmniCAD（12-22 / 12-03）同族**：都是「**可证伪验收**」家族的新解法（SimFactory 给的是**电路/网络语义等价**与**协议级真值**）。

### 7.2 口径纪律

**Hermes v0.14 仍是德勤唯一 Agent 框架（2026-06-29 决策，本篇不变）**；SimFactory 属**数字孪生 / 工业仿真 / 数据引擎**线，**不参与框架选型**。
对外汇报三句必带：
1. 「**开源、AGPL-3.0、方法可借鉴；代码不可进闭源交付物**」
2. 「**它提供的是可验证的仿真数据与真值标签，不是工业 AI 算法**」
3. 「**前期仿真测试不能替代真实工况验收**」（公众号原话）

---

## 8. 待续（可执行的下一步）

1. **本地跑一遍**：`git clone https://github.com/HoneyMeta/SimFactory.git && cd SimFactory && docker compose up` → 浏览器 `http://localhost:8800`，demo 账号 `admin / honey123`（只读 `guest`、工程师 `engineer` 同密码）→ **重点验**：三协议真连（`opc.tcp://localhost:4840/vfactory/`、`localhost:1883` topic `vfactory/#`、`localhost:5020`）· 点位三协议地址映射 · 写入是否真的改仿真 · 故障注入后是否产出带区间标签的数据集。
2. **拿它的 ground-truth 机制，反推我们自己的交付验收条款 v1**：产出一版《工业/政务 AI 交付验收条款 v1》，含「真值来源 / 可回放 / 判分器」三栏（并入我们已有的 3D 验收体系：Vork 可证伪验收 / Forma 能力声明·receipt / OmniCAD 三层证据 / Talos 确定性指纹）。
3. **法务口径**：确认 AGPL-3.0 下「**独立部署、不改、不链接**」的边界；若必须集成 → 只能自研实现或走商业授权（HoneyMeta 商业化的 Training Edition 是另一条路，可探询）。
4. **交叉竞品线**：同域可对比 MES/仿真平台（如西门子 SIMIT、AnyLogic、FlexSim、国产仿真工厂类项目）→ 补一张「工业仿真能力矩阵」，标注许可与是否可商用。
5. **把「写入门禁七件套」并进我们的执行器写操作规范**（与「Agent 不得绕过 refusal」并列成一条硬约束）。

---

---

## 9. ⭐⭐⭐ 本地实测（2026-12-24 自建环境，**C1 / C3 / C6 从推断升级为实测**）

### 9.1 怎么跑起来的（**没走官方 Docker 路径**）

- 本机磁盘只剩 **2.4 GB（96% 占用）**，且 `ghcr.io` 拉镜像实测极慢（15 分钟无有效进度）→ **放弃 `docker compose up`**，改走源码手工装：
  ```bash
  curl -L -o sf.tar.gz https://codeload.github.com/HoneyMeta/SimFactory/tar.gz/refs/heads/main   # github.com 本机 443 不通，codeload 通
  tar xzf sf.tar.gz --strip-components=1
  python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # asyncua==2.1.0 / pymodbus==3.8.6 / amqtt==0.12.1 / fastapi / numpy …
  cd web && npm ci && npm run build            # node_modules 260 MB，产物 web/dist
  VF_DEMO=1 VF_LANG=zh-CN TZ=Asia/Shanghai python -m vfactory serve --http 8800 --opcua 4840 --mqtt 1883 --modbus 5020
  ```
- 启动日志：`OPC UA listening on opc.tcp://0.0.0.0:4840/vfactory/` · `MQTT broker on :1883` · `Modbus TCP listening on :5020 units=[1,2,3,4,10,11,…,36]` · 厂区 `foundry-housing`（某转向器壳体铸造厂，**30 工位**，speed 10x，clock free）。
- ⚠️ **实测坑①（部署必知）**：**不 build 前端时，API 与三协议全部正常，但首页 404**；build 出 `web/dist` 并**重启服务**后首页才 200 → **静态目录要在服务启动前就位**。
- ⚠️ **实测坑②（客户端必知）**：**paho-mqtt 必须 `loop_start()` 起网络循环**，只 `connect()` 不起循环 → **订阅成功但一条消息都收不到**（我第一轮就是这么白测了）。
- ⚠️ **实测坑③（口径）**：主题是**网关化命名** `vfactory/<plant>/<area>/<device>/<point>`，同时还存在 legacy `vfactory/<plant>/<device>/<point>` 与 `vfactory/<plant>/GW1/<device>/<point>` **两套并行**；NodeId 前缀是**小写 plant id**（`foundry-housing`），不是公众号截图里的 `Foundry-Housing`。

### 9.2 ✅ 三协议真连（同一语义点三处读，一致）

测试点 `FUR1/Setpoint/TapTemp`（出铁温度设定，writable，lo/hi 1420–1560）：

| 协议 | 地址（来自 `/api/p/{pid}/signals/tree` 的三列字段） | 实测读数 |
|---|---|---|
| OPC UA | `ns=2;s=foundry-housing/FUR1/Setpoint/TapTemp` | **1500.0** |
| Modbus TCP | `Unit 3 保持寄存器 4x 1002 float32 ABCD` → regs [17595, 32768] | **1500.0** |
| MQTT | `vfactory/foundry-housing/melting/FUR1/Setpoint/TapTemp` | `{"value": 1500.0, "unit": "°C", "quality": "good", "ts": …}` |

→ **信号树本身就给出三协议地址映射**（`opcua` / `mqtt` / `modbus` 三列），这是它最实用的一块。

### 9.3 ✅ 写入即改仿真（**三协议互写 + 跨协议广播**）

| 动作 | OPC UA 读 | Modbus 读 | REST 树读 | MQTT 推送 |
|---|---|---|---|---|
| 基线 | 1520.0 | 1520.0 | 1520.0 | 1520.0 |
| **OPC UA 写 1520** | 1520.0 | **1520.0** | **1520.0** | — |
| **MQTT 写 `.../set` `{"value":1530}`** | **1530.0** | **1530.0** | **1530.0** | — |
| **Modbus 写保持寄存器（float32 ABCD）** | **1540.0** | **1540.0** | **1540.0** | **1540.0** |

→ **三种协议都能写；写入立即改变仿真状态，并在其余协议上同步可见**（不只是改显示值）。**C3「端到端走真协议，不走 mock」拿到硬证据。**

### 9.4 ✅⭐⭐⭐ ground truth（**C1 的实测证据：它真做出来了**）

**注入**：`POST /api/p/foundry-housing/signals/comm` body `{protocol:'mqtt', mode:'disconnect', minutes:2, station:'FUR1'}`
→ 返回规则 `{id, protocol, station, tag, mode, latency, t0, until, started, include_mes}`，信号页显示描述「**MQTT FUR1 断开**」+ 倒计时 `left_min`。
⚠️ **按点位注入必须同时给设备**：只给 `tag` → `400 按点位注入时需要同时指定设备`。

**标签计数**：`GET /api/p/{pid}/dataset/info` 的 `labels` 从 `{}` → `{'comm': 2}`（按 type 计数）。
⚠️ **恢复语义的坑**：`POST {mode:''}` 返回 `rule:null` 但**规则并没有清掉**（`left_min` 继续倒数）→ **恢复要用 `DELETE /api/p/{pid}/signals/comm`（清全部）或 `DELETE /api/p/{pid}/signals/comm/{rid}`（按编号）**。清空后规则列表为空，**标签区间随即闭合**。

**导出数据集** `GET /api/p/{pid}/dataset.zip?hours=24`（147 KB）：

| 文件 | 内容 | 实测 |
|---|---|---|
| `tags.csv` | 时序宽表 | **456 行 × 528 点位，30 秒（仿真时间）一行** |
| `events.csv` | 生产日志 | 42 行（光谱化验、球化完成、换刀、报警…） |
| **`parts.csv`** | 零件档案 | 441 行；**`truth_defects` = 仿真内部真实缺陷（标准答案）**；`inspection_result` / `inspection_found` = 检测站给出的结论 → **「可直接评估漏检/误判」** |
| **`labels.csv`** | **标签区间** | `station,type,name,start_t_s,end_t_s,start,end`；`type ∈ failure / fault / planned / changeover / scenario / comm`；**实测样例**：`MQTT:FUR1,comm,MQTT FUR1 断开,13572,13654,2026-12-24 14:46:03,2026-12-24 14:47:25`（恢复后 end 闭合，不再是「（进行中）」） |
| `README.md` | 用法说明 | 原文写明：**「异常检测：用 tags.csv 训练，用 labels.csv 的 failure/fault 区间做评估」「质量预测：parts.csv 的 pour_temp、mg、sand_moisture、compactability、ce → truth_defects」「刀具磨损：Spindle/Load + Tools/Txx/LifeCount + 换刀事件」** |

→ ⭐⭐⭐ **「前期仿真测试不能替代真实工况验收」这句免责，和「拿什么当答案」这件实事，是同时成立的。** 我们缺的正是这个。

### 9.5 ✅ 标准交付包（C6 实测）

`GET /api/p/foundry-housing/delivery.zip`（107 KB）内容：
`README.md`(6.7 KB) + **`points.xlsx`(65 KB)** + **`layout.dxf`(39 KB)** + **`models/*.glb`（17 个模型，1.6–32 KB：induction_furnace / molding_line / cnc / inspection / warehouse / agv_fleet / cell / plc / gateway / sink / switch …）**；另有独立端点 `GET /api/p/{pid}/points.xlsx`。
→ **交付物格式确实是「行业可交换格式」三件套（点表 / 平面图 / 3D 模型），不是自造私有格式。**

### 9.6 ⚠️ 两条口径更正（**对外必须按官方口径**）

1. **公众号截图那句「Unit 10 is the energy meter」在 demo 厂区对不上**。实测 Modbus 是「**一设备一 unit**」：
   `SAND1→1 · SHOT1→2 · FUR1→3 · FUR2→4 · TRT1→11 · MOLD1→12 · COOL1→13 · CNC1–6→14–19 · DEB1→20 · INS1→21 · ASRS1→22 · AGV→23 · CREW→24 · 队列(raw/cnc_in/deb_in/ins_in/fg/shot_in)→25–30 · CELL1→31 · PLC1→32 · NG1→33 · SW1→34 · GW1→35 · MES1→36`；
   **能量是每设备各一个 `Common/EnergyKWh` 点位**（如 `FUR1/Common/EnergyKWh` → Unit 3 保持寄存器 4x 1033），**没有独立的 Unit 10 能量表**（Modbus 服务确实监听 unit 10，但点表里该 unit 无点位）→ **对外一律写「一设备一 unit」，别写 Unit 10**。
2. **端口**：官方 README 默认 **Web 8800 / OPC UA 4840 / MQTT 1883 / Modbus 5020**（README 实为 `4840/vfactory/`、`1883` topic `vfactory/#`、`5020`）；公众号截图是自定端口 → **用官方口径**。

### 9.7 ⚠️ 本次**未**验证的部分（如实交代）

- **未按官方姿势跑 `docker compose up`**（磁盘/网络受限）→ 「一条命令起全栈」这条**未按官方路径验证**；本次是源码手工装 + 前端 build。
- **Web UI 只验到首页 200**，未逐页点（信号页/工作台/教学端）。
- **软 PLC 梯形图编辑器、S7 接管、继电器电路仿真器、raw-site mode（答案键打点评测）、教学端** 全部**未验**。
- **AGPL-3.0 的法务边界未判断**。
- 所有数字为**本机单次实测**，无重复实验、无 95% CI（它自己的实验方法学章节倒是写得很全）。

### 9.8 实测后落点升级

| 落点 | 状态 |
|---|---|
| **C1 ground truth 三栏（真值来源/可回放/判分器）** | ⭐⭐⭐ **已实测成立**：`truth_defects`（真值）+ `labels.csv` 区间（可回放）+ `inspection_result` 对照（判分器）三样齐 |
| **C3 端到端走真协议** | ⭐⭐⭐ **已实测成立**：三协议互写 + 跨协议广播 |
| **C6 交付包行业可交换格式** | ⭐⭐ **已实测成立**：`points.xlsx + layout.dxf + models/*.glb` |
| **C5 raw-site mode（答案键评测打点 Agent）** | ⏳ **未验**（本次未切 raw-site 模式） |
| **C7 写入门禁七件套** | ⏳ 机制已见（默认只读/写许可/联锁/看门狗/安全值/审计/Stop all writes），但**官方自陈未在真机验证** → 只能当设计范式 |
| **C8 实验方法学** | ✅ 文档存在（重复实验+95% CI+全因子+GA+fork from now），**本次未跑** |
| **C4 四块模型 / C9 多视图+24h 回放 / C11 PLC 对拍 / C12 AI tutor** | ⏳ 未验 |

## 附：元信息

- 抓取方式：公众号页面（`appmsg_type=9`）→ `cgiDataNew.picture_page_info_list` 取 5 张长图 `cdn_url` → 下载 → 图内文字转录；仓库信息经 `api.github.com` 核实（github.com 本机 443 不通）。
- 核实时间：2026-12-24
- 原始来源：`https://mp.weixin.qq.com/s/_MybCdCjBriEv_jpUDL9LA`（公众号「Rove Bot」，2026-12-24 12:00）
- 仓库：`https://github.com/HoneyMeta/SimFactory` · 首页：`https://honeymeta.com/virtualfactory/` · 姊妹项目：`HoneyMeta/SmartMOM`
