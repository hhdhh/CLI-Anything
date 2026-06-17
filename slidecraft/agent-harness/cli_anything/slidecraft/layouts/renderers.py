"""12 个布局渲染器 —— 把 design preset + slide data 渲染到 python-pptx。

每个布局函数签名: render(ctx: SlideContext) -> None
数据契约见每个函数顶部 docstring。
"""

from __future__ import annotations

from pathlib import Path

from .context import SlideContext
from ..render import (
    add_line,
    add_rect,
    add_textbox,
    set_slide_background,
)

# ============================================================
# 1. cover —— 封面
# data: {title, subtitle, date?}
# ============================================================
def cover(ctx: SlideContext) -> None:
    """封面：深色全屏 + 大字标题 + 装饰线 + 副标题。

    data: {title, subtitle, date?, _html_background?}
    如果 _html_background 存在, 用图片当整页背景, 文本直接覆盖。
    """
    p = ctx.preset

    bg_path = ctx.get("_html_background")
    if bg_path and Path(bg_path).exists():
        # 用 HTML 背景图 (1920x1080 映射到 10x5.625 inches)
        from pptx.util import Inches
        ctx.slide.shapes.add_picture(str(bg_path), 0, 0, width=Inches(10), height=Inches(5.625))
        return

    set_slide_background(ctx.slide, p.color("primary"))

    # 顶部装饰线
    add_line(ctx.slide, 0, 0, 10, 0, p.color("secondary"), 4)
    # 标题
    add_textbox(
        ctx.slide, 0, 1.0, 10, 1.5,
        ctx.get("title", "标题"),
        font_name=p.font("title").name, font_size=p.font("title").size + 16,
        color=p.color("white"), bold=True, align="center",
    )
    # 副标题装饰线
    add_line(ctx.slide, 3.0, 2.8, 4.0, 0, p.color("white"), 2)
    # 副标题
    add_textbox(
        ctx.slide, 0, 3.0, 10, 0.6,
        ctx.get("subtitle", "副标题"),
        font_name=p.font("subtitle").name, font_size=24,
        color=p.color("light_text"), bold=True, align="center",
    )
    # 日期
    if ctx.has("date"):
        add_textbox(
            ctx.slide, 0, 3.8, 10, 0.4,
            ctx.get("date"),
            font_name=p.font("caption").name, font_size=14,
            color=p.color("light_text"), align="center",
        )
    # 底部装饰线
    add_line(ctx.slide, 0, 5.5, 10, 0, p.color("secondary"), 3)


# ============================================================
# 2. toc —— 目录
# data: {title?, items: [{num, title, desc}]}  (items 通常 6 项)
# ============================================================
def toc(ctx: SlideContext) -> None:
    """目录：左侧装饰条 + 编号 + 6 项导航。"""
    p = ctx.preset
    set_slide_background(ctx.slide, p.color("bg"))

    # 左侧装饰条
    add_line(ctx.slide, 0, 0, 0.25, 5.625, p.color("primary"), 0)

    # 标题
    add_textbox(
        ctx.slide, 0.6, 0.3, 4, 0.7,
        ctx.get("title", "目  录"),
        font_name=p.font("title").name, font_size=40,
        color=p.color("primary"), bold=True,
    )
    # 标题装饰线
    add_line(ctx.slide, 0.6, 1.05, 1.2, 0, p.color("secondary"), 3)

    items = ctx.get("items", [])
    if not items:
        items = [{"num": f"0{i+1}", "title": f"第{i+1}部分", "desc": ""} for i in range(6)]
    if len(items) > 6:
        items = items[:6]

    y = 1.4
    gap = 0.6
    for it in items:
        # 编号块
        add_rect(ctx.slide, 0.6, y, 0.6, 0.5, p.color("primary"))
        add_textbox(
            ctx.slide, 0.6, y, 0.6, 0.5, str(it.get("num", "")),
            font_name=p.font("title").name, font_size=18,
            color=p.color("white"), bold=True, align="center", vertical="middle",
        )
        # 标题
        add_textbox(
            ctx.slide, 1.4, y, 7.5, 0.3,
            it.get("title", ""),
            font_name=p.font("body").name, font_size=18,
            color=p.color("dark"), bold=True,
        )
        # 描述
        if it.get("desc"):
            add_textbox(
                ctx.slide, 1.4, y + 0.3, 7.5, 0.25,
                it["desc"],
                font_name=p.font("caption").name, font_size=11,
                color=p.color("gray"),
            )
        y += gap


# ============================================================
# 3. overview —— 概览
# data: {title, items: [{label, value}], sidebar?}
# ============================================================
def overview(ctx: SlideContext) -> None:
    """概览：顶部深色横幅 + 信息卡片矩阵 + 侧边栏。"""
    p = ctx.preset
    set_slide_background(ctx.slide, p.color("bg"))

    # 顶部深色横幅
    add_rect(ctx.slide, 0, 0, 10, 1.0, p.color("primary"))
    add_textbox(
        ctx.slide, 0, 0.2, 10, 0.6,
        ctx.get("title", "概览"),
        font_name=p.font("title").name, font_size=28,
        color=p.color("white"), bold=True, align="center", vertical="middle",
    )

    # 8 个卡片 2x4
    items = ctx.get("items", [])
    if not items:
        items = [{"label": f"项目{i+1}", "value": f"数据{i+1}"} for i in range(8)]

    cols = 2
    rows = 4
    card_w = 4.4
    card_h = 0.85
    gap_x = 0.2
    gap_y = 0.05
    start_x = 0.4
    start_y = 1.2

    for i, it in enumerate(items[:cols*rows]):
        c = i % cols
        r = i // cols
        x = start_x + c * (card_w + gap_x)
        y = start_y + r * (card_h + gap_y)
        # 浅色背景
        add_rect(ctx.slide, x, y, card_w, card_h, p.color("light"))
        # 左侧色条
        add_rect(ctx.slide, x, y, 0.1, card_h, p.color("secondary"))
        # 标签
        add_textbox(
            ctx.slide, x + 0.2, y + 0.05, card_w - 0.3, 0.35,
            it.get("label", ""),
            font_name=p.font("body").name, font_size=12,
            color=p.color("gray"), bold=True,
        )
        # 值
        add_textbox(
            ctx.slide, x + 0.2, y + 0.4, card_w - 0.3, 0.4,
            str(it.get("value", "")),
            font_name=p.font("body").name, font_size=15,
            color=p.color("dark"), bold=True,
        )

    # 侧边栏
    if ctx.has("sidebar"):
        add_rect(ctx.slide, 9.3, 1.2, 0.5, 4.0, p.color("light"))
        add_textbox(
            ctx.slide, 9.3, 1.3, 0.5, 3.8,
            ctx.get("sidebar"),
            font_name=p.font("caption").name, font_size=8,
            color=p.color("dark"), align="center", vertical="middle",
        )


# ============================================================
# 4. timeline —— 时间轴
# data: {title, items: [{date, event}], sidebar?}
# ============================================================
def timeline(ctx: SlideContext) -> None:
    """时间轴：圆点+竖线+事件。"""
    p = ctx.preset
    set_slide_background(ctx.slide, p.color("bg"))

    # 标题
    add_textbox(
        ctx.slide, 0.4, 0.3, 8.0, 0.5,
        ctx.get("title", "时间轴"),
        font_name=p.font("title").name, font_size=28,
        color=p.color("primary"), bold=True,
    )
    add_line(ctx.slide, 0.4, 0.85, 1.5, 0, p.color("secondary"), 3)

    items = ctx.get("items", [])
    if not items:
        items = [{"date": f"2024-0{i+1}", "event": f"事件 {i+1}"} for i in range(6)]

    y = 1.2
    gap = 0.55
    for i, it in enumerate(items[:7]):
        # 圆点
        add_rect(ctx.slide, 0.45, y + 0.12, 0.18, 0.18, p.color("secondary"))
        # 连接线
        if i < len(items) - 1:
            add_line(ctx.slide, 0.54, y + 0.3, 0, gap - 0.18, p.color("primary"), 1)
        # 日期
        add_textbox(
            ctx.slide, 0.85, y, 1.3, 0.4,
            str(it.get("date", "")),
            font_name=p.font("body").name, font_size=14,
            color=p.color("primary"), bold=True,
        )
        # 事件
        add_textbox(
            ctx.slide, 2.3, y, 6.5, 0.4,
            it.get("event", ""),
            font_name=p.font("body").name, font_size=14,
            color=p.color("dark"),
        )
        y += gap

    # 侧边栏
    if ctx.has("sidebar"):
        add_rect(ctx.slide, 9.0, 1.2, 0.85, 3.8, p.color("light"))
        add_textbox(
            ctx.slide, 9.0, 1.3, 0.85, 3.6,
            ctx.get("sidebar"),
            font_name=p.font("caption").name, font_size=8,
            color=p.color("dark"), align="center", vertical="middle",
        )


# ============================================================
# 5. grid_cards —— 卡片网格
# data: {title, items: [{name, period?, desc?}]}  (≤8 项)
# ============================================================
def grid_cards(ctx: SlideContext) -> None:
    """卡片网格：4x2 卡片, 圆头像 + 名字 + 简介。"""
    p = ctx.preset
    set_slide_background(ctx.slide, p.color("bg"))

    # 标题
    add_textbox(
        ctx.slide, 0, 0.15, 10, 0.55,
        ctx.get("title", "卡片网格"),
        font_name=p.font("title").name, font_size=30,
        color=p.color("primary"), bold=True, align="center",
    )
    add_line(ctx.slide, 3.5, 0.72, 3.0, 0, p.color("secondary"), 3)

    items = ctx.get("items", [])
    if not items:
        items = [{"name": f"项目 {i+1}", "period": "", "desc": "描述..."} for i in range(8)]

    cols = 4
    rows = 2
    card_w = 2.2
    card_h = 1.9
    gap_x = 0.2
    gap_y = 0.2
    start_x = 0.3
    start_y = 1.0

    for i, it in enumerate(items[:cols*rows]):
        c = i % cols
        r = i // cols
        x = start_x + c * (card_w + gap_x)
        y = start_y + r * (card_h + gap_y)

        # 头像圆
        head_size = 0.8
        add_rect(ctx.slide, x + (card_w - head_size) / 2, y + 0.15, head_size, head_size, p.color("light"))
        # 名字
        add_textbox(
            ctx.slide, x, y + 1.0, card_w, 0.4,
            str(it.get("name", "")),
            font_name=p.font("body").name, font_size=16,
            color=p.color("primary"), bold=True, align="center",
        )
        # 时期
        if it.get("period"):
            add_textbox(
                ctx.slide, x, y + 1.4, card_w, 0.3,
                it["period"],
                font_name=p.font("caption").name, font_size=11,
                color=p.color("gray"), align="center",
            )
        # 描述
        if it.get("desc"):
            add_textbox(
                ctx.slide, x, y + 1.65, card_w, 0.3,
                it["desc"],
                font_name=p.font("caption").name, font_size=10,
                color=p.color("dark"), align="center",
            )


# ============================================================
# 6. quadrant —— 四象限
# data: {title, quadrants: [{subtitle, content, color?}]}  (4 个)
# ============================================================
def quadrant(ctx: SlideContext) -> None:
    """四象限：2x2 对比。"""
    p = ctx.preset
    set_slide_background(ctx.slide, p.color("bg"))

    # 标题
    add_textbox(
        ctx.slide, 0, 0.1, 10, 0.55,
        ctx.get("title", "四象限"),
        font_name=p.font("title").name, font_size=30,
        color=p.color("primary"), bold=True, align="center",
    )
    add_line(ctx.slide, 3.5, 0.68, 3.0, 0, p.color("secondary"), 3)

    quads = ctx.get("quadrants", [])
    if not quads:
        quads = [
            {"subtitle": "象限 1", "content": "内容 1"},
            {"subtitle": "象限 2", "content": "内容 2"},
            {"subtitle": "象限 3", "content": "内容 3"},
            {"subtitle": "象限 4", "content": "内容 4"},
        ]
    quads = quads[:4]

    positions = [(0, 0), (1, 0), (0, 1), (1, 1)]
    card_w = 4.4
    card_h = 1.95
    gap_x = 0.2
    gap_y = 0.2
    start_x = 0.3
    start_y = 1.0

    colors_cycle = ["primary", "secondary", "accent", "light"]
    for i, q in enumerate(quads):
        c, r = positions[i]
        x = start_x + c * (card_w + gap_x)
        y = start_y + r * (card_h + gap_y)
        color_name = q.get("color", colors_cycle[i])
        col = p.color(color_name) if color_name in p.colors else p.color("primary")

        # 标题块
        add_rect(ctx.slide, x, y, card_w, 0.55, col)
        add_textbox(
            ctx.slide, x, y, card_w, 0.55, q.get("subtitle", ""),
            font_name=p.font("body").name, font_size=20,
            color=p.color("white") if color_name != "light" else p.color("dark"),
            bold=True, align="center", vertical="middle",
        )
        # 内容
        add_rect(ctx.slide, x, y + 0.55, card_w, card_h - 0.55, p.color("bg"))
        add_textbox(
            ctx.slide, x + 0.15, y + 0.65, card_w - 0.3, card_h - 0.7,
            q.get("content", ""),
            font_name=p.font("body").name, font_size=14,
            color=p.color("dark"),
        )


# ============================================================
# 7. stats —— 数字统计
# data: {title, stats: [{num, label}], summary?}
# ============================================================
def stats(ctx: SlideContext) -> None:
    """数字统计：6 大数字 + 底部说明。"""
    p = ctx.preset
    set_slide_background(ctx.slide, p.color("bg"))

    # 标题
    add_textbox(
        ctx.slide, 0, 0.1, 10, 0.55,
        ctx.get("title", "数字统计"),
        font_name=p.font("title").name, font_size=30,
        color=p.color("primary"), bold=True, align="center",
    )
    add_line(ctx.slide, 3.5, 0.68, 3.0, 0, p.color("secondary"), 3)

    items = ctx.get("stats", [])
    if not items:
        items = [{"num": str(i+1), "label": f"指标 {i+1}"} for i in range(6)]

    cols = 6
    card_w = 1.4
    card_h = 1.2
    gap_x = 0.15
    start_x = 0.4
    start_y = 1.2

    for i, it in enumerate(items[:cols]):
        x = start_x + i * (card_w + gap_x)
        # 数字块
        add_rect(ctx.slide, x, start_y, card_w, 0.8, p.color("primary"))
        add_textbox(
            ctx.slide, x, start_y, card_w, 0.8, str(it.get("num", "")),
            font_name=p.font("title").name, font_size=28,
            color=p.color("white"), bold=True, align="center", vertical="middle",
        )
        # 标签
        add_textbox(
            ctx.slide, x, start_y + 0.85, card_w, 0.35,
            it.get("label", ""),
            font_name=p.font("body").name, font_size=11,
            color=p.color("dark"), align="center",
        )

    # 总结
    if ctx.has("summary"):
        add_rect(ctx.slide, 0.3, 2.7, 9.4, 2.5, p.color("light"))
        add_textbox(
            ctx.slide, 0.5, 2.85, 9.0, 2.3,
            ctx.get("summary"),
            font_name=p.font("body").name, font_size=14,
            color=p.color("dark"), vertical="middle",
        )


# ============================================================
# 8. three_col —— 三列对比
# data: {title, columns: [{col_title, col_subtitle, col_content}]}  (3 列)
# ============================================================
def three_col(ctx: SlideContext) -> None:
    """三列对比：深色全屏 + 三列。"""
    p = ctx.preset
    set_slide_background(ctx.slide, p.color("primary"))

    # 标题
    add_textbox(
        ctx.slide, 0, 0.2, 10, 0.5,
        ctx.get("title", "三列对比"),
        font_name=p.font("title").name, font_size=30,
        color=p.color("white"), bold=True, align="center",
    )

    cols = ctx.get("columns", [])
    if not cols:
        cols = [
            {"col_title": "方案 A", "col_subtitle": "方案一", "col_content": "方案 A 的详细描述..."},
            {"col_title": "方案 B", "col_subtitle": "方案二", "col_content": "方案 B 的详细描述..."},
            {"col_title": "方案 C", "col_subtitle": "方案三", "col_content": "方案 C 的详细描述..."},
        ]
    cols = cols[:3]

    card_w = 2.9
    card_h = 4.0
    gap = 0.2
    start_x = 0.3
    start_y = 1.0

    for i, col in enumerate(cols):
        x = start_x + i * (card_w + gap)
        # 顶部 accent
        add_rect(ctx.slide, x, start_y, card_w, 0.6, p.color("accent"))
        add_textbox(
            ctx.slide, x, start_y, card_w, 0.6, col.get("col_title", ""),
            font_name=p.font("body").name, font_size=22,
            color=p.color("white"), bold=True, align="center", vertical="middle",
        )
        # 副标题
        add_textbox(
            ctx.slide, x, start_y + 0.7, card_w, 0.4,
            col.get("col_subtitle", ""),
            font_name=p.font("body").name, font_size=14,
            color=p.color("light_text"), align="center",
        )
        # 内容
        add_textbox(
            ctx.slide, x + 0.1, start_y + 1.2, card_w - 0.2, card_h - 1.3,
            col.get("col_content", ""),
            font_name=p.font("body").name, font_size=13,
            color=p.color("light_text"), align="center",
        )


# ============================================================
# 9. pipeline —— 流程图
# data: {title, steps: [{step_name, step_detail}], pipeline_summary?}
# ============================================================
def pipeline(ctx: SlideContext) -> None:
    """流程图：6 个彩色模块 + 连接箭头。"""
    p = ctx.preset
    set_slide_background(ctx.slide, p.color("bg"))

    # 标题
    add_textbox(
        ctx.slide, 0, 0.15, 10, 0.55,
        ctx.get("title", "流程图"),
        font_name=p.font("title").name, font_size=28,
        color=p.color("primary"), bold=True, align="center",
    )
    add_line(ctx.slide, 3.5, 0.72, 3.0, 0, p.color("secondary"), 3)

    steps = ctx.get("steps", [])
    if not steps:
        steps = [{"step_name": f"步骤 {i+1}", "step_detail": f"详情 {i+1}"} for i in range(6)]

    cols = min(6, len(steps))
    card_w = 1.4
    card_h = 3.2
    gap = 0.2
    start_x = 0.4
    start_y = 1.0
    colors_cycle = ["primary", "secondary", "accent", "primary", "secondary", "accent"]

    for i, step in enumerate(steps[:cols]):
        x = start_x + i * (card_w + gap)
        color_name = step.get("color", colors_cycle[i % len(colors_cycle)])
        col = p.color(color_name) if color_name in p.colors else p.color("primary")

        # 顶部数字块
        add_rect(ctx.slide, x, start_y, card_w, 0.55, col)
        add_textbox(
            ctx.slide, x, start_y, card_w, 0.55, f"{i+1}",
            font_name=p.font("title").name, font_size=24,
            color=p.color("white"), bold=True, align="center", vertical="middle",
        )
        # 名称
        add_textbox(
            ctx.slide, x + 0.05, start_y + 0.65, card_w - 0.1, 0.4,
            step.get("step_name", ""),
            font_name=p.font("body").name, font_size=13,
            color=p.color("dark"), bold=True, align="center",
        )
        # 详情
        add_textbox(
            ctx.slide, x + 0.05, start_y + 1.1, card_w - 0.1, card_h - 1.2,
            step.get("step_detail", ""),
            font_name=p.font("body").name, font_size=10,
            color=p.color("dark"),
        )
        # 箭头
        if i < cols - 1:
            add_textbox(
                ctx.slide, x + card_w, start_y + 0.15, 0.2, 0.3,
                "→",
                font_name=p.font("body").name, font_size=18,
                color=p.color("secondary"), align="center", bold=True,
            )

    # 底部总结
    if ctx.has("pipeline_summary"):
        add_rect(ctx.slide, 0.3, 4.5, 9.4, 0.6, p.color("light"))
        add_textbox(
            ctx.slide, 0.5, 4.5, 9.0, 0.6,
            ctx.get("pipeline_summary"),
            font_name=p.font("body").name, font_size=14,
            color=p.color("dark"), vertical="middle", align="center",
        )


# ============================================================
# 10. data_table —— 数据表格
# data: {title, col1_name?, col2_name?, table_data: [[c1, c2], ...],
#        interpretation}
# ============================================================
def data_table(ctx: SlideContext) -> None:
    """数据表格：左表格 + 右解读。"""
    p = ctx.preset
    set_slide_background(ctx.slide, p.color("bg"))

    # 标题
    add_textbox(
        ctx.slide, 0.3, 0.1, 5, 0.5,
        ctx.get("title", "数据表格"),
        font_name=p.font("title").name, font_size=30,
        color=p.color("primary"), bold=True,
    )
    add_line(ctx.slide, 0.3, 0.65, 2.0, 0, p.color("secondary"), 3)

    # 表格
    col1 = ctx.get("col1_name", "项目")
    col2 = ctx.get("col2_name", "数值")
    data = ctx.get("table_data", [])
    if not data:
        data = [[f"项 {i+1}", f"值 {i+1}"] for i in range(6)]

    rows = len(data) + 1  # +1 for header
    cols = 2
    x0 = 0.3
    y0 = 0.95
    col_w = [1.8, 2.0]
    row_h = 0.4

    # 真正用 python-pptx 的 table 功能
    from pptx.util import Inches, Pt
    from pptx.enum.text import PP_ALIGN
    from ..render import rgb as _rgb

    table_shape = ctx.slide.shapes.add_table(
        rows, cols, Inches(x0), Inches(y0),
        Inches(sum(col_w)), Inches(row_h * rows)
    )
    table = table_shape.table
    for i, w in enumerate(col_w):
        table.columns[i].width = Inches(w)

    # 表头
    for j, txt in enumerate([col1, col2]):
        cell = table.cell(0, j)
        cell.text = txt
        cell.fill.solid()
        cell.fill.fore_color.rgb = _rgb(p.color("primary"))
        for para in cell.text_frame.paragraphs:
            para.alignment = PP_ALIGN.CENTER
            for run in para.runs:
                run.font.name = p.font("body").name
                run.font.size = Pt(14)
                run.font.bold = True
                run.font.color.rgb = _rgb(p.color("white"))

    # 数据行
    for i, row in enumerate(data, start=1):
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            cell.text = str(val)
            for para in cell.text_frame.paragraphs:
                para.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
                for run in para.runs:
                    run.font.name = p.font("body").name
                    run.font.size = Pt(12)
                    run.font.color.rgb = _rgb(p.color("dark"))

    # 右解读
    if ctx.has("interpretation"):
        add_rect(ctx.slide, 5.3, 0.95, 4.4, 4.0, p.color("light"))
        add_textbox(
            ctx.slide, 5.5, 1.1, 4.0, 3.8,
            ctx.get("interpretation"),
            font_name=p.font("body").name, font_size=14,
            color=p.color("dark"), vertical="middle",
        )


# ============================================================
# 11. content_image —— 内容+图片
# data: {title, content, image_path?, image_label?}
# ============================================================
def content_image(ctx: SlideContext) -> None:
    """内容+图片：左文右图 / 左图右文。"""
    p = ctx.preset
    set_slide_background(ctx.slide, p.color("bg"))

    # 标题
    add_textbox(
        ctx.slide, 0.4, 0.2, 4.5, 0.55,
        ctx.get("title", "内容+图片"),
        font_name=p.font("title").name, font_size=26,
        color=p.color("primary"), bold=True,
    )
    add_line(ctx.slide, 0.4, 0.8, 1.2, 0, p.color("secondary"), 3)

    # 内容
    add_textbox(
        ctx.slide, 0.4, 1.0, 4.4, 4.0,
        ctx.get("content", ""),
        font_name=p.font("body").name, font_size=14,
        color=p.color("dark"),
    )

    # 图片
    img_path = ctx.get("image_path")
    if img_path:
        from pathlib import Path
        from pptx.util import Inches as _In
        path = Path(img_path)
        if path.exists():
            ctx.slide.shapes.add_picture(str(path), _In(5.1), _In(0.6), width=_In(4.4), height=_In(4.4))
        else:
            add_rect(ctx.slide, 5.1, 0.6, 4.4, 4.4, p.color("light"))
            add_textbox(
                ctx.slide, 5.1, 0.6, 4.4, 4.4,
                ctx.get("image_label", f"图片占位\n{img_path}"),
                font_name=p.font("body").name, font_size=12,
                color=p.color("gray"), align="center", vertical="middle",
            )
    else:
        add_rect(ctx.slide, 5.1, 0.6, 4.4, 4.4, p.color("light"))
        add_textbox(
            ctx.slide, 5.1, 0.6, 4.4, 4.4,
            ctx.get("image_label", "[ 图片占位 ]"),
            font_name=p.font("body").name, font_size=14,
            color=p.color("gray"), align="center", vertical="middle",
        )


# ============================================================
# 12. closing —— 结语
# data: {summary_title, summary_text, motto}
# ============================================================
def closing(ctx: SlideContext) -> None:
    """结语：深色全屏 + 总结 + 联系方式/校训。

    data: {summary_title, summary_text, motto, _html_background?}
    """
    p = ctx.preset

    bg_path = ctx.get("_html_background")
    if bg_path and Path(bg_path).exists():
        from pptx.util import Inches as _In
        ctx.slide.shapes.add_picture(str(bg_path), _In(0), _In(0), width=_In(10), height=_In(5.625))
        return

    set_slide_background(ctx.slide, p.color("primary"))

    # 顶部装饰线
    add_line(ctx.slide, 0, 0, 10, 0, p.color("secondary"), 4)

    # 总结标题
    add_textbox(
        ctx.slide, 0, 0.8, 10, 1.0,
        ctx.get("summary_title", "感谢聆听"),
        font_name=p.font("title").name, font_size=44,
        color=p.color("white"), bold=True, align="center",
    )

    # 装饰线
    add_line(ctx.slide, 2.8, 2.0, 4.4, 0, p.color("white"), 2)

    # 总结文字
    add_textbox(
        ctx.slide, 0.6, 2.3, 8.8, 2.0,
        ctx.get("summary_text", ""),
        font_name=p.font("body").name, font_size=16,
        color=p.color("light_text"), align="center", vertical="middle",
    )

    # 装饰线
    add_line(ctx.slide, 2.8, 4.5, 4.4, 0, p.color("white"), 2)

    # 校训/联系方式
    add_textbox(
        ctx.slide, 0, 4.7, 10, 0.5,
        ctx.get("motto", ""),
        font_name=p.font("body").name, font_size=24,
        color=p.color("light_text"), bold=True, align="center",
    )

    # 底部装饰线
    add_line(ctx.slide, 0, 5.5, 10, 0, p.color("secondary"), 3)


# ============================================================
# 注册表
# ============================================================
LAYOUT_RENDERERS = {
    "cover": cover,
    "toc": toc,
    "overview": overview,
    "timeline": timeline,
    "grid_cards": grid_cards,
    "quadrant": quadrant,
    "stats": stats,
    "three_col": three_col,
    "pipeline": pipeline,
    "data_table": data_table,
    "content_image": content_image,
    "closing": closing,
}


def get_layout(name: str):
    """按名取布局渲染器。"""
    if name not in LAYOUT_RENDERERS:
        raise KeyError(f"布局 {name!r} 不存在, 可用: {list(LAYOUT_RENDERERS.keys())}")
    return LAYOUT_RENDERERS[name]


def list_layouts() -> list[str]:
    return list(LAYOUT_RENDERERS.keys())
