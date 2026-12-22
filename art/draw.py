"""Redraw the profile art after editing the text below: python art/draw.py (needs a signed-in gh)"""
import base64
import json
import math
import random
import subprocess
from collections import Counter
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
RED, BLACK, WHITE = "#ce4018", "#000", "#fff"  # red sampled from the avatar

HEADLINE = ("SOFTWARE", "ENGINEER")
FIELDS = ("FULL-STACK WEB", "COMPUTER VISION", "MACHINE LEARNING")
STATUS = "OPEN TO WORK"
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
.slam,.jit{{transform-box:fill-box;transform-origin:center}}
.slam{{animation:slam .4s cubic-bezier(.2,1.6,.4,1) both}}
.jit{{animation:jit 1.4s steps(1) infinite}}
.pick{{opacity:0;animation:pick 4.5s steps(1) infinite}}
.pop{{animation:pop {len(LANGUAGES)}s steps(1) infinite}}
.week{{animation:week 6s steps(1) infinite}}
@keyframes slam{{from{{transform:scale(.7) rotate(-9deg)}}}}
@keyframes jit{{0%{{transform:rotate(0)}}33%{{transform:rotate(2deg)}}66%{{transform:rotate(-1.6deg)}}}}
@keyframes pick{{0%{{opacity:1}}33.4%{{opacity:0}}}}
@keyframes pop{{0%{{transform:translate(var(--x),var(--y))}}{100 / len(LANGUAGES)}%{{transform:none}}}}
@keyframes week{{0%{{transform:translateY(-7px)}}3%{{transform:none}}}}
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


def contributions():
    query = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"
    out = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}", "-f", "u=FelixStillLearning"], check=True, stdout=subprocess.PIPE, text=True).stdout
    cal = json.loads(out)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["totalContributions"], [[(date.fromisoformat(d["date"]), d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]


def grid(weeks, x, y, pitch, best):
    """Weeks as slanted columns that hop one after another; the best day is crossed out."""
    out, mark, size, labelled = [], "", pitch - 3, -9
    for i, week in enumerate(weeks):
        cells = []
        for day, n in week:
            cx, cy = i * pitch, day.isoweekday() % 7 * pitch
            ink = "#2b2b2b" if not n else "#7d2811" if n < 3 else RED if n < 10 else "#ff9a78" if n < 30 else WHITE
            cells.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{size:.1f}" height="{size:.1f}" fill="{ink}"/>')
            if day == best:
                mark = (f'<g transform="translate({cx + size / 2:.1f} {cy + size / 2:.1f}) scale({pitch / 20})"><g class="jit"><path d="M-15 -13L15 13M13 -16L-14 16" stroke="{BLACK}" stroke-width="13"/>'
                        f'<path d="M-13 -11L13 11M11 -14L-12 14" stroke="{RED}" stroke-width="7"/></g></g>')
        out.append(f'<g class="week" style="animation-delay:{i * .08:.2f}s">{"".join(cells)}</g>')
        first = week[0][0]
        if first.day <= 7 and i - labelled > 2 and i < len(weeks) - 1:
            labelled = i
            out.append(f'<text x="{i * pitch:.1f}" y="-9" font-size="15" letter-spacing=".5" fill="{WHITE}">{f"{first:%b}".upper()}</text>')
    return f'<g transform="translate({x} {y}) skewX(-10)">{"".join(out)}{mark}</g>'


def calendar(total, weeks, mobile):
    days = [d for w in weeks for d in w]
    best, most = max(days, key=lambda d: d[1])
    months = Counter()
    for day, n in days:
        months[day.replace(day=1)] += n
    month, busiest = months.most_common(1)[0]
    facts = (("BEST DAY", f"{best.day} {best:%b}".upper() + f" / {most}"), ("BUSIEST MONTH", f"{month:%b}".upper() + f" / {busiest}"),
             ("ACTIVE", f"{sum(n > 0 for _, n in days)} DAYS"))
    w, h = (420, 590) if mobile else (900, 372)
    sheet = [(8, 8), (w - 8, 22), (w - 14, h - 8), (14, h - 20)]
    x, y = (34, 86) if mobile else (48, 98)
    title = f'<tspan fill="{RED}">{total:,}</tspan>' + (f'<tspan x="{x}" dy="56" font-size="48">CONTRIBUTIONS</tspan>' if mobile else " CONTRIBUTIONS")
    body = f'<g transform="rotate(-2 {x} {y})"><text x="{x}" y="{y}" font-size="66" fill="{WHITE}" transform="translate({x} 0) skewX(-6) translate({y * .105 - x:.0f} 0)">{title}</text></g>'
    if mobile:
        half = len(weeks) // 2
        body += grid(weeks[:half], 48, 194, 13, best) + grid(weeks[half:], 48, 330, 13, best)
        spots = [(34, 446 + i * 42) for i in range(3)]
    else:
        body += grid(weeks, 66, 154, 15, best)
        spots = [(48, 296), (322, 296), (622, 296)]
    for (kind, fact), (sx, sy) in zip(facts, spots):
        wide = 142 if mobile else len(kind) * 9 + 22
        body += strip(sx, sy, wide, 32, kind, 19, RED, WHITE) + f'<text x="{sx + wide + 24}" y="{sy + 25}" font-size="25" letter-spacing=".5" fill="{WHITE}">{fact}</text>'
    outline = poly(sheet, BLACK, f'stroke="{BLACK}" stroke-width="12" stroke-linejoin="miter"') + poly(sheet, BLACK, f'stroke="{WHITE}" stroke-width="5"')
    return svg(w, h, f"{total} contributions in the last year", "", outline + body)


TOTAL, WEEKS = contributions()
for mobile, suffix in ((False, ""), (True, "-mobile")):
    (HERE / f"hero{suffix}.svg").write_text(hero(mobile))
    (HERE / f"stack{suffix}.svg").write_text(stack(mobile))
    (HERE / f"calendar{suffix}.svg").write_text(calendar(TOTAL, WEEKS, mobile))
