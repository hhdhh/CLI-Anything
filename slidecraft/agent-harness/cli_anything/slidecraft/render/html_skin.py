"""HTML 模板皮肤 —— 用 Chromium 把 PPT 数据渲染成 HTML 截图当背景图。

可选增强: 封面/结语这种深色大页面, 拿 Playwright 渲染一个超精致的 HTML 当背景。
需要: playwright + 已安装 chromium (playwright install chromium)
"""

from __future__ import annotations

from pathlib import Path


# ============================================================
# 内置 HTML 皮肤
# ============================================================
COVER_SKIN = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{
  width: 1920px; height: 1080px;
  background: linear-gradient(135deg, {primary_hex} 0%, {secondary_hex} 100%);
  font-family: {font_name}, "PingFang SC", sans-serif;
  display: flex; align-items: center; justify-content: center;
  position: relative; overflow: hidden;
}}
body::before {{
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; height: 20px;
  background: {accent_hex};
}}
body::after {{
  content: '';
  position: absolute;
  bottom: 0; left: 0; right: 0; height: 20px;
  background: {accent_hex};
}}
.title {{
  color: white;
  font-size: 200px;
  font-weight: 800;
  text-align: center;
  letter-spacing: 8px;
  text-shadow: 0 8px 32px rgba(0,0,0,0.3);
  z-index: 1;
}}
.subtitle {{
  position: absolute;
  bottom: 200px;
  width: 100%;
  text-align: center;
  color: {light_text_hex};
  font-size: 60px;
  font-weight: 300;
  letter-spacing: 4px;
}}
</style></head>
<body>
  <div class="title">{title}</div>
  <div class="subtitle">{subtitle}</div>
</body></html>
"""


CLOSING_SKIN = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{
  width: 1920px; height: 1080px;
  background: {primary_hex};
  font-family: {font_name}, "PingFang SC", sans-serif;
  display: flex; align-items: center; justify-content: center;
  flex-direction: column;
  position: relative; overflow: hidden;
}}
body::before {{
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 20px;
  background: {accent_hex};
}}
.summary-title {{
  color: white;
  font-size: 180px;
  font-weight: 800;
  text-align: center;
  letter-spacing: 8px;
}}
.divider {{
  width: 600px; height: 4px;
  background: {light_text_hex};
  margin: 60px 0;
}}
.summary-text {{
  color: {light_text_hex};
  font-size: 48px;
  text-align: center;
  line-height: 1.8;
  max-width: 1400px;
}}
.motto {{
  color: {light_text_hex};
  font-size: 80px;
  font-weight: 300;
  letter-spacing: 4px;
  margin-top: 80px;
}}
body::after {{
  content: '';
  position: absolute; bottom: 0; left: 0; right: 0; height: 20px;
  background: {accent_hex};
}}
</style></head>
<body>
  <div class="summary-title">{summary_title}</div>
  <div class="divider"></div>
  <div class="summary-text">{summary_text}</div>
  <div class="motto">{motto}</div>
</body></html>
"""


def render_cover_html(preset, title: str, subtitle: str = "") -> str:
    """生成封面 HTML。"""
    return COVER_SKIN.format(
        primary_hex=f"#{preset.hex_color('primary')}",
        secondary_hex=f"#{preset.hex_color('secondary')}",
        accent_hex=f"#{preset.hex_color('accent')}",
        light_text_hex=f"#{preset.hex_color('light_text')}",
        font_name=preset.font("title").name,
        title=title,
        subtitle=subtitle,
    )


def render_closing_html(preset, summary_title: str, summary_text: str, motto: str) -> str:
    return CLOSING_SKIN.format(
        primary_hex=f"#{preset.hex_color('primary')}",
        accent_hex=f"#{preset.hex_color('accent')}",
        light_text_hex=f"#{preset.hex_color('light_text')}",
        font_name=preset.font("title").name,
        summary_title=summary_title,
        summary_text=summary_text,
        motto=motto,
    )


# ============================================================
# Playwright 渲染器
# ============================================================
def html_to_png(html: str, output_png: Path, width: int = 1920, height: int = 1080) -> Path:
    """用 Playwright 渲染 HTML 到 PNG (作为背景图用)。

    返回 PNG 路径。如果 Playwright 不可用, 抛 RuntimeError。
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise RuntimeError(
            "Playwright 未安装. 装: pip install playwright && playwright install chromium"
        )

    output_png = Path(output_png)
    output_png.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(
            viewport={"width": width, "height": height},
            device_scale_factor=1,
        )
        page = context.new_page()
        page.set_content(html, wait_until="load")
        page.wait_for_timeout(200)  # 让字体稳一下
        page.screenshot(path=str(output_png), full_page=False)
        browser.close()
    return output_png
