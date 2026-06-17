"""SlideContext —— 单页幻灯片的渲染上下文。

封装: 当前 slide 对象、design preset、layout name、本页 data。
让布局渲染器签名统一: render(ctx: SlideContext)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from pptx.slide import Slide

from ..render import set_slide_background
from ..styles import DesignPreset


@dataclass
class SlideContext:
    """单页渲染上下文。"""

    slide: Slide
    preset: DesignPreset
    layout_name: str
    data: dict[str, Any] = field(default_factory=dict)
    slide_index: int = 0
    total_slides: int = 1

    def bg(self) -> None:
        """把整张 slide 背景设成 preset.bg。"""
        set_slide_background(self.slide, self.preset.color("bg"))

    def has(self, key: str) -> bool:
        return key in self.data and self.data[key] not in (None, "", [])

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)
