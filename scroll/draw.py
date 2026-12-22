"""Draw the profile scroll: PYTHONPATH=<nagare checkout> python scroll/draw.py snapshot.json

The river and koi come from nagare (MIT, https://github.com/monex00/nagare).
"""
import base64
import json
import math
import re
import sys
import textwrap
from pathlib import Path

from nagare.koi import smooth_open
from nagare.render import render

HERE = Path(__file__).parent
# only these repositories are named in the river; anything else flows into "other activity",
# so work that should stay unnamed never appears by accident
SHOWN = {"victor", "chess-tok", "ii-p3drovfx", "be-panganlink-ai-service",
         "be-panganlink-data-handler", "fe-panganlink-app", "My-Personal-Portofolio-React-App"}

NAME = "Felix Sudrajat"
ROLE = "Software Developer"
ABOUT = "Full-stack web, computer vision, and machine learning. Based in Bandung, Indonesia."
PROJECTS = {
    "victor": ("Victor", "A voice assistant for Linux that hears and speaks on your own machine.", "Python"),
    "chesstok": ("ChessTok", "Chess games as a vertical feed, with Stockfish reviewing every move.", "TypeScript, Python"),
    "panganlink": ("PanganLink", "Food price forecasts for farmers, built with a team for a cloud computing course.", "Python, Go, TypeScript"),
}

FONT = base64.b64encode((HERE / "ZenAntique.woff2").read_bytes()).decode()
STYLE = f"""<style>
@font-face{{font-family:Zen;src:url(data:font/woff2;base64,{FONT})}}
:root{{--paper:#f4f0e8;--ink:#1d252b;--red:#c2402e}}
@media (prefers-color-scheme:dark){{:root{{--paper:#1d252b;--ink:#f4f0e8;--red:#d65a43}}}}
text,text.label,text.month{{font-family:Zen,Georgia,serif;fill:var(--ink)}}
text.label{{font-size:13px;fill-opacity:.8;letter-spacing:0}}
text.label.other{{fill-opacity:.8}}
text.month{{font-size:13px;fill-opacity:.75;letter-spacing:0}}
.soft{{fill-opacity:.8}}
.sheet{{fill:var(--paper)}}
.ink{{fill:none;stroke:var(--ink);stroke-width:.9;stroke-linecap:round}}
.flow{{stroke-dasharray:90 3;animation:drift 10s linear infinite}}
.dot{{fill:var(--red)}}
.voice{{fill:none;stroke:var(--ink);stroke-width:.9;animation:speak 3.4s ease-in-out infinite alternate}}
.voice.lead{{stroke:var(--red);stroke-width:2}}
@keyframes drift{{to{{stroke-dashoffset:-93}}}}
@keyframes speak{{0%{{transform:scaleY(.25)}}35%{{transform:scaleY(.9)}}60%{{transform:scaleY(.45)}}100%{{transform:scaleY(1)}}}}
@media (prefers-reduced-motion:reduce){{.flow,.voice{{animation:none}}}}
</style>"""


def sheet(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{label}">{STYLE}<rect class="sheet" width="{w}" height="{h}"/>{body}</svg>')


def lines(text, chars, x, y, size, cls=""):
    return "".join(f'<text class="{cls}" x="{x}" y="{y + i * size * 1.45:.0f}" font-size="{size}">{row}</text>'
                   for i, row in enumerate(textwrap.wrap(text, chars)))


def river(snap):
    svg = render(snap)
    svg, caption = re.subn(r'<text class="cap".*?</text>', "", svg)
    svg, title = re.subn(r"<title>.*?</title>", "", svg)
    svg, shade = re.subn(r'<rect [^>]*url\(#vg\)"/>', "", svg)  # its vignette would leave a seam on the taller sheet
    assert caption == title == shade == 1, "nagare changed its markup, check the pinned commit"
    return svg


def hero(snap, mobile):
    total = sum(d["count"] for d in snap["days"])
    svg = river(snap)
    label = f"{NAME}, {ROLE}. {ABOUT} A river of {total} contributions with koi swimming in it."
    if mobile:
        # a phone shows the most recent months: the right end of the river
        svg = svg.replace('viewBox="0 0 900 360" width="900" height="360"', 'y="168" viewBox="480 0 420 360" width="420" height="360"', 1)
        body = (svg + f'<text x="22" y="66" font-size="54">{NAME}</text>' + lines(ROLE, 46, 23, 106, 26) + lines(ABOUT, 44, 23, 136, 17, "soft")
                + lines(f"{total} contributions, latest months shown", 60, 22, 548, 15, "soft"))
        return sheet(420, 570, label, body)
    svg = svg.replace('width="900" height="360"', 'y="168" width="900" height="360"', 1)
    body = (svg + f'<text x="40" y="96" font-size="80">{NAME}</text>' + lines(ROLE, 100, 43, 140, 32) + lines(ABOUT, 100, 43, 172, 19, "soft")
            + lines(f"{total} contributions in the past year, flowing toward today", 100, 42, 540, 15, "soft"))
    return sheet(900, 562, label, body)


def art_panganlink():
    """A forecast: one known price line that fans out after today."""
    past = [(x, 88 + 13 * math.sin(x / 21) + 7 * math.sin(x / 9)) for x in range(0, 151, 6)]
    x0, y0 = past[-1]
    fan = {k: [(x0 + t * 10, y0 + k * 1.15 * t - 1.5 * t + 6 * math.sin(t / 2.2)) for t in range(16)] for k in range(-4, 5)}
    out = [f'<path class="ink flow" stroke-opacity=".5" d="{smooth_open(past + pts[1:])}"/>' for pts in fan.values()]
    out.append(f'<path class="ink" stroke-width="1.8" d="{smooth_open(past)}"/>')
    out.append(f'<path class="ink" stroke-opacity=".45" stroke-dasharray="2 5" d="M{x0} 8V146"/>')
    out.append('<circle class="dot" r="8"><animateMotion dur="9s" repeatCount="indefinite" '
               f'path="{smooth_open(past + fan[0][1:])}"/></circle>')
    return "".join(out)


def art_victor():
    """A voice: the same ink lines, bent into a waveform."""
    out = []
    for k in range(-4, 5):
        pts = [(x, 75 + (k / 4 or .12) * 66 * math.sin(math.pi * x / 300) ** 2 * math.cos(x / 13 + k * .12))
               for x in range(0, 301, 5)]
        lead = " lead" if k == 4 else ""
        out.append(f'<path class="voice{lead}" stroke-opacity="{1 if lead else .5}" '
                   f'style="transform-origin:150px 75px;animation-delay:-{abs(k) * .22:.2f}s" d="{smooth_open(pts)}"/>')
    return "".join(out)


def art_chesstok():
    """A closed knight's walk: every hop is a legal move."""
    walk = [(0, 0), (2, 1), (4, 2), (5, 0), (3, 1), (1, 2), (0, 0)]
    assert all({abs(a[0] - b[0]), abs(a[1] - b[1])} == {1, 2} for a, b in zip(walk, walk[1:]))
    c = 48
    out = [f'<rect x="{x * c}" y="{y * c + 3}" width="{c}" height="{c}" fill="var(--ink)" fill-opacity=".16"/>'
           for x in range(6) for y in range(3) if (x + y) % 2]
    out.append(f'<rect class="ink" y="3" width="{6 * c}" height="{3 * c}" stroke-opacity=".55"/>')
    at = [(x * c + c / 2, y * c + c / 2 + 3) for x, y in walk]
    out.append(f'<path class="ink" stroke-opacity=".45" stroke-dasharray="2 5" d="M{"L".join(f"{x} {y}" for x, y in at)}"/>')
    n = len(at) - 1
    times, xs, ys = [], [], []
    for i in range(n):                       # rest on a square, then hop
        times += [i / n, (i + .65) / n]
        xs += [at[i][0]] * 2
        ys += [at[i][1]] * 2
    times.append(1), xs.append(at[0][0]), ys.append(at[0][1])
    join = lambda v: ";".join(f"{t:.3f}".rstrip("0").rstrip(".") for t in v)
    out.append(f'<circle class="dot" r="11" cx="{at[0][0]}" cy="{at[0][1]}">' + "".join(
        f'<animate attributeName="{a}" dur="9s" repeatCount="indefinite" keyTimes="{join(times)}" values="{join(v)}"/>'
        for a, v in (("cx", xs), ("cy", ys))) + "</circle>")
    return "".join(out)


ART = {"victor": art_victor, "chesstok": art_chesstok, "panganlink": art_panganlink}


def project(key, mobile):
    title, text, made_with = PROJECTS[key]
    if mobile:
        w, h, art = 420, 330, (60, 160)
        words = f'<text x="22" y="54" font-size="38">{title}</text>' + lines(text, 44, 22, 86, 17) + lines(made_with, 60, 22, 138, 15, "soft")
    else:
        w, h, art = 900, 190, (560, 20)
        words = f'<text x="40" y="70" font-size="44">{title}</text>' + lines(text, 50, 42, 106, 19) + lines(made_with, 60, 42, 164, 15, "soft")
    return sheet(w, h, f"{title}. {text} {made_with}.", words + f'<g transform="translate{art}">{ART[key]()}</g>')


def main():
    snap = json.loads(Path(sys.argv[1]).read_text())
    snap["repos"] = [r for r in snap["repos"] if r["name"] in SHOWN]
    for mobile, suffix in ((False, ""), (True, "-mobile")):
        (HERE / f"river{suffix}.svg").write_text(hero(snap, mobile))
        for key in PROJECTS:
            (HERE / f"{key}{suffix}.svg").write_text(project(key, mobile))
    named = set(re.findall(r'<text class="label[^>]*>([^<]*)<', (HERE / "river.svg").read_text()))
    assert named <= SHOWN | {"other activity", "private work"}, f"unexpected names in the river: {named - SHOWN}"


if __name__ == "__main__":
    main()
