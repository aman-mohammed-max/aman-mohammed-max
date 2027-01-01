# GitHub profile README art direction

## User constraints

- Preserve the existing illustrated workspace banner, its placement, `profile-banner.svg`, `my.png`, and `my-optimized.png` byte-for-byte unchanged.
- Do not show Aman’s name again in README content or newly generated art. It is already in GitHub’s profile chrome and is already painted into the preserved banner.
- Bungee is only for the two large hero lines. DM Mono is for all other visible text: support copy, labels, tool names, project cards, button labels, and footer copy.
- Use existing local Font Awesome Free icon paths. No Kit, CSS, `<i>` elements, Shields, remote icon/font fetches, JavaScript, new Base64, or animation.
- Keep real `<a href>` anchors for contact and project cards, with exact targets below.
- Footer Linefont artwork spells `BUILD` only. No digits, statistic, chart, caption, or “specimen” word.
- Use a restrained GitHub light/dark palette, compact rounded controls, no gradients/shadows/large panels.
- EGM review first; after implementation and push, inspect the public GitHub profile in browser.

## Verified project sources

Read public READMEs:

- `aihat` — beta cross-platform AI chat with API providers or local models, voice, images, web search, skills/tools: `https://github.com/aman-mohammed-max/aihat`.
- `aihat-cli` — terminal chat with OpenAI-compatible services/providers, prompts, skills, and chats shared with AI Hat: `https://github.com/aman-mohammed-max/aihat-cli`.
- `imagefly` — Image Fixer; brush/polygon selection, AI repair, compositing preserves source pixels outside the selection: `https://github.com/aman-mohammed-max/imagefly`.
- `unicon` — early-alpha Android AI icon-pack studio to design, generate, refine, export, and back up packs: `https://github.com/aman-mohammed-max/unicon`.

Portfolio research source: `https://amanm.space/`. Its stack content includes JavaScript, TypeScript, MERN, Linux, Node.js, Express, Hono, Bun, Deno, Astro, Next.js, React Native, Expo, MongoDB, REST APIs, Tailwind, SQL, Recharts, Figma, Git/GitHub, Cloudflare, Go, Rust, AI/AI agents, and IoT. Show a grouped selection rather than self-rated percentage scores. No unsupported usage, outcome, or production claims.

## Exact visible copy

### Hero (all in one image)

- Bungee line 1: `AI TOOLS`
- Bungee line 2: `OPEN-SOURCE APPS`
- DM Mono line 1: `CHAT · IMAGE REPAIR · ANDROID ICONS`
- DM Mono line 2: `TYPESCRIPT · RUST · KOTLIN`
- Alt: `AI Tools. Open-source apps. Chat, image repair, and Android icons. TypeScript, Rust, and Kotlin.`

### Stack

- DM Mono heading: `STACK`
- Tool group labels and exact contents:

| Heading | Exact tools |
| --- | --- |
| CORE | `JavaScript · TypeScript · MERN · Linux` |
| BACKEND / RUNTIMES | `Node.js · Express · Hono · Bun · Deno · REST APIs` |
| WEB / PRODUCT | `React · Astro · Next.js · Tailwind · HTML / CSS · Vite` |
| MOBILE / DATA | `React Native · Expo · MongoDB · SQL · Recharts` |
| TOOLS / EXPLORING | `Figma · Git / GitHub · Cloudflare · Go · Rust · AI agents · IoT` |

- Stack alt contains the heading and all categories/items exactly as listed above.
- Do not show percentages, skill ratings, rankings, or imply equal production experience.

### Selected builds

- DM Mono heading: `SELECTED BUILDS`
- Exact content, statuses, and anchors:

| Card | Status | DM Mono description | Anchor | Alt |
| --- | --- | --- | --- | --- |
| AI HAT | `BETA` | `Cross-platform AI chat with services or local models, voice, images, web search, files, and tools.` | `https://github.com/aman-mohammed-max/aihat` | `AI Hat, beta: cross-platform AI chat with services or local models, voice, images, web search, files, and tools.` |
| AI HAT CLI | `TERMINAL` | `Bring your own AI model and chat in a full-screen terminal app.` | `https://github.com/aman-mohammed-max/aihat-cli` | `AI Hat CLI: chat with your AI models in a full-screen terminal app.` |
| IMAGE FIXER | `IMAGE REPAIR` | `Select an area with a brush or polygon. AI repairs it; source pixels outside the mask stay unchanged.` | `https://github.com/aman-mohammed-max/imagefly` | `Image Fixer: select an image area with a brush or polygon and repair it with AI while preserving source pixels outside the mask.` |
| UNICON | `EARLY ALPHA` | `Create, refine, export, and back up custom Android app icon packs.` | `https://github.com/aman-mohammed-max/unicon` | `Unicon, early alpha: create, refine, export, and back up custom Android app icon packs.` |

Each full project card is one real anchor. Project screenshots/logos are excluded; use DM Mono path artwork only.

### Contact and footer

DM Mono heading: `CONTACT`.

| Button | Existing Font Awesome icon/path | Intrinsic size | Exact target | Alt/accessibility name |
| --- | --- | --- | --- | --- |
| Portfolio | `contact-buttons/portfolio.svg` icon | 103×34 | `https://amanm.space` | `Portfolio` |
| Email | `contact-buttons/email.svg` icon | 82×34 | `mailto:connect@amanm.space` | `Email` |
| LinkedIn | `contact-buttons/linkedin.svg` icon | 97×34 | `https://linkedin.com/in/aman-mohammed-b4001822b` | `LinkedIn` |
| Instagram | `contact-buttons/instagram.svg` icon | 105×34 | `https://www.instagram.com/aman._._mohammed/` | `Instagram` |
| Telegram | `contact-buttons/telegram.svg` icon | 98×34 | `https://t.me/aman_mohammed` | `Telegram` |

Contact buttons use DM Mono label paths, retain existing icon path geometry, 6px radius, and current dimensions; only palette and label typography change. Existing dark counterpart directory is `contact-buttons-dark/`. Mobile buttons wrap naturally, stay 34px tall, and keep intrinsic width.

Closing line (DM Mono): `OPEN TO COLLABORATING ON AI, APPS, AND OPEN-SOURCE TOOLS.`

Footer artwork: Linefont variable glyphs spell `BUILD`, axes `wdth=150`, `wght=500`; no extra visible text, caption, number, or data framing. Alt: `Decorative Linefont lettering spelling BUILD.`

## Asset matrix and exact layout

Use GitHub-supported `<picture>` media sources in this order: dark narrow, light narrow, dark mobile, light mobile, dark tablet, light tablet, dark desktop, light-desktop `<img>` fallback. Breakpoints are CSS viewport widths: `<=360`, `361–480`, `481–640`, `>=641`.

| Component | Desktop size / files | Tablet size / files | Mobile size / files | Narrow size / files |
| --- | --- | --- | --- | --- |
| Hero | 900×260, `hero-desktop.svg`, `hero-desktop-dark.svg` | 600×240, `hero-tablet.svg`, `hero-tablet-dark.svg` | 360×215, `hero-mobile.svg`, `hero-mobile-dark.svg` | 288×205, `hero-narrow.svg`, `hero-narrow-dark.svg` |
| Stack heading | 900×40, `stack-heading.svg`, `stack-heading-dark.svg` | 600×36, `stack-heading-tablet.svg`, `stack-heading-tablet-dark.svg` | 360×32, `stack-heading-mobile.svg`, `stack-heading-mobile-dark.svg` | 288×30, `stack-heading-narrow.svg`, `stack-heading-narrow-dark.svg` |
| Stack grid | 900×340, `stack-grid-desktop.svg`, `stack-grid-desktop-dark.svg` | 600×450, `stack-grid-tablet.svg`, `stack-grid-tablet-dark.svg` | 360×600, `stack-grid-mobile.svg`, `stack-grid-mobile-dark.svg` | 288×660, `stack-grid-narrow.svg`, `stack-grid-narrow-dark.svg` |
| Selected builds heading | 900×40, `builds-heading.svg`, `builds-heading-dark.svg` | 600×36, tablet pair | 360×32, mobile pair | 288×30, narrow pair |
| Project cards | 900×500, `projects-desktop.svg`, `projects-desktop-dark.svg` | 600×630, tablet pair | 360×850, mobile pair | 288×940, narrow pair |
| Contact heading | 900×40, `contact-heading.svg`, `contact-heading-dark.svg` | 600×36, tablet pair | 360×32, mobile pair | 288×30, narrow pair |
| Closing line | 900×48, `closing-desktop.svg`, dark pair | 600×44, tablet pair | 360×44, mobile pair | 288×48, narrow pair |
| Footer BUILD | 900×64, `linefont-build-desktop.svg`, dark pair | 600×52, tablet pair | 360×48, mobile pair | 288×44, narrow pair |

For concise assets (section headings and buttons), pair names are `<stem>.svg` and `<stem>-dark.svg`; the full matrix must explicitly enumerate their source reuse at all four viewports. Each four-way row has exact `prefers-color-scheme` × width conditions. Contact button file paths remain `contact-buttons/<lowercase-label>.svg` and `contact-buttons-dark/<lowercase-label>.svg`, reused at each viewport.

Typography sizing by viewport:

| Use | Desktop | Tablet | Mobile | Narrow |
| --- | --- | --- | --- | --- |
| Bungee hero headline | 82px | 66px | 42px | 34px |
| DM Mono hero support | 18px | 16px | 14px | 12px |
| DM Mono category/card copy | 16px | 15px | 14px | 12px |
| Heading labels | 18px | 16px | 14px | 12px |
| Contact labels | 12px | 12px | 12px | 12px |
| Closing line | 18px | 16px | 14px | 12px |
| Linefont BUILD | 40px | 32px | 24px | 20px |

Layout: stack desktop 3 columns×2 rows, tablet 2×3, mobile 1×6, narrow 1×6. Selected project cards desktop 2×2, tablet 2×2, mobile 1×4, narrow 1×4. Contact button row wraps; no card or button is individually scaled.

Every theme pair must have identical words, icon IDs/path geometry, viewBox, dimensions, and arrangement; palette only differs. In hero text, the Bungee headline is the only Bungee lettering; all supporting lines use DM Mono. Use section headings inside native `<h2>` elements with image alts equal to the visible heading.

## Palette, contrast, and SVG rules

Page surface: light `#ffffff`; dark `#0d1117`. Card/button fill: light `#f6f8fa`; dark `#21262d`. Border: light `#6e7781`; dark `#8b949e`. Primary text: light `#1f2328`; dark `#e6edf3`. Muted: light `#59636e`; dark `#adbac7`. Accent: light `#0969da`; dark `#58a6ff`.

Contrast pass uses WCAG AA: >=4.5:1 for normal text/meaningful icons; >=3:1 for large text and essential component boundaries. Measure each actual foreground/background pairing, including muted/accent copy and controls. UI surface border must reach 3:1 against both the card fill and surrounding page surface; if palette fails, change only the relevant border token and re-check.

Every new SVG is self-contained paths/geometry with no external image, href, CSS URL, font, script, or passive network link. Only contact/project anchors navigate externally.

SVG byte budgets (minified, each file): hero <=32KiB; stack grid <=90KiB; project artwork <=120KiB; heading/closing <=8KiB; each contact button <=4KiB; footer BUILD <=24KiB. All newly generated README artwork total <=1.5MiB. Report per-file and selected request byte totals separately from source-font disk sizes. All runtime assets selected from the repo; no remote requests.

## Font and icon sources

- Bungee Regular 400, `fonts/Bungee-Regular.ttf`, Google Fonts `ofl/bungee`.
- DM Mono Regular 400, `fonts/DMMono-Regular.ttf`, Google Fonts `ofl/dmmono`.
- Linefont variable `fonts/Linefont-Variable.ttf`, axes `wdth=150`, `wght=500`, Google Fonts `ofl/linefont`.
- Preserve matching OFL license files under `licenses/`.
- Font Awesome Free 7.3.1 paths from existing local `tech-icons/` and `contact-buttons/` assets. Keep Free license and attribution. Brand logos are shown only to represent their corresponding service and imply no endorsement.
- Use a single reproducible renderer at `scripts/render-profile-typography.py`; requirements file is `scripts/requirements-profile-typography.txt`, pinned to `fonttools==4.69.1`. Command: `python3 -m pip install -r scripts/requirements-profile-typography.txt && python3 scripts/render-profile-typography.py`.
- Keep font TTFs as source inputs for regeneration only, not runtime font requests.

## EGM gate and acceptance

Before implementation, run five read-only EGM reviewers over this exact brief: Zoom-out/YAGNI, Comprehension, Design Critic, Structural, and Style. Store findings in `typography-egm-review.md`; each reviewer must be marked completed or not run. Persona unavailability is not a pass.

1. Banner SHA-256 unchanged, remains first; `my.png` and `my-optimized.png` unchanged. No new name in README visible text/art.
2. Exact hero/stack/project/contact/closing/BUILD strings, statuses, labels, IDs, URLs, alt text, and font mappings in this brief.
3. Parse/rasterize all SVGs. Test all viewport/theme combinations at content widths 288, 320, 360, 375, 480, 481, 600, 640, 641, 768, 900, and 1280px. Check no overflow/clipping and no DM Mono text below 12px; Bungee headline no below 34px. If a device/width cannot be tested in browser, mark unverified.
4. Test light/dark, including OS/browser preference opposite to manually selected GitHub theme where possible. If GitHub ignores the expected source variant or contrast fails, stop and use a palette/asset fallback that works on the actual render.
5. Verify WCAG contrast, labels/card boundaries, selected variants, link anchors, alt names, heading semantics, and icon paths. Compare pair geometry.
6. Confirm no passive SVG network references; verify individual and total size limits and actual selected-image bytes for one full README render.
7. Push only after checks, then inspect `https://github.com/aman-mohammed-max` in browser. Record tested viewport, theme, selected source and loaded assets.
8. Stage only README, generated SVGs, fonts, licenses, renderer/requirements; do not stage `.agents/`, `skills-lock.json`, or design/review artifacts.

## Non-goals

- No name repetition, old slogan, generic biography, profile title card, or unsupported project claims.
- No GitHub-default font for copy specified as Bungee or DM Mono.
- No Linefont digits/caption/stats/chart.
- No Font Awesome Kit/CSS/`<i>`, external font/icon downloads, JavaScript, Base64 in new assets, or animation.
- No extra links, metrics, percentages, gradients, large panels, or filler.
