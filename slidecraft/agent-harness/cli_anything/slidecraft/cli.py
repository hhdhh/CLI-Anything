"""SlideCraft CLI —— 命令行入口。

子命令:
  preset list / info / show <name>
  layout list / info / show <name>
  sequence list / info / show <name>
  render <deck.json> <output.pptx>     从 JSON 描述渲染
  review <deck.json>                   审查 JSON 描述
  demo <preset> <sequence> <out.pptx>  用 demo data 快速生成
  repl                                  交互模式
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .layouts import list_layouts
from .quality import review_deck
from .render.builder import DeckBuilder, build_deck
from .sequences import list_sequences, load_sequence
from .styles import list_presets, load_preset


# ============================================================
# 子命令实现
# ============================================================
def cmd_preset_list() -> int:
    presets = list_presets()
    print("可用预设:")
    for p in presets:
        d = load_preset(p)
        print(f"  - {p:14s}  {d.display_name:10s}  {d.description[:60]}")
    return 0


def cmd_preset_info(name: str) -> int:
    p = load_preset(name)
    print(f"预设 {p.name} ({p.display_name})")
    print(f"  描述: {p.description}")
    print(f"  来源: {p.source}")
    print(f"\n  颜色:")
    for k, v in p.colors.items():
        print(f"    {k:12s} RGB{v}  #{p.hex_color(k)}")
    print(f"\n  字体:")
    for k, v in p.fonts.items():
        print(f"    {k:12s} {v.name:20s} {v.size}pt bold={v.bold} color=RGB{v.color}")
    print(f"\n  间距:")
    for k, v in p.spacing.__dict__.items():
        print(f"    {k:14s} {v}")
    print(f"\n  规则:")
    for k, v in p.rules.items():
        print(f"    {k:20s} {v}")
    return 0


def cmd_layout_list() -> int:
    layouts = list_layouts()
    print(f"可用布局 ({len(layouts)} 个):")
    for ln in layouts:
        print(f"  - {ln}")
    return 0


def cmd_sequence_list() -> int:
    seqs = list_sequences()
    print(f"可用演讲序列 ({len(seqs)} 个):")
    for s in seqs:
        d = load_sequence(s)
        print(f"  - {s:14s}  {d.display_name:10s}  {len(d.slides):2d}页  {d.description[:60]}")
    return 0


def cmd_sequence_info(name: str) -> int:
    seq = load_sequence(name)
    print(f"序列 {seq.name} ({seq.display_name})")
    print(f"  描述: {seq.description}")
    print(f"  规则: {seq.rules}")
    print(f"  页数: {len(seq.slides)}")
    print(f"  页面序列:")
    for i, ln in enumerate(seq.slides, 1):
        print(f"    {i:2d}. {ln}")
    return 0


def cmd_render(deck_json: str, output: str) -> int:
    """从 JSON 描述渲染 PPTX。"""
    path = Path(deck_json)
    if not path.exists():
        print(f"错误: 文件 {deck_json} 不存在", file=sys.stderr)
        return 1
    data = json.loads(path.read_text(encoding="utf-8"))
    out = build_deck(data, output)
    print(f"✓ 已生成: {out}  ({out.stat().st_size:,} bytes)")
    return 0


def cmd_review(deck_json: str) -> int:
    """审查 JSON 描述。"""
    path = Path(deck_json)
    if not path.exists():
        print(f"错误: 文件 {deck_json} 不存在", file=sys.stderr)
        return 1
    data = json.loads(path.read_text(encoding="utf-8"))
    builder = DeckBuilder.from_dict(data)
    deck_desc = [
        {"layout": ln, "data": sd}
        for ln, sd in zip(builder.sequence.slides, builder.slide_data)
    ]
    result = review_deck(deck_desc, builder.preset)
    print(f"\n=== 质量审查报告 ===")
    print(f"  标题: {builder.title}")
    print(f"  预设: {builder.preset.name} ({builder.preset.display_name})")
    print(f"  序列: {builder.sequence.name} ({builder.sequence.display_name})")
    print(f"  总结: {result.summary}")
    print(f"  通过: {'✓ 是' if result.passed else '✗ 否'}")
    print(f"\n  各维度分:")
    thresholds = {"visual": 70, "pedagogy": 75, "proofreading": 80, "parity": 85, "substance": 90}
    for k, v in result.dimension_scores.items():
        mark = "✓" if v >= thresholds[k] else "✗"
        print(f"    {mark} {k:14s} {v:5.1f} / 100  (阈值 {thresholds[k]})")
    print(f"\n  逐页详情:")
    for check in result.per_slide:
        warn_str = f"  ⚠ {len(check.warnings)}" if check.warnings else ""
        print(f"    [{check.slide_index+1:2d}] {check.layout:14s}  分={check.score:5.1f}{warn_str}")
        for w in check.warnings[:3]:  # 最多显示 3 条
            print(f"         - {w}")
    return 0 if result.passed else 1


def cmd_demo(preset_name: str, seq_name: str, output: str, html_skin: bool = False) -> int:
    """用 demo data 快速生成。"""
    p = load_preset(preset_name)
    seq = load_sequence(seq_name)
    slide_data = _make_demo_data(seq)
    builder = DeckBuilder(
        preset=p,
        sequence=seq,
        slide_data=slide_data,
        title=f"{p.display_name} · {seq.display_name} Demo",
        author="SlideCraft",
    )
    out = builder.render(output, use_html_skin=html_skin)
    skin_str = " (含 HTML 背景)" if html_skin else ""
    print(f"✓ Demo 已生成{skin_str}: {out}")
    # 顺便审查
    deck_desc = [
        {"layout": ln, "data": sd}
        for ln, sd in zip(builder.sequence.slides, builder.slide_data)
    ]
    review = review_deck(deck_desc, p)
    print(f"  审查: {review.summary}")
    return 0 if review.passed else 0  # demo 总是返回 0


# ============================================================
# Demo data
# ============================================================
def _make_demo_data(seq) -> list[dict]:
    """为每种布局生成 demo 数据。"""
    demo: list[dict] = []

    for ln in seq.slides:
        if ln == "cover":
            demo.append({
                "title": f"{seq.display_name}",
                "subtitle": f"{len(seq.slides)} 页演示 · SlideCraft 自动生成",
                "date": "2026-06-17",
            })
        elif ln == "toc":
            items = []
            for i, s in enumerate(seq.slides[1:-1], 1):
                items.append({"num": f"0{i}", "title": s, "desc": _layout_desc(s)})
            demo.append({"title": "目  录", "items": items})
        elif ln == "overview":
            items = [
                {"label": "核心数据 1", "value": "1,234"},
                {"label": "核心数据 2", "value": "567"},
                {"label": "核心数据 3", "value": "89%"},
                {"label": "核心数据 4", "value": "12 人"},
                {"label": "核心数据 5", "value": "45 项"},
                {"label": "核心数据 6", "value": "2026 年"},
                {"label": "核心数据 7", "value": "100%"},
                {"label": "核心数据 8", "value": "TOP 1"},
            ]
            demo.append({"title": "概览", "items": items, "sidebar": "侧边\n荣誉\n栏"})
        elif ln == "timeline":
            items = [
                {"date": "2020", "event": "起点 · 探索期"},
                {"date": "2021", "event": "产品 1.0 发布"},
                {"date": "2022", "event": "用户突破 10 万"},
                {"date": "2023", "event": "B 轮融资完成"},
                {"date": "2024", "event": "海外市场拓展"},
                {"date": "2025", "event": "AI 能力集成"},
            ]
            demo.append({"title": "发展时间轴", "items": items})
        elif ln == "grid_cards":
            items = [
                {"name": "张三", "period": "2020-2022", "desc": "技术负责人"},
                {"name": "李四", "period": "2021-2023", "desc": "产品经理"},
                {"name": "王五", "period": "2022-2024", "desc": "设计师"},
                {"name": "赵六", "period": "2023-2025", "desc": "运营总监"},
                {"name": "钱七", "period": "2020-2021", "desc": "联合创始人"},
                {"name": "孙八", "period": "2024-2025", "desc": "数据科学家"},
                {"name": "周九", "period": "2022-2024", "desc": "市场总监"},
                {"name": "吴十", "period": "2025", "desc": "算法工程师"},
            ]
            demo.append({"title": "核心团队", "items": items})
        elif ln == "quadrant":
            demo.append({
                "title": "四象限分析",
                "quadrants": [
                    {"subtitle": "高优 · 紧急", "content": "立即处理的关键事项", "color": "primary"},
                    {"subtitle": "高优 · 不紧急", "content": "重要但不紧急的计划", "color": "secondary"},
                    {"subtitle": "低优 · 紧急", "content": "需要快速响应", "color": "accent"},
                    {"subtitle": "低优 · 不紧急", "content": "可延后处理", "color": "light"},
                ],
            })
        elif ln == "stats":
            stats = [
                {"num": "10K+", "label": "用户数"},
                {"num": "99.9%", "label": "可用性"},
                {"num": "50+", "label": "合作伙伴"},
                {"num": "30+", "label": "国家覆盖"},
                {"num": "24/7", "label": "全天候支持"},
                {"num": "1M+", "label": "API 调用"},
            ]
            demo.append({
                "title": "关键指标",
                "stats": stats,
                "summary": "这些数据展示了我们在过去一年中取得的关键进展。用户规模、产品稳定性、合作伙伴生态都达到了新的高度。",
            })
        elif ln == "three_col":
            demo.append({
                "title": "三种方案对比",
                "columns": [
                    {"col_title": "方案 A", "col_subtitle": "稳健路径", "col_content": "采用成熟技术栈\n实施周期 6 个月\n成本可控\n风险较低"},
                    {"col_title": "方案 B", "col_subtitle": "平衡路径", "col_content": "核心自研 + 外包\n实施周期 4 个月\n成本中等\n风险中等"},
                    {"col_title": "方案 C", "col_subtitle": "激进路径", "col_content": "全新技术栈\n实施周期 3 个月\n成本较高\n风险较高"},
                ],
            })
        elif ln == "pipeline":
            steps = [
                {"step_name": "需求", "step_detail": "收集用户反馈和市场调研"},
                {"step_name": "设计", "step_detail": "产品原型和技术方案"},
                {"step_name": "开发", "step_detail": "敏捷迭代, 持续集成"},
                {"step_name": "测试", "step_detail": "自动化测试 + QA"},
                {"step_name": "发布", "step_detail": "灰度发布, 监控指标"},
                {"step_name": "运维", "step_detail": "监控告警, 持续优化"},
            ]
            demo.append({
                "title": "完整流程",
                "steps": steps,
                "pipeline_summary": "从需求到运维的完整闭环, 6 个核心环节紧密协作",
            })
        elif ln == "data_table":
            demo.append({
                "title": "产品对比",
                "col1_name": "产品",
                "col2_name": "市场份额",
                "table_data": [
                    ["产品 A", "32%"],
                    ["产品 B", "25%"],
                    ["产品 C", "18%"],
                    ["产品 D", "12%"],
                    ["产品 E", "8%"],
                    ["其他", "5%"],
                ],
                "interpretation": "市场呈现头部集中趋势, Top 3 占 75% 份额, 中长尾仍有差异化机会。",
            })
        elif ln == "content_image":
            demo.append({
                "title": "产品截图",
                "content": "本产品提供完整的 PPT 设计系统, 支持 4 套预设, 12 种布局, 5 维质量审查。\n\n核心特性:\n- 数据驱动, JSON 即可换皮\n- macOS 原生支持, 无需 COM 依赖\n- 5 维质量审查, 出版品质保障\n- Playwright 可选增强, 拿 HTML 模板当封面",
                "image_label": "[ 产品截图 ]",
            })
        elif ln == "closing":
            demo.append({
                "summary_title": "感谢聆听",
                "summary_text": "本演示展示了 SlideCraft 框架的核心能力。\n如有问题, 欢迎进一步交流。",
                "motto": "数据驱动设计, 框架解放创造",
            })
        else:
            demo.append({})
    return demo


def _layout_desc(name: str) -> str:
    """布局简短描述。"""
    return {
        "cover": "开场",
        "toc": "目录导航",
        "overview": "信息总览",
        "timeline": "时间脉络",
        "quadrant": "分类对比",
        "grid_cards": "人物卡片",
        "stats": "关键数据",
        "three_col": "三种方案",
        "pipeline": "流程管道",
        "data_table": "数据对比",
        "content_image": "图文介绍",
        "closing": "结尾致谢",
    }.get(name, "")


# ============================================================
# REPL
# ============================================================
def cmd_repl() -> int:
    """交互模式。"""
    print("SlideCraft REPL —— 输入 'help' 看命令, 'quit' 退出")
    print()
    while True:
        try:
            line = input("sc> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not line:
            continue
        if line in ("quit", "exit", "q"):
            return 0
        if line == "help":
            print("""
  preset list              列出预设
  preset <name>            查看预设详情
  layout list              列出布局
  sequence list            列出序列
  sequence <name>          查看序列详情
  demo <preset> <seq>      生成 demo PPTX
  review <file.json>       审查 JSON
  render <file.json> <out> 渲染 JSON 到 PPTX
  quit                     退出
""")
            continue
        try:
            _repl_run(line.split())
        except SystemExit:
            return 0
        except Exception as e:
            print(f"错误: {e}")
    return 0


def _repl_run(args: list[str]) -> None:
    if not args:
        return
    cmd = args[0]
    if cmd == "preset":
        if len(args) < 2 or args[1] == "list":
            cmd_preset_list()
        else:
            cmd_preset_info(args[1])
    elif cmd == "layout":
        cmd_layout_list()
    elif cmd == "sequence":
        if len(args) < 2 or args[1] == "list":
            cmd_sequence_list()
        else:
            cmd_sequence_info(args[1])
    elif cmd == "demo":
        if len(args) < 4:
            print("用法: demo <preset> <sequence> <output.pptx> [--html-skin]")
        else:
            html_skin = "--html-skin" in args
            real_args = [a for a in args[1:] if not a.startswith("--")]
            cmd_demo(real_args[0], real_args[1], real_args[2], html_skin=html_skin)
    elif cmd == "review":
        if len(args) < 2:
            print("用法: review <deck.json>")
        else:
            cmd_review(args[1])
    elif cmd == "render":
        if len(args) < 3:
            print("用法: render <deck.json> <output.pptx>")
        else:
            cmd_render(args[1], args[2])
    else:
        print(f"未知命令: {cmd}, 输入 help")


# ============================================================
# main
# ============================================================
def main(argv: list[str] | None = None) -> int:
    """CLI 主入口。"""
    argv = argv if argv is not None else sys.argv[1:]
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0

    sub = argv[0]
    rest = argv[1:]

    if sub == "preset":
        if not rest or rest[0] == "list":
            return cmd_preset_list()
        return cmd_preset_info(rest[0])
    elif sub == "layout":
        return cmd_layout_list()
    elif sub == "sequence":
        if not rest or rest[0] == "list":
            return cmd_sequence_list()
        return cmd_sequence_info(rest[0])
    elif sub == "render":
        if len(rest) < 2:
            print("用法: render <deck.json> <output.pptx>", file=sys.stderr)
            return 1
        return cmd_render(rest[0], rest[1])
    elif sub == "review":
        if not rest:
            print("用法: review <deck.json>", file=sys.stderr)
            return 1
        return cmd_review(rest[0])
    elif sub == "demo":
        if len(rest) < 3:
            print("用法: demo <preset> <sequence> <output.pptx> [--html-skin]", file=sys.stderr)
            return 1
        html_skin = "--html-skin" in rest
        real_args = [a for a in rest if not a.startswith("--")]
        return cmd_demo(real_args[0], real_args[1], real_args[2], html_skin=html_skin)
    elif sub in ("repl", "interactive", "i"):
        return cmd_repl()
    else:
        print(f"未知子命令: {sub}\n\n{__doc__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
