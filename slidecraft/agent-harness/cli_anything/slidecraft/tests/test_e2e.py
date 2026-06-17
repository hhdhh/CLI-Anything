"""SlideCraft 端到端测试。"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

# 让 import 找得到 src/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent))

from cli_anything.slidecraft.layouts import list_layouts, get_layout
from cli_anything.slidecraft.sequences import list_sequences, load_sequence
from cli_anything.slidecraft.styles import list_presets, load_preset
from cli_anything.slidecraft.quality import review_deck, review_single_slide
from cli_anything.slidecraft.render.builder import DeckBuilder, build_deck


class TestStyles(unittest.TestCase):
    """预设加载测试。"""

    def test_list_presets(self):
        presets = list_presets()
        self.assertEqual(set(presets), {"academic", "consultant", "business", "tech"})

    def test_load_all_presets(self):
        for name in list_presets():
            p = load_preset(name)
            self.assertEqual(p.name, name)
            self.assertIn("primary", p.colors)
            self.assertIn("title", p.fonts)
            self.assertGreater(p.font("title").size, 30)
            self.assertIn("max_bullets", p.rules)

    def test_preset_hex_color(self):
        p = load_preset("academic")
        self.assertEqual(p.hex_color("primary"), "1A3C8B")
        self.assertEqual(p.hex_color("secondary"), "E67733")

    def test_preset_invalid_color(self):
        p = load_preset("academic")
        with self.assertRaises(KeyError):
            p.color("nonexistent")

    def test_dark_mode_for_tech(self):
        p = load_preset("tech")
        self.assertTrue(p.rules.get("dark_mode"))
        # 暗色模式: bg 和 dark 应接近
        self.assertEqual(p.color("bg"), p.color("dark"))


class TestSequences(unittest.TestCase):
    """演讲序列测试。"""

    def test_list_sequences(self):
        seqs = list_sequences()
        self.assertEqual(set(seqs), {"conference", "business", "defense", "school"})

    def test_load_all_sequences(self):
        for name in list_sequences():
            seq = load_sequence(name)
            self.assertEqual(seq.name, name)
            # 每页必须用真实存在的布局
            bad = seq.validate()
            self.assertEqual(bad, [], f"序列 {name} 引用了不存在的布局: {bad}")

    def test_sequence_starts_with_cover(self):
        for name in list_sequences():
            seq = load_sequence(name)
            self.assertEqual(seq.slides[0], "cover", f"{name} 不以 cover 开头")

    def test_sequence_ends_with_closing(self):
        for name in list_sequences():
            seq = load_sequence(name)
            self.assertEqual(seq.slides[-1], "closing", f"{name} 不以 closing 结尾")

    def test_business_sequence_length(self):
        seq = load_sequence("business")
        self.assertLessEqual(len(seq.slides), 15)


class TestLayouts(unittest.TestCase):
    """布局测试。"""

    def test_list_layouts(self):
        layouts = list_layouts()
        # 至少 12 个
        self.assertGreaterEqual(len(layouts), 12)

    def test_all_layouts_callable(self):
        for ln in list_layouts():
            fn = get_layout(ln)
            self.assertTrue(callable(fn))


class TestRender(unittest.TestCase):
    """渲染测试。"""

    def setUp(self):
        self.tmpdir = Path(tempfile.mkdtemp())
        self.preset = load_preset("academic")
        self.sequence = load_sequence("conference")

    def test_render_full_deck(self):
        slide_data = [{} for _ in self.sequence.slides]
        builder = DeckBuilder(
            preset=self.preset,
            sequence=self.sequence,
            slide_data=slide_data,
            title="test",
        )
        out = builder.render(self.tmpdir / "test.pptx")
        self.assertTrue(out.exists())
        self.assertGreater(out.stat().st_size, 1000)

    def test_render_with_real_data(self):
        from cli_anything.slidecraft.cli import _make_demo_data
        slide_data = _make_demo_data(self.sequence)
        builder = DeckBuilder(
            preset=self.preset,
            sequence=self.sequence,
            slide_data=slide_data,
            title="real",
        )
        out = builder.render(self.tmpdir / "real.pptx")
        self.assertTrue(out.exists())
        # 验证 PPTX 可以被打开
        from pptx import Presentation
        prs = Presentation(str(out))
        self.assertEqual(len(prs.slides), len(self.sequence.slides))
        self.assertAlmostEqual(prs.slide_width.inches, 10.0, places=1)
        self.assertAlmostEqual(prs.slide_height.inches, 5.625, places=2)

    def test_serialization_roundtrip(self):
        from cli_anything.slidecraft.cli import _make_demo_data
        slide_data = _make_demo_data(self.sequence)
        builder = DeckBuilder(
            preset=self.preset,
            sequence=self.sequence,
            slide_data=slide_data,
            title="roundtrip",
        )
        d = builder.to_dict()
        json_str = json.dumps(d, ensure_ascii=False)
        d2 = json.loads(json_str)
        builder2 = DeckBuilder.from_dict(d2)
        self.assertEqual(builder.title, builder2.title)
        self.assertEqual(builder.sequence.name, builder2.sequence.name)
        self.assertEqual(len(builder.slide_data), len(builder2.slide_data))


class TestQuality(unittest.TestCase):
    """质量审查测试。"""

    def setUp(self):
        self.preset = load_preset("academic")
        self.sequence = load_sequence("conference")

    def test_review_full_deck(self):
        from cli_anything.slidecraft.cli import _make_demo_data
        slide_data = _make_demo_data(self.sequence)
        deck_desc = [
            {"layout": ln, "data": sd}
            for ln, sd in zip(self.sequence.slides, slide_data)
        ]
        result = review_deck(deck_desc, self.preset)
        self.assertGreater(result.overall_score, 80)
        self.assertEqual(len(result.per_slide), len(self.sequence.slides))
        # 5 维都应有分
        self.assertEqual(set(result.dimension_scores.keys()),
                         {"visual", "pedagogy", "proofreading", "parity", "substance"})

    def test_review_single_slide(self):
        result = review_single_slide("cover", {"title": "test"}, self.preset)
        self.assertEqual(len(result.per_slide), 1)

    def test_review_flags_issues(self):
        # 一个明显的坏 case: 空数据 + 奇怪布局
        result = review_single_slide("unknown_layout", {}, self.preset)
        # parity 维度会扣分 (布局不存在)
        self.assertLess(result.dimension_scores["parity"], 100)

    def test_review_flags_visual_ratio(self):
        # 大量文字 + 少量视觉
        data = {"title": "x" * 30, "subtitle": "y" * 30, "content": "z" * 200}
        result = review_single_slide("content_image", data, self.preset)
        # visual 应该被扣分
        self.assertLess(result.dimension_scores["visual"], 100)


class TestHTMLSkin(unittest.TestCase):
    """HTML 皮肤测试 (Playwright 集成)。"""

    def test_render_cover_html(self):
        from cli_anything.slidecraft.render.html_skin import render_cover_html
        p = load_preset("tech")
        html = render_cover_html(p, "TEST", "subtitle")
        self.assertIn("TEST", html)
        self.assertIn("0F1423", html)  # tech primary hex

    def test_render_closing_html(self):
        from cli_anything.slidecraft.render.html_skin import render_closing_html
        p = load_preset("academic")
        html = render_closing_html(p, "TITLE", "text", "motto")
        self.assertIn("TITLE", html)
        self.assertIn("1A3C8B", html)

    def test_playwright_png(self):
        """如果 Playwright 装了就跑, 没装就跳过。"""
        try:
            from cli_anything.slidecraft.render.html_skin import render_cover_html, html_to_png
        except ImportError:
            self.skipTest("html_skin 模块不可用")
        try:
            p = load_preset("tech")
            html = render_cover_html(p, "T", "S")
            out = html_to_png(html, self._tmp() / "test.png")
            self.assertTrue(out.exists())
            self.assertGreater(out.stat().st_size, 1000)
        except RuntimeError as e:
            self.skipTest(f"Playwright 不可用: {e}")

    def _tmp(self):
        if not hasattr(self, "_tmpdir"):
            self._tmpdir = Path(tempfile.mkdtemp())
        return self._tmpdir


if __name__ == "__main__":
    unittest.main(verbosity=2)
