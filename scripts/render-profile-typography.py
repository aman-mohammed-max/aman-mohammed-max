#!/usr/bin/env python3
"""Render profile typography to local, font-independent SVG path assets.

Requires FontTools: python3 -m pip install -r scripts/requirements-profile-typography.txt
Run from the repository root: python3 scripts/render-profile-typography.py
"""

from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = ROOT / "fonts"

COLORS = {
    "light": {"title": "#1f2328", "copy": "#59636e", "accent": "#0969da"},
    "dark": {"title": "#e6edf3", "copy": "#adbac7", "accent": "#58a6ff"},
}


def load_font(filename: str, axes: dict[str, float] | None = None) -> TTFont:
    font = TTFont(FONT_DIR / filename)
    if axes:
        font = instantiateVariableFont(font, axes, inplace=False)
    return font


def text_paths(font: TTFont, text: str, size: float, x: float, baseline: float) -> str:
    """Return glyph outline paths in SVG coordinates at a requested font size."""
    cmap = font.getBestCmap()
    glyph_set = font.getGlyphSet()
    metrics = font["hmtx"].metrics
    scale = size / font["head"].unitsPerEm
    cursor = 0.0
    paths: list[str] = []

    for char in text:
        glyph_name = cmap.get(ord(char))
        if glyph_name is None:
            raise ValueError(f"{char!r} is not present in {font['name'].getDebugName(1)}")
        pen = SVGPathPen(glyph_set)
        glyph_set[glyph_name].draw(pen)
        path = pen.getCommands()
        if path:
            paths.append(
                f'<path d="{path}" transform="translate({x + cursor * scale:.3f} '
                f'{baseline:.3f}) scale({scale:.6f} {-scale:.6f})" />'
            )
        cursor += metrics[glyph_name][0]

    return "\n    ".join(paths)


def wordmark_svg(theme: str, mobile: bool) -> str:
    colors = COLORS[theme]
    width, height = (460, 150) if mobile else (900, 210)
    title_size = 40 if mobile else 60
    copy_size = 14 if mobile else 18
    title_baseline = 59 if mobile else 88
    role_baseline = 98 if mobile else 132
    focus_baseline = 128 if mobile else 166
    bungee = load_font("Bungee-Regular.ttf")
    dm_mono = load_font("DMMono-Regular.ttf")
    title = text_paths(bungee, "AMAN MOHAMMED", title_size, 12, title_baseline)
    role = text_paths(dm_mono, "BUILDER / DEVELOPER", copy_size, 14, role_baseline)
    focus = text_paths(dm_mono, "WEB PRODUCTS / APIS / PRACTICAL AI", copy_size, 14, focus_baseline)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
  <title id="title">Aman Mohammed — builder and developer</title>
  <desc id="desc">Aman Mohammed. Builder and developer focused on web products, APIs, and practical AI.</desc>
  <rect x="0" y="17" width="4" height="{height - 34}" rx="2" fill="{colors['accent']}" />
  <g fill="{colors['title']}">{title}</g>
  <g fill="{colors['copy']}">{role}{focus}</g>
</svg>
'''


def linefont_svg(theme: str) -> str:
    colors = COLORS[theme]
    dm_mono = load_font("DMMono-Regular.ttf")
    linefont = load_font("Linefont-Variable.ttf", {"wdth": 150, "wght": 500})
    label = text_paths(dm_mono, "LINEFONT SPECIMEN", 12, 0, 18)
    values = text_paths(linefont, "0123456789", 36, 166, 47)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="56" viewBox="0 0 900 56" role="img" aria-labelledby="title desc">
  <title id="title">Linefont specimen</title>
  <desc id="desc">A labeled Linefont number specimen from zero to nine.</desc>
  <g fill="{colors['copy']}">{label}</g>
  <g fill="{colors['accent']}">{values}</g>
</svg>
'''


def themed_button(source: Path, theme: str, output: Path) -> None:
    tree = ET.parse(source)
    root = tree.getroot()
    width = root.attrib["width"]
    height = root.attrib["height"]
    title = root.find("{http://www.w3.org/2000/svg}title")
    label = title.text if title is not None else ""
    nested_svg = root.find("{http://www.w3.org/2000/svg}svg")
    path = nested_svg.find("{http://www.w3.org/2000/svg}path") if nested_svg is not None else None
    if nested_svg is None or path is None:
        raise ValueError(f"Expected existing Font Awesome path in {source}")
    icon_path = path.attrib["d"]
    icon_viewbox = nested_svg.attrib["viewBox"]
    icon_width = nested_svg.attrib["width"]
    icon_height = nested_svg.attrib["height"]
    icon_x = nested_svg.attrib["x"]
    icon_y = nested_svg.attrib["y"]
    dm_mono = load_font("DMMono-Regular.ttf")
    rendered_label = text_paths(dm_mono, label, 12, 33, 22.5)
    colors = COLORS[theme]
    button_fill = "#f6f8fa" if theme == "light" else "#21262d"
    border = "#d1d9e0" if theme == "light" else "#3d444d"
    icon_fill = "#57606a" if theme == "light" else "#8b949e"
    return_text = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
  <title id="title">{label}</title>
  <!-- Font Awesome Free icon: CC BY 4.0, Fonticons, Inc. See ../licenses/fontawesome-free-icons-LICENSE.txt. -->
  <rect x=".5" y=".5" width="{float(width) - 1:g}" height="{float(height) - 1:g}" rx="6" fill="{button_fill}" stroke="{border}" />
  <svg x="{icon_x}" y="{icon_y}" width="{icon_width}" height="{icon_height}" viewBox="{icon_viewbox}" aria-hidden="true"><path fill="{icon_fill}" d="{icon_path}" /></svg>
  <g fill="{colors['title']}">{rendered_label}</g>
</svg>
'''
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(return_text)


def main() -> None:
    for theme in ("light", "dark"):
        Path(ROOT / f"profile-wordmark{'-dark' if theme == 'dark' else ''}.svg").write_text(wordmark_svg(theme, mobile=False))
        Path(ROOT / f"profile-wordmark-mobile{'-dark' if theme == 'dark' else ''}.svg").write_text(wordmark_svg(theme, mobile=True))
    Path(ROOT / "profile-linefont-specimen.svg").write_text(linefont_svg("light"))
    Path(ROOT / "profile-linefont-specimen-dark.svg").write_text(linefont_svg("dark"))
    source_dir = ROOT / "contact-buttons"
    for source in source_dir.glob("*.svg"):
        themed_button(source, "light", source)
        themed_button(source, "dark", ROOT / "contact-buttons-dark" / source.name)


if __name__ == "__main__":
    main()
