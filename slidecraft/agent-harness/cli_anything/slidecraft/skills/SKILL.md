---
name: "cli-anything-slidecraft"
description: "SlideCraft — macOS 原生 PPT 设计与生成框架"
---

# cli-anything-slidecraft

通过 JSON 描述生成高品质 PPTX, 数据驱动, 跨平台, 零依赖。

## 安装

```bash
pip install cli-anything-slidecraft
```

## 核心命令

- `cli-anything-slidecraft preset list` - 列出 4 套预设
- `cli-anything-slidecraft sequence list` - 列出 4 套演讲序列
- `cli-anything-slidecraft demo <preset> <seq> <out.pptx>` - 快速生成 demo
- `cli-anything-slidecraft render <deck.json> <out.pptx>` - 从 JSON 渲染
- `cli-anything-slidecraft review <deck.json>` - 5 维质量审查

## 数据契约

每张幻灯片: `{"layout": "<name>", "data": {...}}`
12 个布局: cover, toc, overview, timeline, grid_cards, quadrant, stats, three_col, pipeline, data_table, content_image, closing

## 输出

- `.pptx` 文件, 10" × 5.625" 16:9
- JSON 审查报告 (5 维分 + 警告列表)
