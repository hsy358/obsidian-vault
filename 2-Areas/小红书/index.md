---
title: 小红书分类索引（PARA 版）
date: 2026-12-06
type: index
scope: /root/vault/2-Areas/小红书/
total: 1
layout: 按文件平铺（保留配图子目录 images/）
related:
  - /root/vault/agents.md
  - /root/vault/index.md
  - 2-Areas/公众号文章/index.md
---

# 小红书 · 分类索引（PARA 版）

> **PARA 类别**：2-Areas（持续关注领域）
> **归档规则**：文件名 `YYYY-MM-DD - 标题.md`，平铺不建日期子目录；配图落 `images/`，命名 `YYYY-MM-DD_<主题>_NN.jpg`
> **建档时间**：2026-12-06（首建）

---

## 内容

- [2026-12-06 - 2.6 万 Star！AI 原生建筑设计软件 Pascal Editor](2026-12-06 - 2.6万Star AI原生建筑设计软件 Pascal Editor.md) — 小红书 · NOTE YANG · `github.com/pascalorg/editor`（MIT / TypeScript / ★26,016 / 建仓 2025-10-16）。AI 原生 3D 建筑设计软件：浏览器 + 本地 + IFC，Agent 通过 MCP + 官方 Skills 直接建墙体/门窗/楼板/房间，**不打开图形界面也能建模**。配图 4 张已落 `images/`。  `小红书 · AI原生建筑 · MCP · 2026-12-06`

---

## 处理约定（踩坑记录）

| 项 | 结论 |
|---|---|
| 抓取 | `web_fetch` 直连必被风控（404 / `error_code=300031`）→ **必须走 browser 工具** |
| 正文 | 在 `og:description` / `meta[name=description]` 里（`#detail-desc` 同源） |
| 配图 | CDN 链接**必须带 `Referer: https://www.xiaohongshu.com/`**，否则 403；文件实为 **WebP**，需转真 JPEG |
| 图内文字 | `image` 工具只能读 `/root/.openclaw/media/` 或 workspace 下路径 → 先复制过去 |

---

**维护者**：何大人 + OpenClaw
**PARA 类别**：2-Areas（持续关注领域）
**生成时间**：2026-12-06
