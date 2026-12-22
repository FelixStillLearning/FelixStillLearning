"""Redraw the profile art after editing the text below: python art/draw.py"""
import base64
import math
import random
import textwrap
from pathlib import Path

HERE = Path(__file__).parent
RED, BLACK, WHITE = "#ce4018", "#000", "#fff"  # red sampled from the avatar

HEADLINE = ("SOFTWARE", "ENGINEER")
FIELDS = ("FULL-STACK WEB", "COMPUTER VISION", "MACHINE LEARNING")
STATUS = "OPEN TO WORK"
PROJECTS = {
    "victor": ("VICTOR", "A voice assistant for Linux that hears and speaks on your own machine.", "PYTHON", BLACK, WHITE),
    "chesstok": ("CHESSTOK", "Chess games as a vertical feed, with Stockfish reviewing every move.", "TYPESCRIPT / PYTHON", RED, WHITE),
    "panganlink": ("PANGANLINK", "Food price forecasts for farmers, built with a team for a cloud computing course.", "PYTHON / GO / TYPESCRIPT", WHITE, BLACK),
}
# main language of each public repo, forks left out, counted 2026-12-23. Not bytes: committed virtualenvs would swamp those.
LANGUAGES = {"PYTHON": 19, "JAVASCRIPT": 13, "HTML": 4, "TYPESCRIPT": 3, "PHP": 3, "JAVA": 3, "C++": 3, "OTHER": 8}
STACK = {
    "WEB": "REACT / TAILWIND / EXPRESS / LARAVEL / FASTAPI",
    "VISION + ML": "OPENCV / SCIKIT-LEARN / TENSORFLOW / YOLO",
    "DATA + OPS": "PANDAS / NUMPY / MONGODB / DOCKER",
}

FONT = base64.b64encode((HERE / "Anton.woff2").read_bytes()).decode()
# traced from "Full Moon with Crow on Plum Branch" by Kawanabe Kyosai, Cleveland Museum of Art, CC0
CROW = (HERE / "crow.path").read_text()
STYLE = f"""<style>
@font-face{{font-family:Anton;src:url(data:font/woff2;base64,{FONT})}}
text{{font-family:Anton,Impact,sans-serif}}
.slam,.jit,.bar{{transform-box:fill-box;transform-origin:center}}
.slam{{animation:slam .4s cubic-bezier(.2,1.6,.4,1) both}}
.jit{{animation:jit 1.4s steps(1) infinite}}
.pick{{opacity:0;animation:pick 4.5s steps(1) infinite}}
.pop{{animation:pop {len(LANGUAGES)}s steps(1) infinite}}
.bar{{animation:bar .9s steps(4) infinite alternate}}
@keyframes slam{{from{{transform:scale(.7) rotate(-9deg)}}}}
@keyframes jit{{0%{{transform:rotate(0)}}33%{{transform:rotate(2deg)}}66%{{transform:rotate(-1.6deg)}}}}
@keyframes pick{{0%{{opacity:1}}33.4%{{opacity:0}}}}
@keyframes pop{{0%{{transform:translate(var(--x),var(--y))}}{100 / len(LANGUAGES)}%{{transform:none}}}}
@keyframes bar{{from{{transform:scaleY(.35)}}to{{transform:scaleY(1)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.pick.first{{opacity:1}}}}
</style>"""


def poly(points, fill, extra=""):
    return f'<polygon points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in points)}" fill="{fill}" {extra}/>'


def svg(w, h, label, defs, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{label}">{STYLE}<defs>{defs}</defs>{body}</svg>')


def ransom(word, x, y, cell, size, seed):
    """Cut-out letters: every one gets its own paper, tilt and size."""
    rng, out = random.Random(seed), []
    for i, ch in enumerate(word):
        paper, ink = ((BLACK, WHITE), (WHITE, BLACK))[(i + len(word)) % 2]
        s = size * rng.uniform(.88, 1.12)
        w, h, j = cell * .5, s * .56, cell * .07
        corners = [(sx * w + rng.uniform(-j, j), sy * h + rng.uniform(-j, j)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out.append(f'<g transform="translate({x + cell * (i + .5):.0f} {y + rng.uniform(-.06, .06) * size:.0f}) rotate({rng.uniform(-7, 7):.1f})">'
                   f'<g class="slam" style="animation-delay:{i * .05 + seed * .2:.2f}s"><g class="jit" style="animation-delay:-{rng.random() * 1.4:.2f}s">'
                   f'{poly(corners, paper)}<text y="{s * .43:.0f}" font-size="{s:.0f}" text-anchor="middle" fill="{ink}">{ch}</text></g></g></g>')
    return "".join(out)


def strip(x, y, w, h, text, size, paper, ink, cls="", delay=0):
    lean = h * .35
    return (f'<g class="{cls}" style="animation-delay:{delay}s">' + poly([(x + lean, y), (x + w + lean, y - 3), (x + w, y + h), (x, y + h + 3)], paper)
            + f'<text x="{x + (w + lean) / 2:.0f}" y="{y + h / 2 + size * .37:.0f}" font-size="{size}" text-anchor="middle" fill="{ink}">{text}</text></g>')


def menu(spots, h, size):
    """The three fields as a menu; the selection jumps from one to the next."""
    out = [strip(x, y, w, h, t, size, BLACK, WHITE) for t, (x, y, w) in zip(FIELDS, spots)]
    out += [strip(x - 6, y - 6, w + 12, h + 12, t, size * 1.08, WHITE, BLACK, "pick" + (" first" if i == 0 else ""), i * 1.5)
            for i, (t, (x, y, w)) in enumerate(zip(FIELDS, spots))]
    return "".join(out)


def crow(scale, x, y, moon):
    cx, cy, radius = moon
    feathers = "".join(
        f'<g opacity="0"><path d="M0 0Q9 -11 30 -12Q22 2 0 0" fill="{BLACK}"/>'
        f'<animateMotion dur="{d}s" begin="{b}s" repeatCount="indefinite" rotate="auto" path="M{cx + dx} {cy}q-60 50 0 90t-20 90t-30 110"/>'
        f'<animate attributeName="opacity" dur="{d}s" begin="{b}s" repeatCount="indefinite" values="0;1;1;0" keyTimes="0;.1;.8;1"/></g>'
        for dx, d, b in ((-90, 7, 0), (70, 9, -4), (-20, 8, -6)))
    return (f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{WHITE}"/>'
            f'<path transform="translate({x} {y}) scale({scale})" d="{CROW}" fill="{BLACK}" fill-rule="evenodd"/>{feathers}')


def dots(w, h):
    """Comic print dots, fading down from the top right corner."""
    out = []
    for r in range(18):
        for c in range(26):
            x, y = w - c * 17 - (r % 2) * 8.5, r * 15
            radius = 7 * (1 - math.hypot(c / 26, r / 18))
            if radius > .8:
                out.append(f'<circle cx="{x:.0f}" cy="{y}" r="{radius:.1f}"/>')
    return f'<g opacity=".22">{"".join(out)}</g>'


def hero(mobile):
    label = f"{' '.join(HEADLINE).title()}. {', '.join(FIELDS).title()}. {STATUS.capitalize()}."
    if mobile:
        w, h = 420, 660
        sheet = [(0, 14), (420, 0), (412, 660), (8, 646)]
        body = (dots(w, h) + crow(.42, 66, 182, (262, 330, 138))
                + f'<g transform="rotate(-4 210 110)">{ransom(HEADLINE[0], 22, 72, 45, 72, 1)}{ransom(HEADLINE[1], 40, 158, 45, 72, 2)}</g>'
                + f'<g transform="rotate(-4 210 540)">{menu([(24, 468, 210), (52, 516, 220), (80, 564, 232)], 40, 26)}</g>'
                + strip(22, 608, 146, 30, STATUS, 20, WHITE, BLACK))
    else:
        w, h = 900, 580
        sheet = [(0, 26), (900, 0), (884, 580), (14, 562)]
        body = (dots(w, h) + crow(.56, 428, 16, (680, 264, 204))
                + f'<g transform="rotate(-4 300 170)">{ransom(HEADLINE[0], 34, 112, 61, 102, 1)}{ransom(HEADLINE[1], 58, 228, 61, 102, 2)}</g>'
                + f'<g transform="rotate(-4 200 410)">{menu([(44, 332, 262), (76, 392, 272), (108, 452, 290)], 50, 34)}</g>'
                + strip(44, 512, 190, 38, STATUS, 26, WHITE, BLACK))
    return svg(w, h, label, f'<clipPath id="s">{poly(sheet, BLACK)}</clipPath>', f'<g clip-path="url(#s)">{poly(sheet, RED)}{body}</g>')


def art_victor():
    """A voice as hard-edged level bars."""
    out = []
    for i in range(17):
        h = 22 + 116 * abs(math.sin(i * 1.1) * math.cos(i * .37))
        out.append(f'<rect class="bar" style="animation-delay:-{i * .23 % .9:.2f}s" x="{i * 18}" y="{75 - h / 2:.0f}" width="12" height="{h:.0f}" '
                   f'fill="{RED if i % 5 == 2 else WHITE}"/>')
    return f'<g transform="skewX(-10) translate(14 0)">{"".join(out)}</g>'


def art_chesstok():
    """A closed knight's walk: every hop is a legal move."""
    walk = [(0, 0), (2, 1), (4, 2), (5, 0), (3, 1), (1, 2), (0, 0)]
    assert all({abs(a[0] - b[0]), abs(a[1] - b[1])} == {1, 2} for a, b in zip(walk, walk[1:]))
    c = 48
    out = [f'<rect x="{x * c}" y="{y * c + 3}" width="{c}" height="{c}" fill="{BLACK if (x + y) % 2 else WHITE}"/>' for x in range(6) for y in range(3)]
    n = len(walk) - 1
    times, spots = [], []
    for i, (x, y) in enumerate(walk[:-1]):
        times += [i / n, (i + .82) / n]
        spots += [f"{x * c + 24} {y * c + 27}"] * 2
    times.append(1), spots.append(spots[0])
    mark = "M-13 -11L13 11M11 -14L-12 14"
    out.append(f'<g><path d="{mark}" stroke="{RED}" stroke-width="11"/><animateTransform attributeName="transform" type="translate" dur="6s" '
               f'repeatCount="indefinite" keyTimes="{";".join(f"{t:.3f}" for t in times)}" values="{";".join(spots)}"/></g>')
    return f'<g transform="skewX(-10) translate(16 0)">{"".join(out)}</g>'


def art_panganlink():
    """A price line that splits into three possible futures."""
    past = [(0, 104), (34, 72), (60, 96), (96, 44), (122, 84), (158, 62)]
    ends = [(300, 4), (318, 66), (296, 140)]
    line = "L".join(f"{x} {y}" for x, y in past)
    out = [poly([past[-1], (x - 10, y - 13), (x, y + 13)], c) for (x, y), c in zip(ends, (RED, BLACK, RED))]
    out.append(f'<path d="M{line}" fill="none" stroke="{BLACK}" stroke-width="9" stroke-linejoin="miter"/>')
    out.append(f'<g><path d="M-13 -11L13 11M11 -14L-12 14" stroke="{WHITE}" stroke-width="17"/><path d="M-13 -11L13 11M11 -14L-12 14" stroke="{RED}" '
               f'stroke-width="9"/><animateMotion dur="5s" repeatCount="indefinite" path="M{line}L{ends[1][0]} {ends[1][1]}"/></g>')
    return "".join(out)


INKS = (RED, BLACK, "url(#dots)", "#a83010", "#8a8a8a", "url(#lines)", "#555", "#cfcfcf")
PATTERNS = (f'<pattern id="dots" width="9" height="9" patternUnits="userSpaceOnUse"><rect width="9" height="9" fill="{WHITE}"/><circle cx="4.5" cy="4.5" r="3.1" fill="{RED}"/></pattern>'
            f'<pattern id="lines" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="{WHITE}"/><rect width="4" height="8" fill="{BLACK}"/></pattern>')


def donut(cx, cy, outer, inner):
    """Hand-cut slices, one repo each step; every slice pops out in turn."""
    total, turn, out = sum(LANGUAGES.values()), -math.pi / 2, []
    rng = random.Random(4)
    for i, (n, ink) in enumerate(zip(LANGUAGES.values(), INKS, strict=True)):
        angles = [turn + math.tau * step / total for step in range(n + 1)]
        turn = angles[-1]
        rim = [(math.cos(a) * (q := outer * rng.uniform(.96, 1.05)), math.sin(a) * q) for a in angles]
        hole = [(math.cos(a) * inner, math.sin(a) * inner) for a in reversed(angles)]
        middle = (angles[0] + turn) / 2
        out.append(f'<g class="pop" style="--x:{math.cos(middle) * 14:.0f}px;--y:{math.sin(middle) * 14:.0f}px;animation-delay:{i}s">'
                   + poly(rim + hole, ink, f'stroke="{BLACK}" stroke-width="5" stroke-linejoin="miter"') + "</g>")
    return (f'<g transform="translate({cx} {cy})">{"".join(out)}<circle r="{inner}" fill="{BLACK}"/>'
            f'<text y="{inner * .22:.0f}" font-size="{inner * .95:.0f}" text-anchor="middle" fill="{WHITE}">{total}</text>'
            f'<text y="{inner * .6:.0f}" font-size="{inner * .29:.0f}" text-anchor="middle" fill="{WHITE}">REPOS</text></g>')


def stack(mobile):
    w, h = (420, 890) if mobile else (900, 500)
    sheet = [(8, 20), (w - 8, 8), (w - 14, h - 22), (14, h - 8)]
    x, title, legend, column, tools = (30, 98, 468, 184, 632) if mobile else (402, 104, 160, 214, 330)
    out = [donut(210, 278, 134, 62) if mobile else donut(204, 254, 160, 76),
           f'<g transform="rotate(-2 {x} {title})"><text x="{x}" y="{title}" font-size="66" fill="{BLACK}" transform="translate({x} 0) skewX(-6) translate({title * .105 - x:.0f} 0)">TECH STACK</text></g>']
    for i, ((name, n), ink) in enumerate(zip(LANGUAGES.items(), INKS)):
        lx, ly = x + i // 4 * column, legend + i % 4 * 36
        out.append(poly([(lx + 5, ly - 19), (lx + 27, ly - 21), (lx + 22, ly + 2), (lx, ly + 3)], ink, f'stroke="{BLACK}" stroke-width="2"')
                   + f'<text x="{lx + 38}" y="{ly}" font-size="22" letter-spacing=".5" fill="{BLACK}">{name}<tspan dx="9" fill="{RED}">{n}</tspan></text>')
    for i, (kind, names) in enumerate(STACK.items()):
        y = tools + i * (78 if mobile else 50)
        out.append(strip(x, y, 104, 30, kind, 18, RED if i == 0 else BLACK, WHITE))
        out.append(f'<text x="{x + 2 if mobile else x + 120}" y="{y + (57 if mobile else 22)}" font-size="{18 if mobile else 17}" letter-spacing=".5" fill="{BLACK}">{names}</text>')
    label = "Tech stack. Main language by number of repos: " + ", ".join(f"{k.title()} {v}" for k, v in LANGUAGES.items()) + "."
    return svg(w, h, label, PATTERNS, poly(sheet, WHITE, f'stroke="{BLACK}" stroke-width="7" stroke-linejoin="miter"') + "".join(out))


ART = {"victor": art_victor, "chesstok": art_chesstok, "panganlink": art_panganlink}
EDGES = {"victor": (16, 2, 8, 20), "chesstok": (2, 18, 20, 6), "panganlink": (14, 4, 2, 18)}


def project(key, mobile):
    title, text, made_with, paper, ink = PROJECTS[key]
    w, h = (420, 400) if mobile else (900, 244)
    a, b, c, d = EDGES[key]
    sheet = [(8, a + 6), (w - 8, b + 6), (w - 14, h - c - 6), (14, h - d - 6)]
    flash = RED if paper != RED else BLACK
    if mobile:
        slab, place, x, y, size, chars = [(0, 236), (420, 204), (420, 400), (0, 400)], "translate(62 238) scale(.9)", 30, 92, 62, 42
    else:
        slab, place, x, y, size, chars = [(566, 0), (900, 0), (900, 244), (506, 244)], "translate(560 46)", 44, 102, 74, 46
    slab_fill = {"victor": "#1a1a1a", "chesstok": "#a83010", "panganlink": "#e6e6e6"}[key]
    rows = textwrap.wrap(text, chars)
    assert len(rows) <= 2, f"{title}: the description needs {len(rows)} lines, only 2 fit"
    words = (f'<g transform="rotate(-2 {x} {y})"><text x="{x}" y="{y}" font-size="{size}" fill="{ink}" transform="translate({x} 0) skewX(-6) translate({-x * .8:.0f} 0)">{title}</text></g>'
             + "".join(f'<text x="{x + 2}" y="{y + 36 + i * 29}" font-size="20" letter-spacing=".5" fill="{ink}">{row}</text>'
                       for i, row in enumerate(rows))
             + strip(x, y + 78, len(made_with) * 8.6 + 22, 27, made_with, 16, flash, WHITE))
    outline = poly(sheet, "none", f'stroke="{BLACK}" stroke-width="12" stroke-linejoin="miter"') + poly(sheet, "none", f'stroke="{WHITE if paper != WHITE else BLACK}" stroke-width="5"')
    return svg(w, h, f"{title.title()}. {text}", f'<clipPath id="s">{poly(sheet, BLACK)}</clipPath>',
               outline + f'<g clip-path="url(#s)">{poly(sheet, paper)}{poly(slab, slab_fill)}{words}<g transform="{place}">{ART[key]()}</g></g>')


for mobile, suffix in ((False, ""), (True, "-mobile")):
    (HERE / f"hero{suffix}.svg").write_text(hero(mobile))
    (HERE / f"stack{suffix}.svg").write_text(stack(mobile))
    for key in PROJECTS:
        (HERE / f"{key}{suffix}.svg").write_text(project(key, mobile))
