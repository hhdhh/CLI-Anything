"""render 子包 —— PPTX 渲染工具。"""

from .pptx_utils import (
    SLIDE_WIDTH,
    SLIDE_HEIGHT,
    rgb,
    safe_font_name,
    add_rect,
    add_line,
    add_textbox,
    add_card,
    set_slide_background,
)

__all__ = [
    "SLIDE_WIDTH",
    "SLIDE_HEIGHT",
    "rgb",
    "safe_font_name",
    "add_rect",
    "add_line",
    "add_textbox",
    "add_card",
    "set_slide_background",
]
