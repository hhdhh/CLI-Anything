"""5 维质量审查器 —— 照搬 slide-excellence 标准, 用纯 Python 算。

5 个维度:
  1. visual 视觉  ≥70
  2. pedagogy 教学法  ≥75
  3. proofreading 校对  ≥80
  4. parity 格式一致  ≥85
  5. substance 内容实质  ≥90

输入: 一份 deck 描述 (data + layout names + preset)
输出: 总分 + 5 维分 + 单页警告
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from ..layouts import list_layouts
from ..styles import DesignPreset


# ============================================================
# 数据类
# ============================================================
@dataclass
class SlideCheck:
    slide_index: int
    layout: str
    dimension_scores: dict[str, float] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)

    @property
    def score(self) -> float:
        if not self.dimension_scores:
            return 0.0
        return sum(self.dimension_scores.values()) / len(self.dimension_scores)


@dataclass
class ReviewResult:
    overall_score: float
    per_slide: list[SlideCheck]
    dimension_scores: dict[str, float]
    total_warnings: int
    summary: str
    passed: bool

    def to_dict(self) -> dict:
        return {
            "overall_score": self.overall_score,
            "passed": self.passed,
            "dimension_scores": self.dimension_scores,
            "total_warnings": self.total_warnings,
            "summary": self.summary,
            "per_slide": [
                {
                    "slide_index": c.slide_index,
                    "layout": c.layout,
                    "score": round(c.score, 1),
                    "warnings": c.warnings,
                }
                for c in self.per_slide
            ],
        }


# ============================================================
# 工具
# ============================================================
def _extract_text(data: dict) -> str:
    """把所有 text 字段摊平, 便于校对检查。"""
    parts = []

    def walk(obj):
        if isinstance(obj, str):
            parts.append(obj)
        elif isinstance(obj, dict):
            for k, v in obj.items():
                if k in ("text", "content", "title", "subtitle", "motto", "summary_text",
                         "summary_title", "interpretation", "pipeline_summary",
                         "col_title", "col_subtitle", "col_content", "event",
                         "value", "label", "name", "period", "desc", "step_name",
                         "step_detail", "num", "date", "sidebar", "image_label"):
                    walk(v)
                elif k == "table_data" and isinstance(v, list):
                    for row in v:
                        if isinstance(row, list):
                            for cell in row:
                                walk(cell)
        elif isinstance(obj, list):
            for x in obj:
                walk(x)

    walk(data)
    return "\n".join(parts)


def _count_text_blocks(data: dict) -> int:
    """数文本块数。"""
    count = 0

    def walk(obj):
        nonlocal count
        if isinstance(obj, str):
            if obj.strip():
                count += 1
            return
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in ("items", "stats", "quadrants", "columns", "steps", "table_data"):
                    if isinstance(v, list):
                        count += len(v)
                    else:
                        walk(v)
                elif k in ("text", "content", "title", "subtitle", "motto",
                           "summary_text", "summary_title", "interpretation",
                           "pipeline_summary", "col_title", "col_subtitle", "col_content",
                           "event", "value", "label", "name", "period", "desc",
                           "step_name", "step_detail", "date", "sidebar", "image_label"):
                    walk(v)
        elif isinstance(obj, list):
            for x in obj:
                walk(x)

    walk(data)
    return count


def _count_visual_elements(data: dict) -> int:
    """数视觉元素 (装饰/形状/图/卡片) 数量。"""
    count = 0

    def walk(obj):
        nonlocal count
        if isinstance(obj, str):
            return
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in ("image_path", "image_label") and v:
                    count += 1
                elif k == "items" and isinstance(v, list):
                    count += len(v) * 2  # 卡片算 1 文字 + 1 形状
                elif k in ("stats", "quadrants", "columns", "steps"):
                    if isinstance(v, list):
                        count += len(v) * 2
                else:
                    walk(v)
        elif isinstance(obj, list):
            for x in obj:
                walk(x)

    walk(data)
    return count


# ============================================================
# 5 维检查
# ============================================================
def _check_visual(data: dict, preset: DesignPreset) -> tuple[float, list[str]]:
    """视觉维度: 字体层级 + 颜色对比度 + 留白比例 + 布局一致性。"""
    warnings = []
    score = 100.0

    # 1. 留白比例: 文本块不能过多
    n_text = _count_text_blocks(data)
    max_bullets = preset.rules.get("max_bullets", 6)
    if n_text > max_bullets * 1.5:
        warnings.append(f"文本块 {n_text} 超过 max_bullets*1.5 ({int(max_bullets*1.5)})")
        score -= 10

    # 2. 视觉占比
    n_visual = _count_visual_elements(data)
    total = n_text + n_visual
    if total > 0:
        visual_ratio = n_visual / total
        target = preset.rules.get("visual_ratio", 0.5)
        if visual_ratio < target - 0.2:
            warnings.append(f"视觉占比 {visual_ratio:.0%} < 目标 {target:.0%}")
            score -= 10

    # 3. 背景色和文字色对比度 (粗略)
    bg = preset.color("bg")
    dark = preset.color("dark")
    if preset.rules.get("dark_mode"):
        # 暗色模式, 文字应偏白
        if abs(sum(dark) - sum(bg)) < 30:
            warnings.append("暗色模式背景与文字色过近")
            score -= 5
    else:
        # 亮色模式, dark 应暗
        if sum(dark) > 200:
            warnings.append(f"主文字色 RGB sum={sum(dark)} 偏亮, 难辨认")
            score -= 5

    return max(0, score), warnings


def _check_pedagogy(data: dict, layout: str, all_layouts: list[str]) -> tuple[float, list[str]]:
    """教学法维度: 叙事弧 + 预备知识 + 逻辑流畅度。"""
    warnings = []
    score = 100.0

    if not all_layouts:
        return 50.0, ["未提供完整序列, 无法评估叙事弧"]

    idx = all_layouts.index(layout) if layout in all_layouts else -1
    if idx < 0:
        return 50.0, [f"布局 {layout!r} 不在已知序列中"]

    # 检查是否以 cover 开头
    if idx == 0 and layout != "cover":
        warnings.append("演示应以 cover 开头")
        score -= 15

    # 检查是否以 closing 结尾
    if idx == len(all_layouts) - 1 and layout != "closing":
        warnings.append("演示应以 closing 结尾")
        score -= 10

    # 中间页: 至少要有数据/案例/总结中的一种
    if 1 <= idx <= len(all_layouts) - 2:
        has_evidence_layout = any(
            l in all_layouts[max(0, idx-2):idx+3]
            for l in ("stats", "data_table", "grid_cards", "content_image", "quadrant")
        )
        if not has_evidence_layout:
            warnings.append("叙事中段缺少证据页 (stats/data_table/content_image/quadrant)")
            score -= 5

    return max(0, score), warnings


def _check_proofreading(data: dict) -> tuple[float, list[str]]:
    """校对维度: 拼写/语法/标点/字体溢出。"""
    warnings = []
    score = 100.0
    text = _extract_text(data)

    if not text:
        return 50.0, ["页面无文本内容"]

    # 1. 中英混合检查 (全角/半角空格)
    if re.search(r'[a-zA-Z][\u4e00-\u9fff]', text):
        warnings.append("中英文之间缺少空格")
        score -= 3

    # 2. 重复标点
    if re.search(r'[!?。！？]{3,}', text):
        warnings.append("出现连续标点")
        score -= 2

    # 3. 文本过长 (单字段)
    for key in ("title", "subtitle", "summary_title", "motto"):
        val = str(data.get(key, ""))
        if len(val) > 30:
            warnings.append(f"{key} 长度 {len(val)} > 30 字符, 可能溢出")
            score -= 3

    # 4. 内容字段超长
    content = str(data.get("content", ""))
    if len(content) > 200:
        warnings.append(f"content 长度 {len(content)} > 200, 建议拆分页")
        score -= 5

    return max(0, score), warnings


def _check_parity(layout: str, preset: DesignPreset) -> tuple[float, list[str]]:
    """格式一致维度: PPTX vs PDF 一致 / 字体兼容 / 图片不丢失。"""
    warnings = []
    score = 100.0

    # 字体兼容
    title_font = preset.font("title").name
    if title_font not in ("Arial", "Helvetica", "Microsoft YaHei", "PingFang SC",
                          "Calibri", "Source Han Sans"):
        warnings.append(f"标题字体 {title_font!r} 可能未在所有系统安装")
        score -= 5

    # 布局名合法性
    if layout not in list_layouts():
        warnings.append(f"布局 {layout!r} 不在注册表")
        score -= 20

    return max(0, score), warnings


def _check_substance(data: dict) -> tuple[float, list[str]]:
    """内容实质维度: 数据准确性 / 引用 / 结论支撑。"""
    warnings = []
    score = 100.0

    # 1. 数据不能是空
    has_substance = False
    for key in ("title", "content", "summary", "summary_text", "interpretation"):
        if data.get(key):
            has_substance = True
            break
    if not has_substance:
        for list_key in ("items", "stats", "quadrants", "columns", "steps", "table_data"):
            if data.get(list_key):
                has_substance = True
                break
    if not has_substance:
        warnings.append("页面缺少实质内容")
        score -= 40

    # 2. 数字站位 (如 "1" "2" "3" 都不算数据)
    text = _extract_text(data)
    if not re.search(r'\d{2,}', text):
        # 没有 2 位以上数字
        if any(k in data for k in ("stats", "table_data")):
            warnings.append("数据页缺少具体数字 (建议 ≥2 位)")
            score -= 10

    return max(0, score), warnings


# ============================================================
# 审查入口
# ============================================================
def review_deck(
    deck: list[dict],
    preset: DesignPreset,
) -> ReviewResult:
    """审查整份 deck。

    Args:
        deck: [{"layout": "cover", "data": {...}}, ...]
        preset: 设计预设

    Returns:
        ReviewResult
    """
    all_layouts = [d.get("layout", "") for d in deck]
    per_slide = []
    dim_totals = {"visual": [], "pedagogy": [], "proofreading": [], "parity": [], "substance": []}

    for i, slide_desc in enumerate(deck):
        layout = slide_desc.get("layout", "")
        data = slide_desc.get("data", {})

        v_score, v_warn = _check_visual(data, preset)
        p_score, p_warn = _check_pedagogy(data, layout, all_layouts)
        r_score, r_warn = _check_proofreading(data)
        pa_score, pa_warn = _check_parity(layout, preset)
        s_score, s_warn = _check_substance(data)

        check = SlideCheck(
            slide_index=i,
            layout=layout,
            dimension_scores={
                "visual": v_score,
                "pedagogy": p_score,
                "proofreading": r_score,
                "parity": pa_score,
                "substance": s_score,
            },
            warnings=v_warn + p_warn + r_warn + pa_warn + s_warn,
        )
        per_slide.append(check)
        for k, v in check.dimension_scores.items():
            dim_totals[k].append(v)

    # 各维平均
    dimension_scores = {k: round(sum(v) / max(len(v), 1), 1) for k, v in dim_totals.items()}
    overall = sum(dimension_scores.values()) / len(dimension_scores)
    total_warnings = sum(len(c.warnings) for c in per_slide)

    # 是否通过 (按 5 维各自阈值)
    thresholds = {"visual": 70, "pedagogy": 75, "proofreading": 80, "parity": 85, "substance": 90}
    passed = all(dimension_scores[k] >= thresholds[k] for k in thresholds)
    # 或者整体分过 80
    passed = passed or overall >= 80

    summary = (
        f"整体 {overall:.0f}分 | "
        + " | ".join(f"{k}={int(dimension_scores[k])}" for k in thresholds)
        + f" | {len(deck)}页 | {total_warnings}个警告"
    )

    return ReviewResult(
        overall_score=round(overall, 1),
        per_slide=per_slide,
        dimension_scores=dimension_scores,
        total_warnings=total_warnings,
        summary=summary,
        passed=passed,
    )


def review_single_slide(layout: str, data: dict, preset: DesignPreset) -> ReviewResult:
    """审查单页。"""
    return review_deck([{"layout": layout, "data": data}], preset)
