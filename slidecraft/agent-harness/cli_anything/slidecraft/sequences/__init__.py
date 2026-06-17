"""演讲序列 —— 加载 JSON + 校验布局名。"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..layouts import list_layouts


@dataclass
class TalkSequence:
    name: str
    display_name: str
    description: str
    slides: list[str]
    rules: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, d: dict) -> "TalkSequence":
        return cls(
            name=d["name"],
            display_name=d.get("display_name", d["name"]),
            description=d.get("description", ""),
            slides=d["slides"],
            rules=d.get("rules", {}),
        )

    def validate(self) -> list[str]:
        """校验所有布局名是否真实存在。"""
        avail = set(list_layouts())
        return [s for s in self.slides if s not in avail]


_SEQ_DIR = Path(__file__).resolve().parents[1] / "data"


def list_sequences() -> list[str]:
    if not _SEQ_DIR.exists():
        return []
    # 序列文件以 '_seq' 结尾避免和 preset 混淆... 但其实现在不区分, 都用 .json
    # 简化: 用子目录分开
    seq_subdir = _SEQ_DIR / "sequences"
    if not seq_subdir.exists():
        return []
    return sorted(p.stem for p in seq_subdir.glob("*.json"))


def load_sequence(name: str) -> TalkSequence:
    path = _SEQ_DIR / "sequences" / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(
            f"演讲序列 {name!r} 不存在, 可用: {list_sequences()}"
        )
    data = json.loads(path.read_text(encoding="utf-8"))
    seq = TalkSequence.from_dict(data)
    bad = seq.validate()
    if bad:
        raise ValueError(
            f"序列 {name!r} 引用了不存在的布局: {bad}, 可用布局: {list_layouts()}"
        )
    return seq


def load_all_sequences() -> dict[str, TalkSequence]:
    return {name: load_sequence(name) for name in list_sequences()}
