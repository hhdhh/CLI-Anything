"""PPTX 工具函数 —— 颜色转换、文本框、矩形、emoji 适配、版心计算。"""

from __future__ import annotations

from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt

# 标准 16:9 幻灯片尺寸: 10" × 5.625" (16:9 默认)
SLIDE_WIDTH = 10.0   # inches
SLIDE_HEIGHT = 5.625  # inches

# 一些 PowerPoint 友好的 Arial 替代字（macOS/Linux）
FONT_FALLBACK = {
    "Arial": "Helvetica",
    "Microsoft YaHei": "PingFang SC",  # macOS 中文回退
}


def rgb(t: tuple[int, int, int]) -> RGBColor:
    """RGB tuple → python-pptx RGBColor。"""
    return RGBColor(t[0], t[1], t[2])


def safe_font_name(name: str) -> str:
    """字体名带 fallback —— 但保留首选, 渲染时用 PowerPoint 自己替换。"""
    return name  # 字体名只是声明, 真渲染靠 PowerPoint 的字体替换


def add_rect(slide, x: float, y: float, w: float, h: float,
             color: tuple[int, int, int], line_color: tuple[int, int, int] | None = None) -> None:
    """加一个矩形 (inches 单位)。"""
    from pptx.enum.shapes import MSO_SHAPE
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(color)
    if line_color is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = rgb(line_color)
    # 去掉阴影
    shape.shadow.inherit = False


def add_line(slide, x: float, y: float, w: float, h: float,
             color: tuple[int, int, int], weight_pt: float = 2.0) -> None:
    """加一条直线 (inches 单位)。用细长矩形代替以避免连接器问题。"""
    if w == 0 and h > 0:
        # 垂直线
        add_rect(slide, x, y, 0.02, h, color)
    elif h == 0 and w > 0:
        # 水平线
        add_rect(slide, x, y, w, 0.02, color)
    else:
        # 用对角线连接器
        from pptx.enum.shapes import MSO_CONNECTOR
        connector = slide.shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT,
            Inches(x), Inches(y), Inches(x + w), Inches(y + h)
        )
        connector.line.color.rgb = rgb(color)
        connector.line.width = Pt(weight_pt)


def add_textbox(slide, x: float, y: float, w: float, h: float, text: str,
                font_name: str = "Arial", font_size: int = 18,
                color: tuple[int, int, int] = (0, 0, 0),
                bold: bool = False, align: str = "left",
                fill_color: tuple[int, int, int] | None = None,
                vertical: str = "top") -> None:
    """加文本框。align: left/center/right, vertical: top/middle/bottom。"""
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

    if fill_color is not None:
        tb.fill.solid()
        tb.fill.fore_color.rgb = rgb(fill_color)
    else:
        tb.fill.background()

    tb.line.fill.background()

    align_map = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}
    anchor_map = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}
    tf.vertical_anchor = anchor_map.get(vertical, MSO_ANCHOR.TOP)

    p = tf.paragraphs[0]
    p.alignment = align_map.get(align, PP_ALIGN.LEFT)

    # 支持多行
    lines = text.split("\n") if isinstance(text, str) else [str(text)]
    for i, line in enumerate(lines):
        if i == 0:
            run = p.add_run()
        else:
            p2 = tf.add_paragraph()
            p2.alignment = align_map.get(align, PP_ALIGN.LEFT)
            run = p2.add_run()
        run.text = line
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = rgb(color)


def add_card(slide, x: float, y: float, w: float, h: float,
             bg: tuple[int, int, int], border: tuple[int, int, int] | None = None,
             radius: bool = False) -> None:
    """加卡片背景（带可选描边）。"""
    add_rect(slide, x, y, w, h, bg, line_color=border)


def set_slide_background(slide, color: tuple[int, int, int]) -> None:
    """设置整张幻灯片背景色。"""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(color)
