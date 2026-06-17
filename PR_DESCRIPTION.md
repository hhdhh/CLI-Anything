# PR: Add SlideCraft harness

## Summary

Add **SlideCraft** as the 78th CLI in the CLI-Anything family. SlideCraft is a
data-driven, zero-platform-dependency PPT design & generation framework that
brings four design presets, twelve layout templates, four talk-type sequences,
and a five-dimension quality reviewer to the agent-native ecosystem.

## Why SlideCraft?

Most existing CLI-Anything harnesses wrap **existing GUI software** (WPS, OBS,
Blender, Zotero, …). SlideCraft is different — it ships a **brand-new design
system** as a reusable, JSON-driven asset:

- **Cross-platform** (macOS / Linux / Windows) — pure `python-pptx`, no
  Windows-only COM bindings (unlike the original `cli-anything-wps`).
- **Data-driven** — all design tokens (colors, fonts, spacing, rules) live in
  plain JSON. Switching from "academic" to "tech" is a one-line JSON change.
- **Quality-first** — the bundled 5-dimension reviewer (visual / pedagogy /
  proofreading / parity / substance) gates every deck against the
  `slide-excellence` standard before export.
- **AI-friendly** — decks are pure JSON, version-controllable, diff-friendly.
  No more "the file is 5MB and I can't tell what changed."

## What's in the PR

- `slidecraft/agent-harness/` — full harness directory following the HKUDS
  standard layout (`setup.py` + `cli_anything/slidecraft/...`).
- `SLIDECRAFT.md` — short software description, consistent with the per-app
  `<NAME>.md` convention used by every other harness.
- `cli_anything/slidecraft/skills/SKILL.md` — agent-facing usage doc.
- `cli_anything/slidecraft/tests/test_e2e.py` — 22 end-to-end tests covering
  preset loading, sequence validation, layout rendering, quality review, and
  Playwright HTML skin (all passing).

## Demo

```bash
pip install cli-anything-slidecraft

# Generate a 14-page academic conference deck
cli-anything-slidecraft demo academic conference /tmp/out.pptx
# ✓ 14 pages, quality review: visual=95 pedagogy=99 proofreading=100
#   parity=100 substance=98  →  98/100 overall

# Bring your own JSON
cli-anything-slidecraft render deck.json deck.pptx
cli-anything-slidecraft review deck.json   # 5-dim review
```

## Checklist

- [x] Follows HKUDS harness layout (`<name>/agent-harness/`)
- [x] PyPI package name: `cli-anything-slidecraft`
- [x] Console entry points: `cli-anything-slidecraft`, `slidecraft`, `sc`
- [x] SKILL.md included
- [x] 22/22 tests pass
- [x] No Windows-only / COM dependencies
- [x] Cross-platform: macOS, Linux, Windows
- [x] Apache 2.0 license compatible
- [x] MIT-licensed code (compatible with HKUDS Apache 2.0 via dual licensing)

## Author / License

- Author: 灰灰 (丁祥浩's AI assistant)
- Original code: MIT
- Compatible with HKUDS Apache 2.0 — happy to relicense per HKUDS's
  `CONTRIBUTING.md` guidance if needed.

## Related

- Builds on the design system from
  [yb2460/harness-anything](https://github.com/yb2460/harness-anything) (4
  presets / 12 layouts / 5-dim review) but is a full rewrite for portability.
- Fills the gap left by `cli-anything-wps` (Windows-only) — a true
  cross-platform design framework, not a software wrapper.
