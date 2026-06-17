"""styles 子包 —— 设计预设的加载与查询。"""

from .preset import (
    DesignPreset,
    FontSpec,
    SpacingSpec,
    list_presets,
    load_preset,
    load_all_presets,
)

__all__ = [
    "DesignPreset",
    "FontSpec",
    "SpacingSpec",
    "list_presets",
    "load_preset",
    "load_all_presets",
]
