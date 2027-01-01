#!/usr/bin/env python3
"""Generate transparent typography artwork for the GitHub profile README."""

from __future__ import annotations

from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = ROOT / "fonts"

THEMES = {
    "light": {"text": "#1f2328", "muted": "#59636e", "accent": "#0969da"},
    "dark": {"text": "#e6edf3", "muted": "#adbac7", "accent": "#58a6ff"},
}
VIEWPORTS = {
    "desktop": {"width": 900, "stem": ""},
    "tablet": {"width": 600, "stem": "-tablet"},
    "mobile": {"width": 360, "stem": "-mobile"},
    "narrow": {"width": 288, "stem": "-narrow"},
}
FONT_CACHE: dict[str, TTFont] = {}

HERO_LINES = ("ALWAYS CURIOUS", "HERE TO BUILD")
HERO_SUPPORT = "TYPESCRIPT / REST APIs"
ABOUT = (
    "I like learning how things work, then using that understanding to make something useful. "
    "I start with questions, small experiments, and everyday friction. "
    "This is my personal lab for building, learning, and sharing what I find."
)
CONTACTS = (
    ("Portfolio", "https://amanm.space", 103, "#0969da", "#58a6ff"),
    ("Email", "mailto:connect@amanm.space", 82, "#8250df", "#bc8cff"),
    ("LinkedIn", "https://linkedin.com/in/aman-mohammed-b4001822b", 97, "#0a66c2", "#58a6ff"),
    ("Instagram", "https://www.instagram.com/aman._._mohammed/", 105, "#c13584", "#ff7eb6"),
    ("Telegram", "https://t.me/aman_mohammed", 98, "#0088cc", "#58c7fa"),
)


def font(name: str) -> TTFont:
    if name not in FONT_CACHE:
        FONT_CACHE[name] = TTFont(FONT_DIR / name)
    return FONT_CACHE[name]


def measure(typeface: TTFont, text: str) -> int:
    cmap, metrics = typeface.getBestCmap(), typeface["hmtx"].metrics
    return sum(metrics[cmap[ord(char)]][0] for char in text)


def wrap(typeface: TTFont, text: str, size: float, width: float) -> list[str]:
    limit = width * typeface["head"].unitsPerEm / size
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = word if not current else f"{current} {word}"
        if current and measure(typeface, candidate) > limit:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def glyph_paths(
    typeface: TTFont,
    text: str,
    size: float,
    x: float,
    baseline: float,
    line_step: float | None = None,
    scale_x: float = 1.0,
) -> str:
    cmap, metrics, glyphs = typeface.getBestCmap(), typeface["hmtx"].metrics, typeface.getGlyphSet()
    unit_scale = size / typeface["head"].unitsPerEm
    step = line_step if line_step is not None else size * 1.4
    paths: list[str] = []
    for row, line in enumerate(text.split("\n")):
        cursor = 0
        y = baseline + row * step
        for char in line:
            name = cmap.get(ord(char))
            if name is None:
                raise ValueError(f"Missing glyph {char!r} in {typeface['name'].getDebugName(1)}")
            scale = unit_scale * scale_x
            pen = SVGPathPen(glyphs, precision=2)
            glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -unit_scale, x + cursor * scale, y)))
            path = pen.getCommands()
            if path:
                paths.append(f'<path d="{path}"/>')
            cursor += metrics[name][0]
    return "".join(paths)


def centered_text(typeface: TTFont, text: str, size: float, center_x: float, baseline: float,
                  color: str, width: float, line_step: float) -> str:
    rows = wrap(typeface, text, size, width)
    paths = []
    for index, row in enumerate(rows):
        row_width = measure(typeface, row) * size / typeface["head"].unitsPerEm
        paths.append(glyph_paths(typeface, row, size, center_x - row_width / 2,
                                 baseline + index * line_step))
    return f'<g fill="{color}">{"".join(paths)}</g>'


def svg(width: int, height: int, title: str, description: str, content: str) -> str:
    # No background, border, card, or panel geometry; GitHub's theme shows through.
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">'
        f'<title id="title">{escape(title)}</title>'
        f'<desc id="desc">{escape(description)}</desc>{content}</svg>\n'
    )


def hero(theme: str, mode: str) -> str:
    colors = THEMES[theme]
    specs = {
        "desktop": (900, 272, 76, 18, 20, (94, 174), 228),
        "tablet": (600, 258, 52, 16, 18, (85, 160), 218),
        "mobile": (360, 232, 37, 14, 12, (72, 137), 198),
        "narrow": (288, 248, 30, 12, 10, (54, 99, 144), 222),
    }
    width, height, headline_size, support_size, pad, title_baselines, support_y = specs[mode]
    bungee, mono = font("Bungee-Regular.ttf"), font("DMMono-Regular.ttf")
    title_paths = []
    for line, baseline in zip(HERO_LINES, title_baselines):
        natural_width = measure(bungee, line) * headline_size / bungee["head"].unitsPerEm
        scale_x = min(1.0, (width - 2 * pad) / natural_width)
        title_x = (width - natural_width * scale_x) / 2
        title_paths.append(glyph_paths(bungee, line, headline_size, title_x, baseline, scale_x=scale_x))

    support_width = measure(mono, HERO_SUPPORT) * support_size / mono["head"].unitsPerEm
    support_scale = min(1.0, (width - 2 * pad) / support_width)
    support_x = (width - support_width * support_scale) / 2
    support_paths = glyph_paths(mono, HERO_SUPPORT, support_size, support_x, support_y, scale_x=support_scale)
    content = f'<g fill="{colors["text"]}">{"".join(title_paths)}</g><g fill="{colors["accent"]}">{support_paths}</g>'
    return svg(width, height, "Always curious. Here to build.",
               "Always curious. Here to build. TypeScript and REST APIs.", content)


def about(theme: str, mode: str) -> str:
    colors = THEMES[theme]
    specs = {
        "desktop": (900, 180, 18, 748, 28),
        "tablet": (600, 190, 16, 492, 25),
        "mobile": (360, 230, 14, 308, 23),
        "narrow": (288, 260, 13, 244, 22),
    }
    width, height, size, text_width, line_step = specs[mode]
    mono = font("DMMono-Regular.ttf")
    rows = wrap(mono, ABOUT, size, text_width)
    block_height = (len(rows) - 1) * line_step + size
    first_baseline = (height - block_height) / 2 + size
    copy = centered_text(mono, ABOUT, size, width / 2, first_baseline,
                         colors["muted"], text_width, line_step)
    final_line = rows[-1]
    final_line_width = measure(mono, final_line) * size / mono["head"].unitsPerEm
    cursor_width = max(5, round(size * 0.36))
    cursor_height = max(9, round(size * 0.8))
    cursor_x = width / 2 + final_line_width / 2 + max(4, round(size * 0.3))
    cursor_y = first_baseline + (len(rows) - 1) * line_step - cursor_height + max(1, round(size * 0.08))
    cursor = (
        f'<rect class="terminal-cursor" x="{cursor_x:.2f}" y="{cursor_y:.2f}" '
        f'width="{cursor_width}" height="{cursor_height}" fill="{colors["muted"]}"/>'
    )
    motion = (
        '<style>@keyframes terminal-cursor-blink{50%{opacity:0}}'
        '.terminal-cursor{animation:terminal-cursor-blink 1s steps(1,end) infinite}'
        '@media(prefers-reduced-motion:reduce){.terminal-cursor{animation:none;opacity:1}}'
        '</style>'
    )
    description = f"{ABOUT} A blinking terminal cursor follows the final period."
    return svg(width, height, "A note", description, f"{motion}{copy}{cursor}")


def contact_icon(label: str) -> tuple[str, str]:
    source = ROOT / "contact-buttons" / f"{label.lower()}.svg"
    root = ET.parse(source).getroot()
    icon_svg = root.find("{http://www.w3.org/2000/svg}svg")
    icon = icon_svg.find("{http://www.w3.org/2000/svg}path") if icon_svg is not None else None
    if icon_svg is None or icon is None:
        raise ValueError(f"Missing committed Font Awesome icon for {label}")
    return icon_svg.attrib["viewBox"], icon.attrib["d"]


def contact_button(label: str, width: int, icon_viewbox: str, icon_path: str,
                   theme: str, brand_color: str) -> str:
    colors = THEMES[theme]
    mono = font("DMMono-Regular.ttf")
    icon = (
        f'<svg x="11" y="9" width="16" height="16" viewBox="{icon_viewbox}" aria-hidden="true">'
        f'<path fill="{brand_color}" d="{icon_path}"/></svg>'
    )
    label_paths = glyph_paths(mono, label, 12, 33, 22.5)
    text = f'<g fill="{colors["text"]}">{label_paths}</g>'
    attribution = '<!-- Font Awesome Free icon: CC BY 4.0, Fonticons, Inc. See ../licenses/fontawesome-free-icons-LICENSE.txt. -->'
    return svg(width, 34, label, f"Link to {label}.", attribution + icon + text)


def picture(prefix: str, alt: str, width: str | None = "100%") -> str:
    def asset(mode: str, theme: str) -> str:
        return f"./{prefix}{VIEWPORTS[mode]['stem']}{'-dark' if theme == 'dark' else ''}.svg"

    sources = []
    breakpoints = (
        ("narrow", "(max-width: 360px)"),
        ("mobile", "(min-width: 361px) and (max-width: 480px)"),
        ("tablet", "(min-width: 481px) and (max-width: 640px)"),
    )
    for theme in ("dark", "light"):
        for mode, viewport in breakpoints:
            media = f"(prefers-color-scheme: {theme}) and {viewport}"
            sources.append(f'<source media="{media}" srcset="{asset(mode, theme)}"/>')
        media = f"(prefers-color-scheme: {theme}) and (min-width: 641px)"
        sources.append(f'<source media="{media}" srcset="{asset("desktop", theme)}"/>')
    width_attr = f' width="{width}"' if width else ""
    sources.append(f'<img src="{asset("desktop", "light")}" alt="{escape(alt, quote=True)}"{width_attr}/>')
    return "<picture>\n" + "\n".join(sources) + "\n</picture>"


def button_link(label: str, href: str) -> str:
    image = (
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="./contact-buttons-dark/{label.lower()}.svg"/>'
        f'<img src="./contact-buttons/{label.lower()}.svg" alt="{label}"/></picture>'
    )
    return f'<a href="{href}">{image}</a>'


def build_readme() -> str:
    parts = ['<p align="center"><img src="./profile-banner.svg" alt="Illustrated developer workspace" width="100%"/></p>']
    parts.append(picture("profile-hero-static", "Always curious. Here to build. TypeScript and REST APIs."))
    parts.append(picture("profile-about-cursor", ABOUT))
    links = [button_link(label, href) for label, href, _, _, _ in CONTACTS]
    parts.append('<p align="center">' + "\n".join(links) + "</p>")
    return "\n\n".join(parts) + "\n"


def render() -> None:
    for theme in THEMES:
        for mode in VIEWPORTS:
            stem = VIEWPORTS[mode]["stem"]
            suffix = "-dark" if theme == "dark" else ""
            (ROOT / f"profile-hero-static{stem}{suffix}.svg").write_text(hero(theme, mode))
            (ROOT / f"profile-about-cursor{stem}{suffix}.svg").write_text(about(theme, mode))

    for label, _href, width, light_brand, dark_brand in CONTACTS:
        icon_viewbox, icon_path = contact_icon(label)
        for theme, directory, brand_color in (
            ("light", "contact-buttons", light_brand),
            ("dark", "contact-buttons-dark", dark_brand),
        ):
            (ROOT / directory / f"{label.lower()}.svg").write_text(
                contact_button(label, width, icon_viewbox, icon_path, theme, brand_color)
            )

    obsolete = (
        "profile-stack*.svg", "profile-contact-heading*.svg", "profile-closing*.svg",
        "profile-build*.svg", "profile-wordmark*.svg", "profile-linefont-specimen*.svg",
        "profile-approach*.svg",
        "profile-hero.svg", "profile-hero-dark.svg", "profile-hero-tablet.svg",
        "profile-hero-tablet-dark.svg", "profile-hero-mobile.svg", "profile-hero-mobile-dark.svg",
        "profile-hero-narrow.svg", "profile-hero-narrow-dark.svg",
        "profile-about.svg", "profile-about-dark.svg", "profile-about-tablet.svg",
        "profile-about-tablet-dark.svg", "profile-about-mobile.svg", "profile-about-mobile-dark.svg",
        "profile-about-narrow.svg", "profile-about-narrow-dark.svg",
    )
    for pattern in obsolete:
        for old in ROOT.glob(pattern):
            old.unlink()
    (ROOT / "README.md").write_text(build_readme())


if __name__ == "__main__":
    render()
