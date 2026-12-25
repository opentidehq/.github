"""Draws the README banners: the opentide logo, one sentence, and the current with threats in it.

    python3 assets/readme/banners.py --fonts ../explorer/lib/fonts

Needs fonttools and brotli. ``--fonts`` is a folder with Geist and JetBrains Mono (the explorer and
the website vendor both). Text is drawn as outlines, since a README picture cannot load a font.

Every stroke of the current is an event. A threat is events that circle: red, then yellow once it is
caught. The motion is CSS inside the SVG, and stops for people who ask for reduced motion.
"""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

from common import BLUE, HERE, RED, SVG, YELLOW, Type

W, H = 1280, 360

#: name: (the two lines, the repository's name beside the logo, seed, the vortices as x, y, spin).
#: In a line, ``*word*`` is yellow and ``_word_`` is red.
BANNERS: dict[str, tuple[tuple[str, str], str, int, list[tuple[int, int, int]]]] = {
    "opentide": (
        ("Detection at *machine speed*.", "People above the loop."), "", 7,
        [(905, 128, 1), (1165, 205, -1), (985, 300, 1)],
    ),
    "profile": (
        ("*Catch* the _threats_", "in a sea of events."), "", 11,
        [(790, 110, 1), (1010, 240, -1), (1180, 105, 1)],
    ),
    "specifications": (
        ("One specification", "for *every detection*."), "specifications", 23,
        [(850, 245, -1), (1100, 130, 1)],
    ),
    "library": (
        ("Threats and detections,", "*open to everyone*."), "library", 31,
        [(880, 100, 1), (1010, 285, 1), (1185, 150, -1)],
    ),
    "explorer": (
        ("See what you *detect*,", "and what you _miss_."), "explorer", 43,
        [(840, 130, 1), (1075, 255, -1), (1200, 80, 1)],
    ),
    "skills": (
        ("Detection engineering", "for your *coding agent*."), "skills", 59,
        [(900, 235, -1), (1140, 140, 1)],
    ),
    "vscode-extension": (
        ("The detection workbench", "in *your editor*."), "for VS Code", 61,
        [(925, 120, 1), (1130, 255, -1)],
    ),
    "language-server": (
        ("Every query checked", "*as you type*."), "language server", 71,
        [(840, 240, -1), (1090, 120, 1)],
    ),
    "website": (
        ("The source of", "*opentide.org*."), "website", 83,
        [(760, 240, -1), (960, 110, 1), (1180, 230, -1)],
    ),
    "presentations": (
        ("Talks, decks", "and *workshops*."), "presentations", 97,
        [(760, 130, 1), (1000, 260, -1), (1190, 120, 1)],
    ),
}

STYLE = f"""
.e{{fill:none;stroke-linecap:round;stroke:#93a2ff}}
.t{{fill:none;stroke-linecap:round;stroke:{RED};stroke-width:1.9}}
.c{{stroke:{YELLOW}}}
@media (prefers-reduced-motion:no-preference){{
.e,.t path{{animation:f 6s linear infinite}}
.t{{animation:k 18s linear infinite}}
@keyframes f{{to{{stroke-dashoffset:var(--p)}}}}
@keyframes k{{0%,38%{{stroke:{RED}}}44%,90%{{stroke:{YELLOW}}}96%,to{{stroke:{RED}}}}}
}}"""


def flow(x: float, y: float, eddies: list[tuple[int, int, int]], phase: float) -> tuple[float, float]:
    """The current at a point: rightwards with a swell, turned by each eddy near it."""
    u, v = 1.0, 0.22 * math.sin(x / 150 + phase) + 0.12 * math.sin(y / 60 + x / 260)
    for ex, ey, spin in eddies:
        dx, dy = x - ex, y - ey
        r2 = dx * dx + dy * dy
        pull = 2.9 * math.exp(-r2 / (2 * 62**2)) / 40
        u += -dy * pull * spin
        v += dx * pull * spin
    n = math.hypot(u, v) or 1
    return u / n, v / n


def trace(x: float, y: float, length: float, field) -> list[tuple[float, float]]:
    points, step = [(x, y)], 5.0
    for _ in range(int(length / step)):
        u, v = field(x, y)
        mx, my = x + u * step / 2, y + v * step / 2
        u, v = field(mx, my)
        x, y = x + u * step, y + v * step
        points.append((x, y))
    return points


def smooth(points: list[tuple[float, float]]) -> str:
    """A path through every fourth point, relative and to a whole tenth, so the file stays small."""
    kept = points[::4]
    out, (px, py) = f"M{kept[0][0]:.0f} {kept[0][1]:.0f}", kept[0]
    px, py = round(px), round(py)
    for i in range(1, len(kept)):
        a, b = kept[i - 1], kept[i]
        # The curve's control point is the traced point halfway: the path keeps the bend.
        m = points[i * 4 - 2]
        cx, cy = 2 * m[0] - (a[0] + b[0]) / 2, 2 * m[1] - (a[1] + b[1]) / 2
        q = [round(cx - px), round(cy - py), round(b[0] - px), round(b[1] - py)]
        out += "q" + " ".join(map(str, q)).replace(" -", "-")
        px, py = px + q[2], py + q[3]
    return out


def ring(x: float, y: float, r: float, start: float, spin: int) -> str:
    sx, sy = x + r * math.cos(start), y + r * math.sin(start)
    ex, ey = x - r * math.cos(start), y - r * math.sin(start)
    sweep = 1 if spin > 0 else 0
    return f"M{sx:.1f} {sy:.1f}A{r:.1f} {r:.1f} 0 0 {sweep} {ex:.1f} {ey:.1f}A{r:.1f} {r:.1f} 0 0 {sweep} {sx:.1f} {sy:.1f}"


def water(seed: int, eddies: list[tuple[int, int, int]], text_end: float) -> str:
    rng = random.Random(seed)
    phase = rng.random() * 6

    def field(x: float, y: float) -> tuple[float, float]:
        return flow(x, y, eddies, phase)

    # The current: lines of the flow, dashed, whose dashes move along them. Paths share a dash
    # pattern in groups, so a browser animates a few dozen elements and not thousands.
    groups: dict[tuple[int, int], list[str]] = {}
    for _ in range(900):
        x, y = rng.uniform(-60, W), rng.uniform(-10, H + 10)
        shown = (x - text_end + 190) / 260
        if rng.random() > max(0.0, min(1.0, shown)):
            continue
        near = min(math.hypot(x - ex, y - ey) for ex, ey, _ in eddies)
        light = 0 if shown < 0.9 else 1 if near > 120 else 2
        groups.setdefault((light, rng.randrange(7)), []).append(smooth(trace(x, y, rng.uniform(90, 230), field)))
    out = []
    for (light, k), paths in sorted(groups.items()):
        dash = [(9, 17), (15, 24), (6, 13), (12, 31), (18, 21), (8, 26), (13, 15)][k]
        period = sum(dash)
        width, opacity = [(1.1, 0.42), (1.2, 0.62), (1.3, 0.9)][light]
        turns = 3 + k % 3
        out.append(
            f'<path class="e" stroke-width="{width}" opacity="{opacity}" stroke-dasharray="{dash[0]} {dash[1]}" '
            f'style="--p:-{period * turns}px" d="{"".join(paths)}"/>'
        )
    # The threats: events that circle, with the arm of the current each one drags in.
    for i, (ex, ey, spin) in enumerate(eddies):
        parts = []
        for j in range(15):
            r = 5 + j * 3.4 + rng.uniform(-1, 1)
            around = 2 * math.pi * r
            count = max(2, round(around / rng.uniform(17, 30)))
            period = around / count
            dash = min(period * 0.5, rng.uniform(6, 11))
            turns = max(1, round(150 / period)) * rng.choice((1, 1, 2)) if j > 3 else 2
            parts.append(
                f'<path stroke-dasharray="{dash:.2f} {period - dash:.2f}" style="--p:-{period * turns:.2f}px" '
                f'opacity="{1 - j * 0.045:.2f}" d="{ring(ex, ey, r, rng.uniform(0, 6.28), spin)}"/>'
            )
        arm = []
        for _ in range(26):
            a = rng.uniform(2.4, 4.4) * (1 if spin > 0 else -1)
            r = rng.uniform(46, 66)
            arm.append(smooth(trace(ex + r * math.cos(a), ey + r * math.sin(a), rng.uniform(50, 130), field)))
        parts.append(f'<path stroke-dasharray="10 19" style="--p:-87px" stroke-width="1.5" d="{"".join(arm)}"/>')
        caught = " c" if i == 0 else ""
        out.append(f'<g class="t{caught}" style="animation-delay:-{4.5 - i * 2}s">{"".join(parts)}</g>')
    return "".join(out)


def banner(name: str, fonts: Path) -> str:
    lines, repository, seed, eddies = BANNERS[name]
    geist = Type(fonts / "geist-latin-wght-normal.woff2", wght=620)
    small = Type(fonts / "geist-latin-wght-normal.woff2", wght=500)
    size = 66
    longest = max(geist.width(line.replace("*", "").replace("_", ""), size, -0.045) for line in lines)
    if longest > 700:
        size = size * 700 / longest
        longest = 700
    text = ""
    for i, line in enumerate(lines):
        text += geist.marked(line, 64, 226 + i * size * 1.08, size, -0.045)
    logo = (HERE.parent / "svg" / "logo-inverse.svg").read_text(encoding="utf-8")
    logo = logo[logo.index("<rect") : logo.rindex("</svg>")]
    scale = 60 / 144
    head = f'<g transform="translate(64 56) scale({scale:.5f})">{logo}</g>'
    if repository:
        head += small.path(repository, 64 + 424.35 * scale + 18, 95.5, 27, -0.02, "#ffffff")
    label = " ".join(lines).replace("*", "").replace("_", "")
    title = f"opentide {repository}".strip()
    return SVG.format(
        w=W, h=H, label=f"{title}: {label}", style=STYLE,
        body=f'<clipPath id="r"><rect width="{W}" height="{H}" rx="16"/></clipPath><g clip-path="url(#r)">'
        f'<path fill="{BLUE}" d="M0 0h{W}v{H}H0z"/>{water(seed, eddies, 64 + longest)}{head}{text}</g>',
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--fonts", type=Path, required=True)
    parser.add_argument("names", nargs="*", default=sorted(BANNERS))
    options = parser.parse_args()
    for name in options.names:
        target = HERE / f"{name}.svg"
        target.write_text(banner(name, options.fonts), encoding="utf-8")
        print(f"{target.name}: {target.stat().st_size / 1024:.0f} KB")
