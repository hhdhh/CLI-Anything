"""Deck builder —— 把 sequence + per-slide data 编排成 PPTX。"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.util import Inches

from ..layouts import SlideContext, get_layout
from ..sequences import TalkSequence, load_sequence
from ..styles import DesignPreset, load_preset


@dataclass
class DeckBuilder:
    """编排一整份 deck。"""

    preset: DesignPreset
    sequence: TalkSequence
    slide_data: list[dict] = field(default_factory=list)  # 每页一份 data dict
    title: str = "未命名演示"
    author: str = ""

    def __post_init__(self):
        # 用 layout name 默认填充空 data
        if not self.slide_data:
            self.slide_data = [{} for _ in self.sequence.slides]
        if len(self.slide_data) < len(self.sequence.slides):
            # 补齐
            self.slide_data += [{} for _ in range(len(self.sequence.slides) - len(self.slide_data))]

    def render(self, output_path: str | Path, use_html_skin: bool = False) -> Path:
        """生成 PPTX 文件。

        Args:
            output_path: 输出 .pptx 路径
            use_html_skin: True 则用 Playwright 渲染 cover/closing 的 HTML 当背景图
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        prs = Presentation()
        prs.slide_width = Inches(10.0)
        prs.slide_height = Inches(5.625)

        blank = prs.slide_layouts[6]  # 完全空白布局
        total = len(self.sequence.slides)

        # 可选: 给 cover/closing 准备 HTML 背景
        cover_png = None
        closing_png = None
        if use_html_skin:
            try:
                from .html_skin import render_cover_html, render_closing_html, html_to_png
                tmp_dir = output_path.parent / ".html_skin_cache"
                tmp_dir.mkdir(exist_ok=True)
                cover_data = self.slide_data[0] if self.slide_data else {}
                closing_data = self.slide_data[-1] if self.slide_data else {}
                cover_png = html_to_png(
                    render_cover_html(
                        self.preset,
                        cover_data.get("title", self.title),
                        cover_data.get("subtitle", ""),
                    ),
                    tmp_dir / "cover.png",
                )
                closing_png = html_to_png(
                    render_closing_html(
                        self.preset,
                        closing_data.get("summary_title", "感谢聆听"),
                        closing_data.get("summary_text", ""),
                        closing_data.get("motto", ""),
                    ),
                    tmp_dir / "closing.png",
                )
            except RuntimeError as e:
                print(f"⚠ Playwright 不可用, 用纯色背景: {e}", file=sys.stderr)
                cover_png = None
                closing_png = None

        for i, layout_name in enumerate(self.sequence.slides):
            slide = prs.slides.add_slide(blank)
            data = self.slide_data[i] if i < len(self.slide_data) else {}
            if "title" not in data and i > 0 and self.title:
                data = {**data, "title": self.title}

            # 给 cover/closing 注入 HTML 背景图
            if i == 0 and cover_png:
                data = {**data, "_html_background": str(cover_png)}
            if i == total - 1 and closing_png:
                data = {**data, "_html_background": str(closing_png)}

            ctx = SlideContext(
                slide=slide,
                preset=self.preset,
                layout_name=layout_name,
                data=data,
                slide_index=i,
                total_slides=total,
            )
            get_layout(layout_name)(ctx)

        # 元数据
        prs.core_properties.title = self.title
        if self.author:
            prs.core_properties.author = self.author

        prs.save(str(output_path))
        return output_path

    def to_dict(self) -> dict:
        """序列化成 dict —— 方便 JSON 保存和后续 review。"""
        return {
            "title": self.title,
            "author": self.author,
            "preset": self.preset.name,
            "sequence": self.sequence.name,
            "slides": [
                {"layout": ln, "data": sd}
                for ln, sd in zip(self.sequence.slides, self.slide_data)
            ],
        }

    @classmethod
    def from_dict(cls, d: dict) -> "DeckBuilder":
        preset = load_preset(d["preset"])
        sequence = load_sequence(d["sequence"])
        slides = d.get("slides", [])
        slide_data = [s.get("data", {}) for s in slides]
        return cls(
            preset=preset,
            sequence=sequence,
            slide_data=slide_data,
            title=d.get("title", ""),
            author=d.get("author", ""),
        )


def build_deck(deck_desc: dict, output_path: str | Path) -> Path:
    """从 dict 描述构建 deck。"""
    builder = DeckBuilder.from_dict(deck_desc)
    return builder.render(output_path)
