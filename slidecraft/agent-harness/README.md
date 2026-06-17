# SlideCraft

**macOS 原生 PPT 设计与生成框架** —— 把数据变成演示文稿, 把设计变成可复用的资产。

> 灵感来自 [yb2460/harness-anything](https://github.com/yb2460/harness-anything) 的设计系统部分 (4 套预设 / 12 布局 / 4 序列 / 5 维审查), 但完全重写, 摆脱 Windows + COM 依赖, 在 macOS / Linux / Windows 都能跑。

---

## ✨ 核心特性

- 🎨 **4 套设计预设**: academic / consultant / business / tech — 全部 JSON 描述, 换皮不动代码
- 📐 **12 种布局模板**: cover / toc / overview / timeline / grid_cards / quadrant / stats / three_col / pipeline / data_table / content_image / closing
- 🎬 **4 套演讲序列**: conference (12-20页) / business (8-15页) / defense (45-65页) / school (14页)
- 🔍 **5 维质量审查**: visual / pedagogy / proofreading / parity / substance — 照搬 slide-excellence 标准
- 🖼️ **Playwright 加成** (可选): Chromium 渲染 HTML 当封面/结语背景图
- 💻 **CLI + REPL + JSON**: 命令行优先, 交互探索, 数据驱动
- 📦 **零平台依赖**: 纯 python-pptx, 不需要 PowerPoint / WPS / Office 任何客户端

---

## 📦 安装

```bash
cd slidecraft
pip install -e .

# 可选: Playwright 增强 (HTML 背景)
pip install playwright
playwright install chromium
```

依赖:
- Python 3.10+
- python-pptx (必装)
- Pillow (必装)
- playwright + chromium (可选, 用于 HTML 背景)

---

## 🚀 快速开始

### 1. 看预设和序列

```bash
sc preset list
sc preset academic
sc layout list
sc sequence list
sc sequence conference
```

### 2. 生成 demo PPTX

```bash
# 学术答辩风格 + 学术会议序列
sc demo academic conference demos/academic_conference.pptx

# 科技极简 + 学校介绍 (含 HTML 背景)
sc demo tech school demos/tech_school.pptx --html-skin
```

### 3. 写自己的 deck

`my_deck.json`:
```json
{
  "title": "我的演示",
  "author": "丁祥浩",
  "preset": "tech",
  "sequence": "business",
  "slides": [
    {"layout": "cover", "data": {"title": "项目发布", "subtitle": "AI 驱动的下一代产品", "date": "2026-06-17"}},
    {"layout": "toc", "data": {"items": [...]}},
    {"layout": "stats", "data": {"stats": [...], "summary": "..."}},
    {"layout": "closing", "data": {"summary_title": "感谢聆听", "motto": "数据驱动设计"}}
  ]
}
```

```bash
sc render my_deck.json my_deck.pptx
sc review my_deck.json
```

### 4. REPL 交互模式

```bash
sc repl

sc> preset list
sc> demo tech business test.pptx
sc> quit
```

---

## 📐 架构

```
┌─────────────────────────────────────────────────────────┐
│  数据层 (JSON)                                          │
│   ├─ presets/*.json         4 套设计预设                │
│   ├─ layouts_data/*.json    (备用, 主要在 renderers.py) │
│   └─ sequences_data/*.json  4 套演讲序列                │
├─────────────────────────────────────────────────────────┤
│  引擎层 (Python)                                        │
│   ├─ styles/preset.py       加载 + 校验预设             │
│   ├─ layouts/renderers.py   12 个布局 → python-pptx     │
│   ├─ sequences/__init__.py  演讲序列加载                │
│   ├─ quality/__init__.py    5 维审查                    │
│   ├─ render/builder.py      编排整个 deck               │
│   └─ render/html_skin.py    Playwright HTML 模板        │
├─────────────────────────────────────────────────────────┤
│  入口层 (CLI)                                           │
│   └─ cli.py        preset|sequence|render|review|demo   │
└─────────────────────────────────────────────────────────┘
```

---

## 🎨 设计预设

| 预设 | 配色 | 字体 | 适用场景 |
|------|------|------|---------|
| **academic** (学术答辩) | 深蓝 #1A3C8B / 橙 #E67733 / 绿 #188050 | Arial 40pt 标题 | 论文答辩、基金申请、学术会议 |
| **consultant** (咨询顾问) | 深蓝 #003366 / 亮青 #00A8E8 / 橙 #FF8C00 | Arial 36pt 标题 | 商业计划、咨询报告、年度汇报 |
| **business** (商务汇报) | 商务蓝 #005294 / 红 #C82828 / 绿 #2DA050 | Arial 36pt 标题 | 会议汇报、项目提案、教学课件 |
| **tech** (科技极简) | 近黑 #0F1423 / 亮青 #00C8FF / 橙红 #FF643C | Arial 44pt 标题 (暗色) | 产品发布、AI 演示、数据报告 |

每套预设都包含:
- **colors**: primary / secondary / accent / dark / light / bg / white / light_text / gray
- **fonts**: title / subtitle / body / caption / chinese
- **spacing**: margin / gap / card_padding / line_height
- **rules**: visual_ratio / max_bullets / white_space / dark_mode 等

---

## 📐 布局模板 (12 种)

| 布局 | 类别 | 用途 | 数据契约 |
|------|------|------|---------|
| `cover` | cover | 开场封面 | `{title, subtitle, date?}` |
| `toc` | content | 目录导航 (6 项) | `{title?, items: [{num, title, desc}]}` |
| `overview` | content | 信息总览 (8 卡片) | `{title, items: [{label, value}], sidebar?}` |
| `timeline` | column | 时间轴 (6 节点) | `{title, items: [{date, event}], sidebar?}` |
| `grid_cards` | grid | 卡片网格 (4x2) | `{title, items: [{name, period?, desc?}]}` |
| `quadrant` | grid | 四象限对比 | `{title, quadrants: [{subtitle, content, color?}]}` |
| `stats` | content | 数字统计 (6 数字) | `{title, stats: [{num, label}], summary?}` |
| `three_col` | column | 三列对比 | `{title, columns: [{col_title, col_subtitle, col_content}]}` |
| `pipeline` | content | 流程管道 (6 步) | `{title, steps: [{step_name, step_detail}], pipeline_summary?}` |
| `data_table` | content | 数据表格 | `{title, col1_name?, col2_name?, table_data, interpretation?}` |
| `content_image` | image | 图文并茂 | `{title, content, image_path?, image_label?}` |
| `closing` | close | 结尾致谢 | `{summary_title, summary_text, motto}` |

---

## 🔍 质量审查 (5 维)

| 维度 | 来源 | 阈值 | 检查项 |
|------|------|------|--------|
| **visual** (视觉) | slide-excellence | 70 | 字体层级、颜色对比度、留白、视觉占比 |
| **pedagogy** (教学法) | slide-excellence | 75 | 叙事弧完整性、cover/closing、证据页 |
| **proofreading** (校对) | slide-excellence | 80 | 中英空格、连续标点、文本溢出 |
| **parity** (格式一致) | slide-excellence | 85 | 字体兼容、布局存在性 |
| **substance** (内容实质) | slide-excellence | 90 | 数据准确性、空内容、数字位数 |

整体分 = 5 维平均。通过条件: 整体 ≥ 80 或全部 5 维都过各自阈值。

---

## 🖼️ Playwright HTML 背景 (可选)

```bash
# 给封面和结语生成超精致 HTML 背景图
sc demo tech school output.pptx --html-skin
```

实现原理:
1. 用 Python `str.format` 把预设颜色注入 HTML 模板
2. Playwright 启动 Chromium, 渲染到 1920x1080 PNG
3. python-pptx 把 PNG 当整页背景图嵌入 PPTX

可以扩展: 自定义 HTML 皮肤 (在 `src/slidecraft/render/html_skin.py` 加新模板)。

---

## 🧪 测试

```bash
cd slidecraft
python3 -m unittest discover -s tests -v
```

22 个测试, 覆盖:
- 预设加载 + 校验 (5)
- 序列加载 + 校验 (5)
- 布局注册表 (2)
- 渲染 (3)
- 质量审查 (4)
- HTML 皮肤 (3)

---

## 📝 设计哲学

1. **数据驱动**: 颜色 / 字体 / 规则全 JSON。换皮不动代码。
2. **零平台依赖**: 纯 python-pptx, 不需要 Office / WPS / COM 任何客户端。
3. **质量为先**: 5 维审查, 让 AI 生成的 PPT 也能达到出版品质。
4. **可扩展**: 新预设 = 新 JSON。新布局 = 一个 Python 函数。

---

## 🛣️ 路线图

- [x] v0.1: 4 套预设 + 12 布局 + 4 序列 + 5 维审查
- [x] v0.2: Playwright HTML 皮肤
- [ ] v0.3: PDF 导出 (用 pdf2image 截 PDF)
- [ ] v0.4: Web UI (拖拽式编辑)
- [ ] v0.5: 主题编辑器 (JSON Schema + 表单)
- [ ] v1.0: 插件市场

---

## 📄 License

MIT

---

## 🙏 致谢

- 设计灵感来自 [yb2460/harness-anything](https://github.com/yb2460/harness-anything) 的 `cli_anything/wps/styles/` 模块
- 质量审查标准来自 slide-excellence skill
- 字体回退: Arial → Helvetica, 微软雅黑 → PingFang SC
