---
title: "1M 参数的 Indra，把 OCR 拽回了 CPU 时代"
author: "青鱼学AI"
publish_date: "2026-11-28 17:30:00"
saved_date: "2026-11-29"
source: "wechat"
url: "https://mp.weixin.qq.com/s/1t4eT1w3ld7h-fgcZqVuMQ"
---
# 1M 参数的 Indra，把 OCR 拽回了 CPU 时代

Indra 是 Datalab 于 2026 年 10 月开源的轻量级 OCR 文档识别模型，定位为“Tesseract 的继任者”。

它核心解决的是：没有 GPU 的环境下，如何高速、高精度地把 PDF 和图片转成可用的文本。

主要功能：将 PDF、图片转换为 Markdown、纯文本或带坐标框的 JSON，输出包含标题、表格、列表等约 10 类版面标签和阅读顺序，天然适配 RAG 索引等下游管线。

此外支持倾斜页面自动摆正、数字 PDF 混合解析、75+ 语系覆盖（含简繁中文）、数学公式转 LaTeX（--math 模式）。

核心优势：全套模型仅约 76MB（识别模型约 1M 参数），基于 ONNX Runtime，无需 PyTorch 和 GPU，一行 `pip install indra-ocr` 即可使用。

采用每核一 worker 的并行架构，32 核 CPU 跑到 44~49 页/秒，约为 Tesseract 的 15 倍，吞吐随核心数线性扩展；OmniParseBench 综合得分 66.7，反超参数量大得多的 PP-StructureV3。

适用于 RAG 文档预处理、批量档案数字化、内网/信创环境部署。年营收低于 2000 万美元的组织可免费商用。

- GitHub：https://github.com/datalab-to/indra
- HuggingFace：https://huggingface.co/datalab-to
