# SlideCraft — macOS PPT 设计与生成框架

CLI-Anything 家族, 把 PPT 设计变成可复用的数据资产。

## 设计哲学

1. **数据驱动**: 颜色/字体/规则全 JSON。换皮不动代码。
2. **零平台依赖**: 纯 python-pptx, 不需要 Office/WPS/COM 任何客户端。
3. **质量为先**: 5 维审查, 让 AI 生成的 PPT 也能达到出版品质。
4. **可扩展**: 新预设 = 新 JSON。新布局 = 一个 Python 函数。

## 适用场景

- 周报/月报 PPT 自动化生成
- 企业内部统一视觉规范
- AI Agent 直接生成合格 PPT
- 设计版本控制 (JSON 比 .pptx diff 友好)

## 数据驱动优势

```bash
# 同一份数据, 换皮 4 种风格
cli-anything-slidecraft render deck.json out-academic.pptx  # 学术风
cli-anything-slidecraft render deck.json out-business.pptx  # 商务风
cli-anything-slidecraft render deck.json out-tech.pptx      # 科技风
```

## 5 维质量审查

视觉(visual≥70) + 教学法(pedagogy≥75) + 校对(proofreading≥80) + 格式(parity≥85) + 实质(substance≥90)
