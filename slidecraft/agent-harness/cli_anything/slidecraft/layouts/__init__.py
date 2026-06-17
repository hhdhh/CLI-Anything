"""layouts 子包 —— 12 种布局渲染器。"""

from .context import SlideContext
from .renderers import (
    LAYOUT_RENDERERS,
    cover,
    toc,
    overview,
    timeline,
    grid_cards,
    quadrant,
    stats,
    three_col,
    pipeline,
    data_table,
    content_image,
    closing,
    get_layout,
    list_layouts,
)

__all__ = [
    "SlideContext",
    "LAYOUT_RENDERERS",
    "cover", "toc", "overview", "timeline",
    "grid_cards", "quadrant", "stats", "three_col",
    "pipeline", "data_table", "content_image", "closing",
    "get_layout",
    "list_layouts",
]
