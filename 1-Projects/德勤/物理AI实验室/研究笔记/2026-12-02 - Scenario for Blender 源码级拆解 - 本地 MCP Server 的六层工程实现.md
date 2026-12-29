---
title: Scenario for Blender 源码级拆解 —— 本地 MCP Server 的六层工程实现（主线程派发 / DNS 重绑定防护 / 上传白名单 / 上下文预算 / 工具契约 / 知识资产审查元数据）
date: 2026-12-02
type: research-note
owner: 何大人（何四燕）
repo: https://github.com/scenario-labs/blender-plugin
verified: 2026-12-02（GitHub API 拉取源码逐文件阅读，revision = main @ 2026-12-02）
license: GPL-3.0-or-later
tags: [MCP, MCP-Server, 源码拆解, Agent工程化, 安全边界, 上下文预算, 工具契约, 知识治理, 资产溯源, 开源项目]
related:
  - /root/vault/1-Projects/德勤/物理AI实验室/研究笔记/2026-12-02 - Scenario for Blender - MCP 把生成式 AI 嵌进专业软件的范式（附 GitHub 核实与德勤借鉴点）.md
  - /root/vault/1-Projects/德勤/物理AI实验室/公众号文章/2026-12-02 - 1.5K Star！把整个 AI 工作室塞进 Blender：这个开源插件彻底重做了 3D 工作流！.md
  - /root/vault/1-Projects/求职-金融知识工程/2026-12-02 - 何四燕_金融行业知识工程岗_匹配分析.md
---

# Scenario for Blender 源码级拆解 —— 本地 MCP Server 的六层工程实现

> **写于 2026-12-02**
> **为什么做这篇**：公众号那篇讲的是"这个插件有什么用"，但对我们真正有用的是**它把 MCP server 落到本地软件时的工程做法**。我把这 1108 个条目 / 640 个 Python 文件的树拉下来，逐个读了 MCP 相关源码。
> **一句话结论**：**它不是一个"AI 生成按钮"，而是一份写得很干净的「本地 Agent 能力接入参考实现」——尤其是安全边界和上下文预算这两块，比大多数商业方案都严谨。**

---

## 零、仓库结构速览

```
scenario-labs/blender-plugin   ⭐1593  Apache?→GPL-3.0-or-later  Python
├── scenario/mcp/          ← MCP server 本体
│   ├── server.py          (15.5KB) HTTP server、loopback 绑定、Host/Origin 校验、请求排队
│   ├── protocol.py        (11KB)   JSON-RPC 2.0 解析、工具注册表、错误映射
│   ├── tools_blender.py   (48KB)   11 个 Blender 侧工具
│   ├── tools_scenario.py  (240KB)  77 个 Scenario 云端工具
│   ├── stdio_shim.py      (2.7KB)  stdio ↔ HTTP 桥（给 Claude Desktop）
│   ├── client_setup.py    (8KB)    自动写 4 个客户端的配置
│   ├── sandbox.py         (4.9KB)  Agent 跑任意 Python 的护栏
│   └── upload_policy.py   (3.6KB)  Agent 可上传文件的白名单
├── scenario/blender/      ← Blender 侧胶水（110+ 文件）
│   ├── mcp_service.py     (8.3KB)  server 生命周期、主线程派发、客户端接入
│   ├── mesh_provenance.py (5.4KB)  资产来源记录（上传前的精确 GLB + 身份）
│   └── mesh_export_fingerprint.py  资产指纹快照
├── docs/MCP.md            (140KB)  工具手册
├── docs/knowledge/docs-mcp.md     ← ★ 知识资产的"审查元数据"范式（见 §5）
├── tests/                 20+ MCP 测试文件（security / contracts / context_budget / fuzz / deferred）
├── .mcp.json / .codex/config.toml / .claude / .agents / AGENTS.md  ← 仓库自己吃自己的 MCP
└── pyproject.toml         ruff + pytest + uv；每个文件带 SPDX 头；REUSE 合规
```

---

## 一、主线程派发：**HTTP 线程绝不碰 bpy**

`scenario/mcp/server.py` 顶部注释就是全部要点：

> "Local MCP server over Streamable HTTP. **The HTTP thread never touches bpy: tool handlers run on the main thread through `process_pending()`, called by the pump (GUI) or `serve_blocking()` (headless).**"

**问题本质**：Blender 是**单线程 GUI 应用**，bpy 不是线程安全的；而 MCP 的 HTTP server 是多线程的。直接在 HTTP 线程里改场景 = 随机崩溃。

**他们的解法**（三段式）：
```
HTTP 线程（并发）──解析 JSON-RPC──> 队列 ──> Blender 主线程 pump 取出 ──> 执行工具 ──> 结果回填 HTTP 响应
```
- `server.py` 里 `_Pending` 类负责这个生命周期：`begin()` / `finish()` / `cancel(reason)` / `outcome()`
- 支持**取消**与**超时**（`protocol.ToolTimeout`），并区分「工具还在跑」和「服务器已停」两种超时文案
- `mcp_service.py` 的 `process_pending()` 是主线程侧的泵；GUI 模式每 tick 调一次，headless 模式走 `serve_blocking()`

> **可迁移（德勤/元智 OS 立即可用）**：**任何"Agent 要操作一个有状态、有主线程约束的宿主系统"的场景，都该用这个「并发入口 + 主线程执行 + 队列背压」三段式。** 这跟我们德勤内核的"事件 → 派活 → 执行器"思路同构，只是这里把"执行器"换成了"宿主主线程"。元智 OS 里的浏览器控制、CAD、ERP 操作都应该照这个模式做。
> **面试可讲**：这是我们做 Agent 平台时真实会遇到的工程约束，不是炫技。

## 二、安全边界：三层防护，且**诚实声明自己不是安全边界**

### 2.1 传输与绑定
- `BIND_HOST = "127.0.0.1"`，`McpServer.__init__` 里 `if host != BIND_HOST: raise` —— **拒绝绑定非 loopback**，防止 MCP 端口暴露到局域网/公网
- 客户端配置里 **不需要 token**（`stdio_shim` 注释明说 "the server needs no token"）

### 2.2 DNS 重绑定防护（最容易被忽视、也最值得抄）
`sandbox` 之外，`server.py` 自带两个校验：

```python
def host_allowed(value):
    """DNS-rebinding guard: the Host header must name loopback, with an optional port."""
    # 只接受 127.0.0.1 / localhost / [::1]（大小写不敏感），可选 :port，且 0 < port <= 65535

def origin_allowed(origin):
    # 校验 Origin 头指向 loopback
```
注释写得很清楚：**"A browser sends the host name of the page it loaded, so a rebound page is refused even though its name now resolves to 127.0.0.1."**

> **这是本地 MCP server 最大的攻击面**：任何网页都能向 `http://127.0.0.1:9876/mcp` 发请求（浏览器不会阻止 fetch 到 localhost），DNS 重绑定还能绕过基于来源的判断。**如果不做 Host/Origin 校验，一个恶意网页就能让你的 AI agent 读场景、跑 Python、改文件。**
> → **我们做本地 MCP 接入时必须照抄这两个函数。** 这是可以直接写进交付 checklist 的一条。

### 2.3 执行护栏（`sandbox.py`）
它开头就自我限定，非常专业：

> "**This is a guard rail, not a security boundary**: it blocks a few known destructive calls and reports other execution results to the agent. **It cannot make arbitrary Python safe.**"

具体做法：
- **黑名单**：`quit_blender`、`read_factory_settings`、`read_factory_userpref`、`read_userpref`、`os._exit`、`os.kill`、`shutil.rmtree`、`os.remove`、`os.unlink`；`sys.exit` 被运行时替换成抛错
- **traceback 脱敏**：`_agent_traceback()` 只保留 agent 自己的栈帧，**剔除扩展自身的帧**——因为那些帧的绝对路径会泄漏用户 home 目录和 Blender profile 路径
- `execute_python` 工具**必须在偏好设置里显式开启**才可用（"only when explicitly enabled in preferences"）

### 2.4 上传白名单（`upload_policy.py`）—— **细节最硬的一个文件**
- Agent 只能上传两类文件：**扩展自己私有目录产出的**，或**用户本次会话在 Blender 里显式选择过的**
- **路径判定顺序**：`expanduser()` → `resolve(strict=True)`（**跟随所有符号链接**）→ 再判白名单。注释明说：**"a link inside an allowed folder that points elsewhere is judged by its target"** → **软链接绕过被堵死**
- **错误信息不泄漏目录结构**：

  > "One message for a missing file and a file outside the allowlist: a separate 'not found' answer would tell an agent which files exist anywhere on the disk."

  → **"文件不存在"和"文件不在白名单"返回同一句话**，避免 Agent 通过错误信息探测磁盘
- `ChosenFiles` 上限 256 条，**遗忘只会导致更多拒绝**（fail-closed）

> **金融/政务客户最关心的两条（数据边界 + 审计）在这个仓库里都能找到对应实现**，这是它比一般 Demo 插件强的地方。

## 三、上下文预算：把 Agent 的上下文当**稀缺资源**管

`sandbox.py` 顶部三个常量就是全部策略：

```python
RESULT_LIMIT, RESULT_PREVIEW, OUTPUT_LIMIT = 50_000, 2_000, 20_000
```
- 结果 JSON 超过 50,000 字符 → **不硬塞**，而是返回 `{truncated: True, result_chars, preview(前2000字符), note}`
- 那句 note 写得极好：
  > "The code ran, but its result is N characters of JSON, over the limit, so only its start is shown. **Return less: counts, a filtered list or fewer fields, or split the work over several calls.**"
  → **不是报错，而是教 Agent 怎么改**（这正是"上下文工程"的核心动作）
- stdout / stderr 各只保留尾部 20,000 字符
- `scene_summary` 工具也分页：默认 100 个对象，`limit` 1~500，`offset` 续页，另有 `next_offset`（最后一页为 null）
- 工具描述里写明"一个 scene_summary 页面约等于 100 个对象的大小"

> **→ 直接对应元智 OS 的上下文预算设计**：Agent 工具返回必须有**分页 + 截断 + 自我修正提示**三件套。我们做 RAG 检索也一样：召回结果不能无限塞进上下文，要分页 + 截断 + 告诉模型"你可以按需缩小范围再问一次"。
> **这条也可以补进今早知识工程 JD 的"上下文工程"考点。**

## 四、工具契约写法：面向 Agent 的描述工程（**最值得抄的一块**）

共 **88 个工具**（Blender 侧 11 + Scenario 侧 77）。每个工具的 description 是**结构化模板**，不是随便写的一句话。以 `scene_summary` 为例：

```
Inspect the open Blender scene before choosing a scene operation; large scenes come back in pages.
Args:      - limit: optional integer from 1 to 500, objects per call (default 100).
           - offset: optional nonnegative integer (default 0); pass the previous next_offset to continue.
           - types: optional array of object types such as MESH, CAMERA, LIGHT, EMPTY or ARMATURE.
Returns:   file, scene_object_count, total matching objects, offset, next_offset (null on the last page),
           objects[] (name plus the chosen fields), active, selected (first 50) with selected_count, ...
           A partial page adds a note naming the next offset; an unknown type, field or collection raises ValueError.
Example:   {"types": ["MESH"], "fields": ["location", "dimensions"], "limit": 50}.
Prefer object_detail for one object's geometry or modifiers; this does not return mesh vertex data.
No platform equivalent.
```

**六个固定要素**：
1. **一句话用途 + 使用时机**（"在选择场景操作之前先检查场景"）
2. **Args**：每个参数的语义、默认值、范围
3. **Returns**：**逐字段列出返回结构**，含分页游标与错误语义
4. **Example**：可直接抄的调用示例
5. **Prefer X to Y**：**推荐调用路径 + 边界说明**（工具之间的选择指引）
6. **No platform equivalent**：明确本工具无平台等价物

外加：
- 参数用 **JSON Schema** 约束（`minimum` / `maximum` / `enum`）
- 只读工具带 **`readOnlyHint: True`** 注解 → 客户端可据此决定是否需用户确认

> **→ 这是我们工具层最该抄的东西**。我们给 Agent / 工作流暴露的工具，描述里必须包含「何时用 / 参数语义 / 返回结构 / 示例 / 与邻近工具的边界 / 失败语义」六件套。**否则 Agent 只会瞎试参数、反复试错，上下文被烧光。**
> **面试可讲**：这是把"接口文档"从"给人看"改成"给 Agent 看"的一整套写法。

## 五、★ 知识资产的"审查元数据"范式 —— **对今早知识工程 JD 职责 5/6 的直接补强**

`docs/knowledge/docs-mcp.md` 是一份**结构化的"证据记录"**（不是普通文档），头部是这样的：

```json
{
  "type": "Evidence",
  "id": "docs-mcp",
  "title": "docs/MCP.md evidence",
  "evidence": {
    "path": "docs/MCP.md",
    "coverage": "source-reviewed",
    "reviewed_at": "2026-11-04",
    "reviewed_revision": "a316f6a00c2c126d63e349f492fd9340d7ca7e3b",
    "limits": "Source-reviewed against the MCP server, protocol, client setup, tool definitions and
               shared job, upload, preview, mesh-edit, retarget, landing, Film and organization code;
               generated tool table checked. **No live Scenario call, hosted MCP comparison, desktop
               interaction or real client connection. Provider outputs, loop charges and service
               normalization remain unestablished.**",
    "sources": [ ...100+ 条源码路径清单... ]
  }
}
```

**三个要素，正好命中知识治理的三条硬要求**：
| 要素 | 字段 | 对应知识工程概念 |
|---|---|---|
| **谁在什么时候、基于哪个版本审的** | `reviewed_at` + `reviewed_revision`（源码 commit sha） | **时效性 + 可追溯性** |
| **覆盖到什么程度** | `coverage: source-reviewed` | **完整性的分级声明** |
| **明确没做到什么** | `limits`（逐条列清未验证项：没跑真实调用、没验证计费、没验证客户端连通） | **★ 边界声明 = 可信度** |

再加上资产侧的**来源记录**：
- `mesh_provenance.py`："Capture local mesh identities with **the exact exported GLB before upload**" → 上传前抓取身份 + 内容哈希
- `mesh_export_fingerprint.py`：对选中的所有 datablock 做**有界指纹快照**（顶点/边/环/面/材质槽/自定义属性），单次上限 256MB

> **→ 这是今早那份知识工程 JD 职责 5「知识准确性/完整性/一致性/时效性评价体系」和职责 6「权属、责任人、审核机制、生命周期」的真实样本。**
> **面试话术**："知识资产的质量不只是内容对不对，还包括**这份资产是谁在什么版本上审的、审到哪一步、哪些没验证**。我在项目里见过很到位的做法：每份资产带一份 evidence 记录——来源路径、审查时间、审查时的源码版本、**明确列出未验证项**。这一条比任何评分表都管用，因为它让读的人知道这份知识**能信到什么程度**。"

## 六、生态接入：4 个客户端的配置自动改写

`client_setup.py` 把"怎么让主流 Agent 连上"做成了产品功能：

| 客户端 | 配置文件 | 格式 | 接入方式 |
|---|---|---|---|
| **Claude Code** | `~/.claude.json` | json | `{"type": "http", "url": ...}` |
| **Codex** | `$CODEX_HOME/config.toml`（默认 `~/.codex`） | **toml** | `{"url": ...}`（TOML 序列化单独实现） |
| **Cursor** | `~/.cursor/mcp.json` | json | `{"url": ...}` |
| **Claude Desktop** | `claude_desktop_config.json` | json | **stdio 启动 `stdio_shim.py --url ...`** |

两个细节值得记：
- **JSON 合并是"只改自己那一项、其余保持原序"**（`merge_json` 保留其他键与顺序，不做破坏性重写）
- **Claude Desktop 只能启动 stdio 命令**，所以他们写了一个**纯标准库、零依赖、不 import bpy** 的 `stdio_shim.py` 做 JSON-RPC 转发（读 stdin 一行一条 → POST 到 HTTP → 写回 stdout）
  → **这个 shim 的设计可以直接复用：任何"宿主是 HTTP、客户端只会拉起命令"的场景都能用。**

## 七、工程规范（对我们做交付也有用）

- **每个文件头部 SPDX**：`# SPDX-FileCopyrightText: 2026 Scenario Inc.` + `# SPDX-License-Identifier: GPL-3.0-or-later`，配合 `REUSE.toml` → **许可可追溯、SBOM 可自动生成**
- **测试分层**：`tests/unit` + `tests/fuzz` + `tests/blender`；pytest marker `allow_network` —— **默认禁止非 loopback 连接**
- **MCP 专项测试 20+ 文件**：security / contracts / context_budget / deferred / job_files / result_previews / trained_models / wait / panel / port / cli
- **pytest 默认只跑 `tests/unit` 和 `tests/fuzz`**（`testpaths`），**需要 Blender 的测试单独跑** → CI 分层合理
- **`pyproject.toml` 里写明**："This project is never built or installed."（用 `uv` 管环境，不做发布包）
- **仓库自己吃自己的狗粮**：`.mcp.json`、`.codex/config.toml`、`.claude/`、`.agents/`、`AGENTS.md` 都在仓库里

---

## 八、结论：四条能带走的

| # | 结论 | 去向 |
|---|---|---|
| **1** | **并发入口 + 主线程执行 + 队列/取消/超时** = Agent 操作有状态宿主软件的通用模式 | 元智 OS 执行器层 / 德勤内核 |
| **2** | **本地 MCP server 必须做 Host/Origin 校验（DNS rebinding 防护）**；否则任意网页可驱动你的 Agent | 交付 checklist 硬条目 |
| **3** | **工具返回 = 分页 + 截断 + "请返回更少"的自我修正提示**；工具描述 = 六件套模板 | 上下文工程 / 工具契约标准 |
| **4** | **知识资产带 evidence 元数据（来源 / 审查时间 / 审查版本 / 覆盖度 / 明确未验证项）+ 资产指纹与来源记录** | 知识工程 JD 职责 5、6 的现成范式 |

**风险再确认（不变）**：GPL-3.0-or-later；生成能力走 Scenario 云端按 credits 计费 → 金融政务私有化场景不适用；社区版最后推送 2025-11-06（选型前实测）。

---

## 🔍 相关文档

- [[2026-12-02 - Scenario for Blender - MCP 把生成式 AI 嵌进专业软件的范式（附 GitHub 核实与德勤借鉴点）]]
- [[2026-12-02 - 何四燕_金融行业知识工程岗_匹配分析]]（本文 §5 已回填为职责 5/6 的补强素材）
