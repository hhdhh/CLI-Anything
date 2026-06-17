"""DesignPreset 类 + 预设加载器。

文件位置: src/slidecraft/styles/preset.py
项目根:   parents[3]  →  /Users/kk/slidecraft
预设目录: 项目根/presets/*.json
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class FontSpec:
    name: str
    size: int
    color: tuple[int, int, int]
    bold: bool = False

    @classmethod
    def from_dict(cls, d: dict) -> "FontSpec":
        color = d.get("color", [0, 0, 0])
        return cls(
            name=d.get("name", "Arial"),
            size=int(d.get("size", 18)),
            color=tuple(color) if isinstance(color, list) else color,
            bold=bool(d.get("bold", False)),
        )


@dataclass
class SpacingSpec:
    margin: int = 60
    gap: int = 20
    card_padding: int = 16
    line_height: float = 1.4

    @classmethod
    def from_dict(cls, d: dict) -> "SpacingSpec":
        return cls(
            margin=int(d.get("margin", 60)),
            gap=int(d.get("gap", 20)),
            card_padding=int(d.get("card_padding", 16)),
            line_height=float(d.get("line_height", 1.4)),
        )


@dataclass
class DesignPreset:
    """4 套设计预设的统一数据结构。"""

    name: str
    display_name: str
    description: str
    source: str
    colors: dict[str, tuple[int, int, int]]
    fonts: dict[str, FontSpec]
    spacing: SpacingSpec
    rules: dict[str, Any]
    _raw: dict

    @classmethod
    def from_dict(cls, d: dict) -> "DesignPreset":
        colors = {k: tuple(v) for k, v in d.get("colors", {}).items()}
        fonts = {k: FontSpec.from_dict(v) for k, v in d.get("fonts", {}).items()}
        spacing = SpacingSpec.from_dict(d.get("spacing", {}))
        return cls(
            name=d["name"],
            display_name=d.get("display_name", d["name"]),
            description=d.get("description", ""),
            source=d.get("source", ""),
            colors=colors,
            fonts=fonts,
            spacing=spacing,
            rules=d.get("rules", {}),
            _raw=d,
        )

    def color(self, name: str) -> tuple[int, int, int]:
        if name in self.colors:
            return self.colors[name]
        raise KeyError(f"preset {self.name} 缺少颜色 {name}, 可用: {list(self.colors.keys())}")

    def font(self, role: str) -> FontSpec:
        if role not in self.fonts:
            raise KeyError(f"preset {self.name} 缺少字体角色 {role}, 可用: {list(self.fonts.keys())}")
        return self.fonts[role]

    def hex_color(self, name: str) -> str:
        r, g, b = self.color(name)
        return f"{r:02X}{g:02X}{b:02X}"

    def to_dict(self) -> dict:
        return self._raw


# 预设目录 — 在 src/slidecraft/data/presets/ 里 (包内)
# preset.py → /Users/kk/slidecraft/src/slidecraft/styles/preset.py
# parents[0] = styles/, parents[1] = slidecraft/, parents[2] = src/, parents[3] = slidecraft/
_PRESETS_DIR = Path(__file__).resolve().parents[1] / "data"


def list_presets() -> list[str]:
    if not _PRESETS_DIR.exists():
        return []
    preset_subdir = _PRESETS_DIR / "presets"
    if not preset_subdir.exists():
        return []
    return sorted(p.stem for p in preset_subdir.glob("*.json"))


def load_preset(name: str) -> DesignPreset:
    path = _PRESETS_DIR / "presets" / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(
            f"预设 {name!r} 不存在, 可用: {list_presets()}, 路径: {path}"
        )
    data = json.loads(path.read_text(encoding="utf-8"))
    return DesignPreset.from_dict(data)


def load_all_presets() -> dict[str, DesignPreset]:
    return {name: load_preset(name) for name in list_presets()}
