#!/usr/bin/env python3
"""Generate the local SVG artwork and README for the GitHub profile."""

from __future__ import annotations

from html import escape
from hashlib import sha1
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "fonts"
ICONS = ROOT / "tech-icons"
PROJECT_ART = ROOT / "profile-projects"

THEMES = {
    "light": {
        "card": "#f6f8fa",
        "border": "#6e7781",
        "text": "#1f2328",
        "muted": "#59636e",
        "accent": "#0969da",
    },
    "dark": {
        "card": "#21262d",
        "border": "#8b949e",
        "text": "#e6edf3",
        "muted": "#adbac7",
        "accent": "#58a6ff",
    },
}
FONT_CACHE: dict[tuple[str, tuple[tuple[str, float], ...]], TTFont] = {}
GLYPH_DEFS: dict[str, str] = {}


def font(name: str, axes: dict[str, float] | None = None) -> TTFont:
    key = (name, tuple(sorted((axes or {}).items())))
    if key not in FONT_CACHE:
        loaded = TTFont(FONTS / name)
        if axes:
            loaded = instantiateVariableFont(loaded, axes, inplace=False)
        FONT_CACHE[key] = loaded
    return FONT_CACHE[key]


def measure(typeface: TTFont, text: str) -> int:
    cmap, metrics = typeface.getBestCmap(), typeface["hmtx"].metrics
    return sum(metrics[cmap[ord(char)]][0] for char in text)


def wrap(typeface: TTFont, text: str, size: float, width: float) -> list[str]:
    max_units = width * typeface["head"].unitsPerEm / size
    rows: list[str] = []
    row = ""
    for word in text.split():
        candidate = word if not row else f"{row} {word}"
        if row and measure(typeface, candidate) > max_units:
            rows.append(row)
            row = word
        else:
            row = candidate
    if row:
        rows.append(row)
    return rows


def optimize_path(path_data: str) -> str:
    return re.sub(
        r"(?<![A-Za-z0-9.])[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?(?![A-Za-z0-9.])",
        lambda match: format(float(match.group(0)), ".2f").rstrip("0").rstrip("."),
        path_data,
    )


def glyph_paths(typeface: TTFont, text: str, size: float, x: float, baseline: float, line_step: float | None = None, scale_x: float = 1.0) -> str:
    cmap, metrics, glyphs = typeface.getBestCmap(), typeface["hmtx"].metrics, typeface.getGlyphSet()
    unit_scale = size / typeface["head"].unitsPerEm
    step = line_step if line_step is not None else size * 1.4
    outlines=[]
    for row,line in enumerate(text.split("\n")):
        cursor=0
        y=baseline+row*step
        for char in line:
            name=cmap.get(ord(char))
            if name is None: raise ValueError(f"Missing glyph {char!r}")
            scale=unit_scale*scale_x; gx=x+cursor*scale
            pen=SVGPathPen(glyphs,precision=2)
            glyphs[name].draw(TransformPen(pen,(scale,0,0,-unit_scale,gx,y)))
            d=pen.getCommands()
            if d: outlines.append(f'<path d="{d}"/>')
            cursor+=metrics[name][0]
    return "".join(outlines)


def text_group(
    typeface: TTFont,
    text: str,
    size: float,
    x: float,
    baseline: float,
    color: str,
    width: float | None = None,
    line_step: float | None = None,
) -> str:
    if width is not None:
        text = "\n".join(wrap(typeface, text, size, width))
    paths = glyph_paths(typeface, text, size, x, baseline, line_step)
    return f'<g fill="{color}">{paths}</g>'


def minified_paths(content: str) -> str:
    """Remove layout whitespace between XML nodes without touching SVG path data."""
    return content.strip()


def svg(width: int, height: int, title: str, description: str, content: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">\n'
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>{content}</svg>\n')


VIEWPORTS = {
    "desktop": {"width": 900, "stem": ""},
    "tablet": {"width": 600, "stem": "-tablet"},
    "mobile": {"width": 360, "stem": "-mobile"},
    "narrow": {"width": 288, "stem": "-narrow"},
}


def hero(theme: str, mode: str) -> str:
    color = THEMES[theme]
    specs = {
        "desktop": (900, 260, 82, 18, 24, 104, 176, 218, 248),
        "tablet": (600, 240, 66, 16, 18, 98, 164, 204, 228),
        "mobile": (360, 215, 42, 14, 14, 80, 126, 167, 194),
        "narrow": (288, 205, 34, 12, 12, 70, 114, 156, 182),
    }
    width, height, headline_size, support_size, pad, first_y, second_y, third_y, fourth_y = specs[mode]
    bungee = font("Bungee-Regular.ttf")
    mono = font("DMMono-Regular.ttf")

    first_text = "AI TOOLS"
    first_width = measure(bungee, first_text) * headline_size / bungee["head"].unitsPerEm
    first_x = (width - first_width) / 2
    first_paths = glyph_paths(bungee, first_text, headline_size, first_x, first_y)

    second_text = "OPEN-SOURCE APPS"
    second_natural_width = measure(bungee, second_text) * headline_size / bungee["head"].unitsPerEm
    second_scale_x = min(1.0, (width - pad * 2) / second_natural_width)
    second_width = second_natural_width * second_scale_x
    second_x = (width - second_width) / 2
    second_paths = glyph_paths(bungee, second_text, headline_size, second_x, second_y, scale_x=second_scale_x)

    support1_text = "CHAT · IMAGE REPAIR · ANDROID ICONS"
    support2_text = "TYPESCRIPT · RUST · KOTLIN"

    def support_line(text: str, baseline: float, fill: str, scale: float) -> str:
        natural = measure(mono, text) * support_size / mono["head"].unitsPerEm
        used = natural * scale
        x = (width - used) / 2
        path = glyph_paths(mono, text, support_size, x, baseline, scale_x=scale)
        return f'<g fill="{fill}">{path}</g>'

    max_support_width = width - 2 * pad
    first_scale = min(1.0, max_support_width / (measure(mono, support1_text) * support_size / mono["head"].unitsPerEm))
    second_scale = min(1.0, max_support_width / (measure(mono, support2_text) * support_size / mono["head"].unitsPerEm))
    first_support = support_line(support1_text, third_y, color["muted"], first_scale)
    second_support = support_line(support2_text, fourth_y, color["accent"], second_scale)
    return svg(
        width,
        height,
        "AI TOOLS / OPEN-SOURCE APPS",
        "AI Tools. Open-source apps. Chat, image repair, and Android icons. TypeScript, Rust, and Kotlin.",
        f'<g fill="{color["text"]}">{first_paths}{second_paths}</g>{first_support}{second_support}',
    )


STACK = [
    ("CORE", "JavaScript · TypeScript · MERN · Linux", ("javascript.svg", "typescript.svg")),
    ("BACKEND / RUNTIMES", "Node.js · Express · Hono · Bun · Deno · REST APIs", ("nodejs.svg", "express.svg")),
    ("WEB / PRODUCT", "React · Astro · Next.js · Tailwind · HTML / CSS · Vite", ("react.svg", "astro.svg", "nextjs.svg")),
    ("MOBILE / DATA", "React Native · Expo · MongoDB · SQL · Recharts", ("react.svg", "mongodb.svg")),
    ("TOOLS / EXPLORING", "Figma · Git / GitHub · Cloudflare · Go · Rust · AI agents · IoT", ()),
]


def icon_data(filename: str) -> tuple[str, str]:
    root = ET.parse(ICONS / filename).getroot()
    path = root.find("{http://www.w3.org/2000/svg}path")
    if path is None:
        raise ValueError(f"No Font Awesome path in {filename}")
    return root.attrib["viewBox"], compact_svg_path(path.attrib["d"])


def compact_path(path_data: str) -> str:
    return re.sub(
        r"(?<![A-Za-z0-9.])[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?(?![A-Za-z0-9.])",
        lambda number: format(float(number.group(0)), ".2f").rstrip("0").rstrip("."),
        path_data,
    )


def compact_svg_path(data: str) -> str:
    return re.sub(r"\s+", " ", data.strip())


def stack_grid(theme: str, mode: str) -> str:
    color = THEMES[theme]
    specs = {
        "desktop": (900, 340, 3, 8, 12, 16, 16, 16),
        "tablet": (600, 450, 2, 8, 12, 15, 15, 16),
        "mobile": (360, 600, 1, 8, 8, 14, 14, 14),
        "narrow": (288, 660, 1, 8, 8, 12, 12, 12),
    }
    width, height, columns, margin, gap, heading_size, item_size, icon_size = specs[mode]
    rows = (len(STACK) + columns - 1) // columns
    card_width = (width - 2 * margin - (columns - 1) * gap) / columns
    card_height = (height - 2 * margin - (rows - 1) * gap) / rows
    parts: list[str] = []
    mono = font("DMMono-Regular.ttf")

    for index, (label, tools, icons) in enumerate(STACK):
        row, column = divmod(index, columns)
        x = margin + column * (card_width + gap)
        y = margin + row * (card_height + gap)
        parts.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{card_width:.2f}" height="{card_height:.2f}" '
            f'rx="8" fill="{color["card"]}" stroke="{color["border"]}" />'
        )
        text_x = x + (12 if mode in ("mobile", "narrow") else 14)
        label_baseline = y + (23 if mode == "narrow" else 27)
        copy_baseline = y + (42 if mode == "narrow" else 46)
        parts.append(text_group(mono, label, heading_size, text_x, label_baseline, color["accent"], card_width - 26))
        copy_rows = wrap(mono, tools, item_size, card_width - 26)
        icon_y = y + card_height - icon_size - 10
        max_text_bottom = icon_y - 7
        available_copy_height = max_text_bottom - copy_baseline
        max_rows = max(1, int(available_copy_height // (item_size * 1.28)) + 1)
        if len(copy_rows) > max_rows:
            raise ValueError(f"Stack card overflows ({mode}): {label} wraps to {len(copy_rows)} rows; {max_rows} fit")
        parts.append(
            text_group(
                mono,
                "\n".join(copy_rows),
                item_size,
                text_x,
                copy_baseline,
                color["text"],
                line_step=item_size * 1.28,
            )
        )
        icon_x = text_x
        icon_ids: dict[str, tuple[str, str]] = {}
        for filename in icons:
            view_box, path = icon_data(filename)
            icon_id = "icon-" + filename.removesuffix(".svg")
            icon_ids[icon_id] = (view_box, path)
            parts.append(
                f'<svg x="{icon_x:.2f}" y="{icon_y:.2f}" width="{icon_size}" height="{icon_size}" '
                f'viewBox="{view_box}" aria-hidden="true"><path fill="{color["muted"]}" d="{path}"/></svg>'
            )
            icon_x += icon_size + 8

    full_alt = (
        "STACK. CORE: JavaScript · TypeScript · MERN · Linux. "
        "BACKEND / RUNTIMES: Node.js · Express · Hono · Bun · Deno · REST APIs. "
        "WEB / PRODUCT: React · Astro · Next.js · Tailwind · HTML / CSS · Vite. "
        "MOBILE / DATA: React Native · Expo · MongoDB · SQL · Recharts. "
        "TOOLS / EXPLORING: Figma · Git / GitHub · Cloudflare · Go · Rust · AI agents · IoT."
    )
    return svg(width, height, "Stack", full_alt, "\n".join(parts))


PROJECTS = [
    {
        "slug": "aihat",
        "title": "AI HAT",
        "status": "BETA",
        "copy": "Cross-platform AI chat with services or local models, voice, images, web search, files, and tools.",
        "href": "https://github.com/aman-mohammed-max/aihat",
        "alt": "AI Hat, beta: cross-platform AI chat with services or local models, voice, images, web search, files, and tools.",
    },
    {
        "slug": "aihat-cli",
        "title": "AI HAT CLI",
        "status": "TERMINAL",
        "copy": "Bring your own AI model and chat in a full-screen terminal app.",
        "href": "https://github.com/aman-mohammed-max/aihat-cli",
        "alt": "AI Hat CLI: chat with your AI models in a full-screen terminal app.",
    },
    {
        "slug": "image-fixer",
        "title": "IMAGE FIXER",
        "status": "IMAGE REPAIR",
        "copy": "Select an area with a brush or polygon. AI repairs it; source pixels outside the mask stay unchanged.",
        "href": "https://github.com/aman-mohammed-max/imagefly",
        "alt": "Image Fixer: select an image area with a brush or polygon and repair it with AI while preserving source pixels outside the mask.",
    },
    {
        "slug": "unicon",
        "title": "UNICON",
        "status": "EARLY ALPHA",
        "copy": "Create, refine, export, and back up custom Android app icon packs.",
        "href": "https://github.com/aman-mohammed-max/unicon",
        "alt": "Unicon, early alpha: create, refine, export, and back up custom Android app icon packs.",
    },
]


def project_card(theme: str, mode: str, index: int) -> str:
    color = THEMES[theme]
    project = PROJECTS[index]
    specs = {
        "desktop": (438, 202, 16, 12, 16, 16, 30, 56, 84),
        "tablet": (292, 210, 15, 12, 14, 14, 28, 52, 80),
        "mobile": (344, 204, 14, 12, 12, 12, 27, 50, 76),
        "narrow": (272, 226, 12, 12, 10, 10, 24, 46, 70),
    }
    width, height, copy_size, status_size, pad, line_step, title_y, status_y, copy_y = specs[mode]
    mono = font("DMMono-Regular.ttf")
    parts = [
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="8" '
        f'fill="{color["card"]}" stroke="{color["border"]}"/>'
    ]
    parts.append(text_group(mono, project["title"], copy_size, pad, title_y, color["text"], width - pad * 2))
    parts.append(text_group(mono, project["status"], status_size, pad, status_y, color["accent"], width - pad * 2))
    copy_rows = wrap(mono, project["copy"], copy_size, width - pad * 2)
    max_copy_y = height - 12
    last_copy_baseline = copy_y + (len(copy_rows) - 1) * line_step
    if last_copy_baseline > max_copy_y:
        raise ValueError(f"Project card overflows ({mode}): {project['slug']} needs {len(copy_rows)} lines")
    parts.append(
        text_group(
            mono,
            "\n".join(copy_rows),
            copy_size,
            pad,
            copy_y,
            color["muted"],
            line_step=line_step,
        )
    )
    return svg(width, height, project["title"], project["alt"], "\n".join(parts))


def heading(theme: str, label: str, mode: str) -> str:
    color = THEMES[theme]
    specs = {
        "desktop": (900, 40, 18),
        "tablet": (600, 36, 16),
        "mobile": (360, 32, 14),
        "narrow": (288, 30, 12),
    }
    width, height, size = specs[mode]
    return svg(width, height, label, label, text_group(font("DMMono-Regular.ttf"), label, size, 2, size + 9, color["text"]))


def closing(theme: str, mode: str) -> str:
    color = THEMES[theme]
    specs = {
        "desktop": (900, 48, 16),
        "tablet": (600, 44, 14),
        "mobile": (360, 44, 12),
        "narrow": (288, 48, 12),
    }
    width, height, size = specs[mode]
    copy = "OPEN TO COLLABORATING ON AI, APPS, AND OPEN-SOURCE TOOLS."
    mono=font("DMMono-Regular.ttf")
    natural=measure(mono,copy)*size/mono["head"].unitsPerEm
    fit=min(1.0,(width-8)/natural)
    path=glyph_paths(mono,copy,size,4,(height+size)/2,scale_x=fit)
    artwork=f'<g fill="{color["muted"]}">{path}</g>'
    return svg(width,height,copy,copy,artwork)


def build_art(theme: str, mode: str) -> str:
    color = THEMES[theme]
    specs = {
        "desktop": (900, 64, 40),
        "tablet": (600, 52, 32),
        "mobile": (360, 48, 24),
        "narrow": (288, 44, 20),
    }
    width, height, size = specs[mode]
    linefont = font("Linefont-Variable.ttf", {"wdth": 150, "wght": 500})
    word = "BUILD"
    word_width = measure(linefont, word) * size / linefont["head"].unitsPerEm
    x = (width - word_width) / 2
    art = glyph_paths(linefont, word, size, x, height - 8)
    return svg(width, height, "BUILD", "Decorative Linefont lettering spelling BUILD.", f'<g fill="{color["accent"]}">{art}</g>')


def button_svg(source: Path, theme: str) -> str:
    color = THEMES[theme]
    root = ET.parse(source).getroot()
    width, height = int(root.attrib["width"]), int(root.attrib["height"])
    title = root.find("{http://www.w3.org/2000/svg}title")
    label = title.text if title is not None and title.text else source.stem.title()
    icon_svg = root.find("{http://www.w3.org/2000/svg}svg")
    icon = icon_svg.find("{http://www.w3.org/2000/svg}path") if icon_svg is not None else None
    if icon_svg is None or icon is None:
        raise ValueError(f"Missing existing Font Awesome icon path: {source}")
    label = title.text if title is not None and title.text else source.stem.title()
    icon_view_box = icon_svg.attrib["viewBox"]
    icon_path_data = compact_path(icon.attrib["d"])
    return button_from_parts(source.name, width, height, label, icon_view_box, icon_path_data, color)


def button_from_parts(name: str, width: int, height: int, label: str, icon_view_box: str, icon_path_data: str, color: dict[str, str]) -> str:
    mono = font("DMMono-Regular.ttf")
    label_art = text_group(mono, label, 12, 33, 22.5, color["text"])
    icon_art = (
        f'<svg x="11" y="9" width="16" height="16" viewBox="{icon_view_box}" aria-hidden="true">'
        f'<path fill="{color["muted"]}" d="{icon_path_data}"/></svg>'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">\n'
        f'  <title id="title">{escape(label)}</title>\n'
        '  <!-- Font Awesome Free icon: CC BY 4.0, Fonticons, Inc. See ../licenses/fontawesome-free-icons-LICENSE.txt. -->\n'
        f'  <rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="6" '
        f'fill="{color["card"]}" stroke="{color["border"]}"/>{icon_art}{label_art}\n'
        "</svg>\n"
    )


def filename(prefix: str, mode: str, theme: str, extension: str = ".svg") -> str:
    stem = VIEWPORTS[mode]["stem"]
    suffix = "-dark" if theme == "dark" else ""
    return f"{prefix}{stem}{suffix}{extension}"


def render_assets() -> None:
    PROJECT_ART.mkdir(exist_ok=True)
    # Project-card sizing uses the same breakpoint names as all other assets.
    for theme in THEMES:
        for mode, config in VIEWPORTS.items():
            stem = config["stem"]
            suffix = "-dark" if theme == "dark" else ""
            (ROOT / f"profile-hero{stem}{suffix}.svg").write_text(hero(theme, mode))
            (ROOT / f"profile-stack{stem}{suffix}.svg").write_text(stack_grid(theme, mode))
            (ROOT / f"profile-stack-heading{stem}{suffix}.svg").write_text(heading(theme, "STACK", mode))
            (ROOT / f"profile-builds-heading{stem}{suffix}.svg").write_text(heading(theme, "SELECTED BUILDS", mode))
            (ROOT / f"profile-contact-heading{stem}{suffix}.svg").write_text(heading(theme, "CONTACT", mode))
            (ROOT / f"profile-closing{stem}{suffix}.svg").write_text(closing(theme, mode))
            (ROOT / f"profile-build{stem}{suffix}.svg").write_text(build_art(theme, mode))
            for index, project in enumerate(PROJECTS):
                (PROJECT_ART / filename(project["slug"], mode, theme)).write_text(project_card(theme, mode, index))

    # The current tracked contact SVGs are the baseline icon sources. Keep their
    # geometry, and regenerate their light/dark palette and DM Mono labels.
    for source in sorted((ROOT / "contact-buttons").glob("*.svg")):
        original = ET.parse(source).getroot()
        title = original.find("{http://www.w3.org/2000/svg}title")
        icon_svg = original.find("{http://www.w3.org/2000/svg}svg")
        icon = icon_svg.find("{http://www.w3.org/2000/svg}path") if icon_svg is not None else None
        if icon_svg is None or icon is None:
            raise ValueError(f"Missing baseline icon path: {source}")
        label = title.text if title is not None and title.text else source.stem.title()
        width, height = int(original.attrib["width"]), int(original.attrib["height"])
        view_box, path_data = icon_svg.attrib["viewBox"], compact_path(icon.attrib["d"])
        source.write_text(button_from_parts(source.name, width, height, label, view_box, path_data, THEMES["light"]))
        (ROOT / "contact-buttons-dark" / source.name).write_text(
            button_from_parts(source.name, width, height, label, view_box, path_data, THEMES["dark"])
        )

    # Clean up obsolete generated artwork from the previous typography concept.
    for pattern in ("profile-wordmark*.svg", "profile-linefont-specimen*.svg"):
        for obsolete in ROOT.glob(pattern):
            obsolete.unlink()




def responsive_picture(prefix: str, alt: str, asset_dir: str = ".", width: bool = True) -> str:
    def path(mode: str, theme: str) -> str:
        asset = filename(prefix, mode, theme)
        return f"./{asset_dir}/{asset}" if asset_dir != "." else f"./{asset}"

    sources: list[str] = []
    for mode, media in (
        ("narrow", "(max-width: 360px)"),
        ("mobile", "(min-width: 361px) and (max-width: 480px)"),
        ("tablet", "(min-width: 481px) and (max-width: 640px)"),
    ):
        sources.append(f'  <source media="(prefers-color-scheme: dark) and {media}" srcset="{path(mode, "dark")}" />')
        sources.append(f'  <source media="(prefers-color-scheme: light) and {media}" srcset="{path(mode, "light")}" />')
    sources.append('  <source media="(prefers-color-scheme: dark) and (min-width: 641px)" srcset="' + path("desktop", "dark") + '" />')
    sources.append('  <source media="(prefers-color-scheme: light) and (min-width: 641px)" srcset="' + path("desktop", "light") + '" />')
    width_attribute = ' width="100%"' if width else ""
    sources.append(f'  <img src="{path("desktop", "light")}" alt="{escape(alt, quote=True)}"{width_attribute} />')
    return "<picture>\n" + "\n".join(sources) + "\n</picture>"


def button_link(label: str, href: str) -> str:
    filename = f"{label.lower()}.svg"
    image = (
        f'<picture><source media="(prefers-color-scheme: dark)" '
        f'srcset="./contact-buttons-dark/{filename}" />'
        f'<img src="./contact-buttons/{filename}" alt="{label}" /></picture>'
    )
    return f'<a href="{href}">{image}</a>'


def readme() -> str:
    parts = ['<img src="./profile-banner.svg" alt="Illustrated developer workspace" width="100%" />']
    parts.append(responsive_picture("profile-hero", "AI Tools. Open-source apps. Chat, image repair, and Android icons. TypeScript, Rust, and Kotlin."))
    parts.append("<h2 align=\"center\">" + responsive_picture("profile-stack-heading", "STACK", width=False) + "</h2>")
    parts.append(responsive_picture(
        "profile-stack",
        "STACK. CORE: JavaScript · TypeScript · MERN · Linux. BACKEND / RUNTIMES: Node.js · Express · Hono · Bun · Deno · REST APIs. WEB / PRODUCT: React · Astro · Next.js · Tailwind · HTML / CSS · Vite. MOBILE / DATA: React Native · Expo · MongoDB · SQL · Recharts. TOOLS / EXPLORING: Figma · Git / GitHub · Cloudflare · Go · Rust · AI agents · IoT.",
    ))
    parts.append("<h2 align=\"center\">" + responsive_picture("profile-builds-heading", "SELECTED BUILDS", width=False) + "</h2>")
    cards = []
    for project in PROJECTS:
        cards.append(
            f'<p><a href="{project["href"]}">\n'
            f'{responsive_picture(project["slug"], project["alt"], "profile-projects", width=False)}\n'
            "</a></p>"
        )
    parts.append("\n".join(cards))
    parts.append("<h2 align=\"center\">" + responsive_picture("profile-contact-heading", "CONTACT", width=False) + "</h2>")
    contacts = (
        ("Portfolio", "https://amanm.space"),
        ("Email", "mailto:connect@amanm.space"),
        ("LinkedIn", "https://linkedin.com/in/aman-mohammed-b4001822b"),
        ("Instagram", "https://www.instagram.com/aman._._mohammed/"),
        ("Telegram", "https://t.me/aman_mohammed"),
    )
    parts.append("<p>\n" + "\n".join(f"  {button_link(label, href)}" for label, href in contacts) + "\n</p>")
    parts.append(responsive_picture("profile-closing", "OPEN TO COLLABORATING ON AI, APPS, AND OPEN-SOURCE TOOLS."))
    parts.append(responsive_picture("profile-build", "Decorative Linefont lettering spelling BUILD."))
    return "\n\n".join(parts) + "\n"


def generate() -> None:
    PROJECT_ART.mkdir(exist_ok=True)
    render_assets()
    (ROOT / "README.md").write_text(readme())


if __name__ == "__main__":
    generate()
