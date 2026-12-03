#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools>=4.50", "brotli", "uharfbuzz>=0.39"]
# ///
"""Generates the SVG artwork of the organisation profile into profile/assets/.

    uv run tools/build-assets.py

All text is converted to outlines, so the images render identically wherever GitHub shows them
(an SVG inside <img> cannot load web fonts). The typefaces are the ones the OpenFlange sites use:
Geologica (display), Inter (text) and JetBrains Mono (code), all under the SIL Open Font License.
The variable .woff2 files are read from a checkout of openflange/websites after `pnpm install`;
set FONT_DIR to a directory that holds the three `*-latin-wght-normal.woff2` files to use another copy.

Colours are the design tokens of packages/ui/src/styles/tokens.css in openflange/websites.
Each picture is written four times: light / dark, wide / narrow (the narrow ones are for phones).
"""
from __future__ import annotations

import glob
import io
import math
import os
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "profile" / "assets"
WEBSITES = Path(os.environ.get("WEBSITES_DIR", ROOT.parent / "websites"))

FONT_FILES = {
    "display": "geologica-latin-wght-normal.woff2",
    "text": "inter-latin-wght-normal.woff2",
    "mono": "jetbrains-mono-latin-wght-normal.woff2",
}


def _font_path(name: str) -> str:
    d = os.environ.get("FONT_DIR")
    if d:
        return str(Path(d) / FONT_FILES[name])
    hits = glob.glob(str(WEBSITES / "node_modules/.pnpm/@fontsource-variable+*/node_modules/@fontsource-variable/*/files" / FONT_FILES[name]))
    if not hits:
        raise SystemExit(f"font {FONT_FILES[name]} not found; run `pnpm install` in {WEBSITES} or set FONT_DIR")
    return hits[0]


_fonts: dict[tuple[str, int], tuple] = {}


def _font(name: str, weight: int):
    key = (name, weight)
    if key not in _fonts:
        tt = instancer.instantiateVariableFont(TTFont(_font_path(name)), {"wght": weight})
        tt.flavor = None
        buf = io.BytesIO()
        tt.save(buf)
        _fonts[key] = (tt, tt.getGlyphSet(), hb.Font(hb.Face(buf.getvalue())), tt["head"].unitsPerEm)
    return _fonts[key]


def _n(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def text(s: str, x: float, y: float, size: float, font="text", weight=500, fill="#000", anchor="start", spacing=0.0) -> str:
    """One line of text as a filled <path>. `spacing` is letter-spacing in em. (x, y) is the baseline origin."""
    tt, glyphs, hbfont, upm = _font(font, weight)
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, {"kern": True, "liga": font != "mono", "calt": False})
    k = size / upm
    order = tt.getGlyphOrder()
    width = sum(p.x_advance for p in buf.glyph_positions) * k + spacing * size * max(0, len(buf.glyph_infos) - 1)
    cx = x - (width / 2 if anchor == "middle" else width if anchor == "end" else 0)
    pen = SVGPathPen(glyphs, ntos=_n)
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        glyphs[order[info.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, cx + pos.x_offset * k, y - pos.y_offset * k)))
        cx += pos.x_advance * k + spacing * size
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def text_width(s: str, size: float, font="text", weight=500, spacing=0.0) -> float:
    _, _, hbfont, upm = _font(font, weight)
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, {"kern": True, "liga": font != "mono", "calt": False})
    return sum(p.x_advance for p in buf.glyph_positions) * size / upm + spacing * size * max(0, len(s) - 1)


def mix(a: str, b: str, t: float) -> str:
    """t of colour a over colour b, in sRGB."""
    pa, pb = (int(a[i:i + 2], 16) for i in (1, 3, 5)), (int(b[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02x}" for x, y in zip(pa, pb))


THEMES = {
    "light": dict(
        page="#ffffff", panel="#f6f8fb", surface="#ffffff", border="#dfe5ed", border_strong="#b3c0cf",
        ink="#0d1624", muted="#4a5a6d", metal1="#1b2a3d", metal2="#51657c", accent="#0b5cad", accent2="#0b857f",
        warn="#8a5300", warn_soft="#fdf1d8",
        lang=dict(r="#1f5fb4", python="#2d6f3f", sql="#7a3fc4", go="#00647d", http="#b4420c", llm="#b0237f"),
    ),
    "dark": dict(
        page="#0d1117", panel="#0e151f", surface="#111924", border="#212e3f", border_strong="#3b4e65",
        ink="#f4f7fb", muted="#a2b2c5", metal1="#dfe8f2", metal2="#8fa3ba", accent="#74b8ff", accent2="#56d6c8",
        warn="#f2c56b", warn_soft="#33260a",
        lang=dict(r="#8ab8ff", python="#8fd9a0", sql="#c4a2ff", go="#5fd4ee", http="#ffa366", llm="#ff9bd6"),
    ),
}
SOURCES = [("R", "r"), ("Python", "python"), ("SQL", "sql"), ("Go", "go"), ("HTTP", "http"), ("LLM", "llm")]

FLOW_CSS = (
    "<style>.f{stroke-dasharray:3 13;animation:f 1.6s linear infinite}@keyframes f{to{stroke-dashoffset:-16}}"
    "@media (prefers-reduced-motion:reduce){.f{animation:none}}</style>"
)


def mark(x: float, y: float, size: float, T: dict, hole: str) -> str:
    """The OpenFlange mark: a flange face, six bolt holes around one shared bore."""
    k = size / 32
    bolts = "".join(
        f'<circle cx="{_n(x + (16 + 10 * math.cos(math.pi / 3 * i - math.pi / 2)) * k)}" cy="{_n(y + (16 + 10 * math.sin(math.pi / 3 * i - math.pi / 2)) * k)}" r="{_n(1.9 * k)}" fill="{hole}"/>'
        for i in range(6)
    )
    c = f'cx="{_n(x + 16 * k)}" cy="{_n(y + 16 * k)}"'
    return f'<circle {c} r="{_n(15 * k)}" fill="{T["metal1"]}"/><circle {c} r="{_n(6.25 * k)}" fill="{hole}"/><circle {c} r="{_n(4 * k)}" fill="{T["accent"]}"/>{bolts}'


def svg(w: int, h: int, title: str, desc: str, body: str, T: dict, panel=True, defs="") -> str:
    bg = (
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{T["panel"]}" stroke="{T["border"]}"/>' if panel else ""
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">'
        f'<title id="t">{title}</title><desc id="d">{desc}</desc>{defs}{bg}{body}</svg>\n'
    )


def pill(x: float, y: float, label: str, T: dict, size=12.5) -> str:
    """Status pill, left edge at x, vertical centre at y."""
    w = text_width(label, size, "mono", 600, 0.04) + 26
    return (
        f'<rect x="{_n(x)}" y="{_n(y - 14)}" width="{_n(w)}" height="28" rx="14" fill="{T["warn_soft"]}" stroke="{mix(T["warn"], T["warn_soft"], 0.35)}"/>'
        + text(label, x + 13, y + size * 0.36, size, "mono", 600, T["warn"], spacing=0.04)
    )


def chip(cx: float, cy: float, w: float, h: float, label: str, colour: str, T: dict, size=16.0) -> str:
    return (
        f'<rect x="{_n(cx - w / 2)}" y="{_n(cy - h / 2)}" width="{_n(w)}" height="{_n(h)}" rx="9" fill="{mix(colour, T["surface"], 0.12)}" stroke="{colour}" stroke-width="1.5"/>'
        + text(label, cx, cy + size * 0.36, size, "mono", 600, colour, "middle")
    )


def box(cx: float, cy: float, w: float, h: float, label: str, T: dict, size=16.0, sub: str | None = None) -> str:
    s = f'<rect x="{_n(cx - w / 2)}" y="{_n(cy - h / 2)}" width="{_n(w)}" height="{_n(h)}" rx="10" fill="{mix(T["accent"], T["surface"], 0.1)}" stroke="{mix(T["accent"], T["border"], 0.55)}" stroke-width="1.5"/>'
    if sub:
        return s + text(label, cx, cy - 2, size, "text", 600, T["ink"], "middle") + text(sub, cx, cy + 17, 12, "mono", 500, T["muted"], "middle")
    return s + text(label, cx, cy + size * 0.36, size, "text", 600, T["ink"], "middle")


def ghost(cx: float, cy: float, w: float, h: float, label: str, T: dict, size=13.0) -> str:
    return (
        f'<rect x="{_n(cx - w / 2)}" y="{_n(cy - h / 2)}" width="{_n(w)}" height="{_n(h)}" rx="{_n(h / 2)}" fill="{T["surface"]}" stroke="{T["border_strong"]}" stroke-dasharray="4 3"/>'
        + text(label, cx, cy + size * 0.36, size, "mono", 500, T["muted"], "middle")
    )


def arrow(d: str, T: dict, end: tuple[float, float], direction="right") -> str:
    """A 2px connector with a small arrow head at `end`."""
    x, y = end
    head = {
        "right": f"M{_n(x)},{_n(y)} l-9,-4.5 v9 z",
        "down": f"M{_n(x)},{_n(y)} l-4.5,-9 h9 z",
    }[direction]
    return f'<path d="{d}" fill="none" stroke="{T["accent"]}" stroke-width="2"/><path d="{head}" fill="{T["accent"]}"/>'


def joint(T: dict, transform="") -> str:
    """The flange joint, side view, centred on (0, 0) with the flow along +x: hub, two bolted plates with a
    gasket between them, hub, outlet tube. Spans x -38..+82, y -74..+74."""
    b = ""
    for y in (-60, 60):
        b += (
            f'<rect x="-30" y="{y - 4}" width="60" height="8" rx="2" fill="{T["metal2"]}"/>'
            f'<rect x="-34" y="{y - 7}" width="9" height="14" rx="2.5" fill="{T["metal1"]}"/>'
            f'<rect x="25" y="{y - 7}" width="9" height="14" rx="2.5" fill="{T["metal1"]}"/>'
        )
    return (
        f'<g transform="{transform}">'
        f'<rect x="-38" y="-48" width="20" height="96" rx="5" fill="{T["metal2"]}"/>'
        f'<rect x="18" y="-30" width="18" height="60" rx="5" fill="{T["metal2"]}"/>'
        f'<rect x="36" y="-20" width="48" height="40" fill="url(#tube)"/>'
        f'<path class="f" d="M40,0 H82" stroke="{T["panel"]}" stroke-width="3" stroke-linecap="round" opacity="0.9" fill="none"/>'
        f'<rect x="-22" y="-74" width="19" height="148" rx="5" fill="{T["metal1"]}"/>'
        f'<rect x="3" y="-74" width="19" height="148" rx="5" fill="{T["metal1"]}"/>'
        f'<rect x="-3" y="-70" width="6" height="140" fill="{T["accent"]}"/>{b}</g>'
    )


def tube_defs(T: dict, vertical=False) -> str:
    return (
        f'<defs><linearGradient id="tube" x1="0" x2="1" y1="0" y2="0">'
        f'<stop offset="0" stop-color="{T["accent"]}"/><stop offset="1" stop-color="{T["accent2"]}"/></linearGradient></defs>' + FLOW_CSS
    )


def tube(d: str, colour: str, w: float, T: dict) -> str:
    return (
        f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{_n(w)}" stroke-linecap="round"/>'
        f'<path class="f" d="{d}" fill="none" stroke="{T["panel"]}" stroke-width="{_n(max(1.5, w - 4))}" stroke-linecap="round" opacity="0.85"/>'
    )


HERO_TITLE = "OpenFlange — Different pipes. One standard."
HERO_DESC = (
    "Six differently coloured pipes labelled R, Python, SQL, Go, HTTP and LLM bolt onto one flange, the shared "
    "OPENFLANGE.md contract, and continue as a single pipeline: lowercase, then mask."
)


def hero_wide(T: dict) -> str:
    W, H = 1200, 440
    b = []
    # left: mark, wordmark, headline, definition, status
    b.append(mark(56, 52, 46, T, T["panel"]))
    b.append(text("OpenFlange", 114, 86, 31, "display", 700, T["ink"], spacing=-0.02))
    b.append(text("Different pipes.", 54, 196, 55, "display", 700, T["ink"], spacing=-0.03))
    b.append(text("One standard.", 54, 260, 55, "display", 700, T["accent"], spacing=-0.03))
    b.append(text("An open standard for composable data processing:", 56, 312, 18.5, "text", 500, T["muted"]))
    b.append(text("steps in any language, one declared contract.", 56, 338, 18.5, "text", 500, T["muted"]))
    b.append(pill(56, 388, "DRAFT v0.1 · EXPERIMENTAL", T))

    # right: six pipes -> one flange -> one pipeline
    fx, fy = 812, 220  # centre of the flange joint
    for i, (label, lang) in enumerate(SOURCES):
        c = T["lang"][lang]
        cy = 50 + i * 68
        y = fy + (i - 2.5) * 13
        x0, x1 = 668, fx - 36
        if i % 2 == 0:
            d = f"M{x0},{cy} C{x0 + 78},{cy} {x1 - 74},{_n(y)} {x1},{_n(y)}"
        else:
            s = 1 if y > cy else -1
            xm = x0 + 62
            d = f"M{x0},{cy} H{xm - 20} Q{xm},{cy} {xm},{cy + 20 * s} V{_n(y - 20 * s)} Q{xm},{_n(y)} {xm + 20},{_n(y)} H{x1}"
        b.append(tube(d, c, 5 + (i % 3) * 1.5, T))
        b.append(chip(620, cy, 96, 38, label, c, T, 16.5))
    b.append(joint(T, f"translate({fx} {fy})"))
    b.append(text("one contract", fx, fy - 92, 15.5, "display", 700, T["ink"], "middle", -0.01))
    b.append(text("OPENFLANGE.md", fx, fy + 104, 13, "mono", 500, T["muted"], "middle"))
    # pipeline
    lx = fx + 82 + 56  # centre of `lowercase`
    mx = lx + 56 + 34 + 40
    b.append(arrow(f"M{lx + 56},{fy} H{mx - 40 - 9}", T, (mx - 40, fy)))
    b.append(arrow(f"M{mx + 40},{fy} H{W - 46 - 9}", T, (W - 46, fy)))
    b.append(box(lx, fy, 112, 52, "lowercase", T, 16))
    b.append(box(mx, fy, 80, 52, "mask", T, 16))
    b.append(text("pipeline.yaml", (lx - 56 + mx + 40) / 2, fy + 104, 13, "mono", 500, T["muted"], "middle"))
    b.append(text("one pipeline", (lx - 56 + mx + 40) / 2, fy - 92, 15.5, "display", 700, T["ink"], "middle", -0.01))
    return svg(W, H, HERO_TITLE, HERO_DESC, "".join(b), T, defs=tube_defs(T))


def hero_narrow(T: dict) -> str:
    W, H = 400, 622
    b = []
    b.append(mark(24, 24, 34, T, T["panel"]))
    b.append(text("OpenFlange", 67, 49, 23, "display", 700, T["ink"], spacing=-0.02))
    b.append(text("Different pipes.", 23, 112, 39, "display", 700, T["ink"], spacing=-0.03))
    b.append(text("One standard.", 23, 158, 39, "display", 700, T["accent"], spacing=-0.03))
    b.append(text("An open standard for composable data", 24, 194, 15.5, "text", 500, T["muted"]))
    b.append(text("processing: steps in any language, one", 24, 216, 15.5, "text", 500, T["muted"]))
    b.append(text("declared contract.", 24, 238, 15.5, "text", 500, T["muted"]))

    # six chips in two staggered rows, tubes running down into the flange (rotated a quarter turn)
    fx, fy = 170, 466
    top = 270
    items = []
    for i, (label, lang) in enumerate(SOURCES):
        row = 0 if i < 3 else 1
        cx = 62 + (i % 3) * 112 + row * 56
        items.append([label, lang, row, cx, 0.0, i])
    for k, it in enumerate(sorted(items, key=lambda it: it[3])):
        it[4] = fx + (k - 2.5) * 13
    for label, lang, row, cx, x, i in items:
        c = T["lang"][lang]
        y0 = top + 17 + row * 46 + 17
        d = f"M{cx},{y0} V{top + 98} C{cx},{top + 142} {_n(x)},{top + 118} {_n(x)},{fy - 36}"
        b.append(tube(d, c, 5 + (i % 3) * 1.5, T))
    for label, lang, row, cx, x, i in items:
        b.append(chip(cx, top + 17 + row * 46, 88, 34, label, T["lang"][lang], T, 15))
    b.append(joint(T, f"translate({fx} {fy}) rotate(90)"))
    b.append(text("one contract", fx + 92, fy - 4, 15.5, "display", 700, T["ink"], spacing=-0.01))
    b.append(text("OPENFLANGE.md", fx + 92, fy + 18, 13.5, "mono", 500, T["muted"]))
    # pipeline, left to right under the flange
    py = fy + 84 + 24
    lx, mx = fx, fx + 56 + 30 + 40
    b.append(arrow(f"M{lx + 56},{py} H{mx - 40 - 9}", T, (mx - 40, py)))
    b.append(arrow(f"M{mx + 40},{py} H{W - 24 - 9}", T, (W - 24, py)))
    b.append(box(lx, py, 112, 48, "lowercase", T, 16))
    b.append(box(mx, py, 80, 48, "mask", T, 16))
    return svg(W, H, HERO_TITLE, HERO_DESC, "".join(b), T, defs=tube_defs(T))


PIPE_TITLE = "The example pipeline: lowercase, then mask-email"
PIPE_DESC = (
    'The string "Alice@Example.COM" enters on standard input, passes through the pipe lowercase (a Starlark '
    'expression) and the pipe mask-email (a Starlark script), and leaves on standard output as "a***e@example.com".'
)


def edge_label(a: str, b_: str, x: float, y: float, T: dict, anchor="middle", size=12.0) -> str:
    """`a -> b` in mono with a drawn arrow (the Latin subset of the font has no arrow glyph)."""
    wa, wb, gap = text_width(a, size, "mono", 500), text_width(b_, size, "mono", 500), 26
    x0 = x - (wa + gap + wb) / 2 if anchor == "middle" else x
    ax, ay = x0 + wa + 7, y - size * 0.32
    return (
        text(a, x0, y, size, "mono", 500, T["muted"])
        + f'<path d="M{_n(ax)},{_n(ay)} h10 m-4,-3.5 l4,3.5 l-4,3.5" fill="none" stroke="{T["muted"]}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
        + text(b_, x0 + wa + gap, y, size, "mono", 500, T["muted"])
    )


def port(x: float, y: float, T: dict) -> str:
    return f'<circle cx="{_n(x)}" cy="{_n(y)}" r="4.5" fill="{T["panel"]}" stroke="{T["accent"]}" stroke-width="2"/>'


def node(cx: float, cy: float, w: float, h: float, name: str, kind: str, colour: str, T: dict) -> str:
    x, y = cx - w / 2, cy - h / 2
    kw = text_width(kind, 11.5, "mono", 600) + 16
    return (
        f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" rx="10" fill="{T["surface"]}" stroke="{T["border_strong"]}" stroke-width="1.5"/>'
        + text(name, cx, cy - 4, 17, "text", 600, T["ink"], "middle")
        + f'<rect x="{_n(cx - kw / 2)}" y="{_n(cy + 8)}" width="{_n(kw)}" height="21" rx="6" fill="{mix(colour, T["surface"], 0.12)}" stroke="{mix(colour, T["surface"], 0.5)}"/>'
        + text(kind, cx, cy + 22.6, 11.5, "mono", 600, colour, "middle")
    )


def value(cx: float, cy: float, label: str, caption: str, T: dict, w: float, above=True) -> str:
    return (
        f'<rect x="{_n(cx - w / 2)}" y="{_n(cy - 19)}" width="{_n(w)}" height="38" rx="19" fill="{T["surface"]}" stroke="{T["border_strong"]}" stroke-dasharray="4 3"/>'
        + text(label, cx, cy + 4.8, 13.5, "mono", 500, T["ink"], "middle")
        + text(caption, cx, cy - 31 if above else cy + 40, 12, "mono", 500, T["muted"], "middle")
    )


STARLARK = {"light": "#a0481a", "dark": "#f5b183"}


def pipeline_wide(T: dict, name: str) -> str:
    W, H = 1200, 190
    cy = 104
    star = STARLARK[name]
    b = []
    vin, n1, n2, vout = 120, 453, 729, 1080
    vw, nw, nh = 186, 160, 84
    for x0, x1, label in (
        (vin + vw / 2, n1 - nw / 2, ("inputs.email", "text")),
        (n1 + nw / 2, n2 - nw / 2, ("text", "email")),
        (n2 + nw / 2, vout - vw / 2, ("email", "outputs.email")),
    ):
        b.append(arrow(f"M{_n(x0 + 5)},{cy} H{_n(x1 - 5 - 9)}", T, (x1 - 5, cy)))
        b.append(edge_label(*label, (x0 + x1) / 2, cy - 13, T))
    b.append(value(vin, cy, '"Alice@Example.COM"', "stdin", T, vw))
    b.append(node(n1, cy, nw, nh, "lowercase", "Starlark expression", star, T))
    b.append(node(n2, cy, nw, nh, "mask-email", "Starlark script", star, T))
    b.append(value(vout, cy, '"a***e@example.com"', "stdout", T, vw))
    for x in (n1 - nw / 2, n1 + nw / 2, n2 - nw / 2, n2 + nw / 2):
        b.append(port(x, cy, T))
    return svg(W, H, PIPE_TITLE, PIPE_DESC, "".join(b), T)


def pipeline_narrow(T: dict, name: str) -> str:
    W, H = 400, 478
    cx = 200
    star = STARLARK[name]
    b = []
    ys = [56, 172, 306, 422]
    nw, nh = 196, 84
    for (y0, y1), label in zip(
        ((ys[0] + 19, ys[1] - nh / 2), (ys[1] + nh / 2, ys[2] - nh / 2), (ys[2] + nh / 2, ys[3] - 19)),
        (("inputs.email", "text"), ("text", "email"), ("email", "outputs.email")),
    ):
        b.append(arrow(f"M{cx},{_n(y0 + 5)} V{_n(y1 - 5 - 9)}", T, (cx, y1 - 5), "down"))
        b.append(edge_label(*label, cx + 14, (y0 + y1) / 2 + 4, T, "start"))
    b.append(value(cx, ys[0], '"Alice@Example.COM"', "stdin", T, 214))
    b.append(node(cx, ys[1], nw, nh, "lowercase", "Starlark expression", star, T))
    b.append(node(cx, ys[2], nw, nh, "mask-email", "Starlark script", star, T))
    b.append(value(cx, ys[3], '"a***e@example.com"', "stdout", T, 214, above=False))
    for y in (ys[1] - nh / 2, ys[1] + nh / 2, ys[2] - nh / 2, ys[2] + nh / 2):
        b.append(port(cx, y, T))
    return svg(W, H, PIPE_TITLE, PIPE_DESC, "".join(b), T)


def avatar() -> str:
    """Square avatar source (rendered to avatar.png, 500x500): the mark on the dark brand background."""
    T = THEMES["dark"]
    bg = "#0d1624"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 500" width="500" height="500" role="img" aria-label="OpenFlange">'
        f'<rect width="500" height="500" fill="{bg}"/>{mark(90, 90, 320, T, bg)}</svg>\n'
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = {"avatar.svg": avatar()}
    for name, T in THEMES.items():
        files[f"hero-{name}.svg"] = hero_wide(T)
        files[f"hero-narrow-{name}.svg"] = hero_narrow(T)
        files[f"pipeline-{name}.svg"] = pipeline_wide(T, name)
        files[f"pipeline-narrow-{name}.svg"] = pipeline_narrow(T, name)
    for fn, content in sorted(files.items()):
        (OUT / fn).write_text(content, encoding="utf-8")
        print(f"{fn:28} {len(content.encode()) / 1024:6.1f} kB")


if __name__ == "__main__":
    main()
