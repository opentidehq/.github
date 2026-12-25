"""Draws the README pictures: the terminal, the chain of files, and the platform tiles.

    python3 assets/readme/pictures.py --fonts ../explorer/lib/fonts --icons ../website/public/icons/platforms

Needs fonttools and brotli. The terminal and the files are the ones opentide.org shows, from a real
run: the output in ``TERMINAL`` is opentide 1.5.2's own, colours included.
"""

from __future__ import annotations

import argparse
import base64
import re
from pathlib import Path

from common import BLUE, HERE, SVG, YELLOW, Type

INK, MUTED, CODE = "#e4e7ee", "#939aa8", "#0a0a0b"
#: The colours of opentide.org's terminal and code.
COLOUR = {
    "r": "#ff7d7d", "g": "#7ee6a0", "b": "#7ab8ff", "m": "#ff7ab8", "c": "#79d0ff", "y": YELLOW, "d": MUTED,
    "w": "#ffffff", "k": "#7ab8ff", "s": "#a8e06c", "n": "#ffb054", "f": "#4fe3c1",
}

#: ``{r:text}`` is in a colour. ``$`` opens a command, typed; ``#`` a comment, typed.
TERMINAL = """\
$ opentide validate --strict
{r:error[kql_type_mismatch]}{w:: `>` is not defined for `Reads`, a long column; Kusto rejects the query}
   {b:╭─▶} objects/rules/ci-key-used-outside-ci.yaml:48:21
{b:   │}
{b:47 │}           {m:by} UserIdentityUserName, SourceIpAddress
{b:48 │}       {m:|} {m:where} Reads {m:>} {g:"3"}
{b:   │}                     {r:━}
{b:   │}
   {b:╰─} {c:help:} the KQL reference: https://learn.microsoft.com/kusto/query/

{r:✗} 1 error in 1 file · 4 objects checked · 2 queries · 0.1s
{c:→} {w:opentide explain kql_type_mismatch}{d: · how to fix it}
{c:→} {w:opentide validate --strict}{d: · check again}

# fixed in the rule: Reads > 3
$ opentide validate --strict
{g:✓} 4 objects valid · 2 queries · 0.1s"""

THREAT = """\
{k:name}: {s:Poisoned npm package in CI}
{k:metadata}:
  {k:uuid}: {y:d4b39dc3…}
{k:threat}:
  {k:severity}: {n:Significant incident}
  {k:surface}:
    {d:…}
    - {s:Application::Development::}
      {s:CI/CD::GitHub Actions}
  {k:mitre_attack}:
    - {n:T1195.001}
    - {n:T1552.001}"""

OBJECTIVE = """\
{k:name}: {s:Stolen CI key in use}
{k:metadata}:
  {k:uuid}: {y:be112263…}
{k:objective}:
  {k:priority}: {n:High}
  {k:threats}:
    - {y:d4b39dc3…}
    {d:…}
  {k:signals}:
    - {k:name}: {s:Secrets read}
        {s:from outside CI}
      {k:severity}: {n:High}"""

RULE = """\
{k:name}: {s:CI key used outside CI}
{k:severity}: {n:High}
{k:detection_model}: {y:be112263…}
{k:configurations}:
  {k:sentinel}:
    {k:query}: {m:|}
      {f:AWSCloudTrail}
      {d:…}
      {m:|} {m:where} Reads {m:>} {n:3}
  {k:splunk}:
    {k:query}: {m:|}
      {k:index}{m:=}{s:aws} {d:…}"""

#: The tile: file, icon, name. The names are the products', the marks their owners'.
PLATFORMS = [
    ("sentinel", "sentinel.svg", "Microsoft Sentinel"),
    ("microsoft-defender", "defender.svg", "Microsoft Defender"),
    ("splunk", "splunk.svg", "Splunk"),
    ("elastic", "elastic.svg", "Elastic Security"),
    ("crowdstrike", "crowdstrike.svg", "CrowdStrike Falcon"),
    ("sentinel-one", "sentinelone.svg", "SentinelOne"),
    ("google-secops", "google-secops.svg", "Google SecOps"),
    ("datadog", "datadog.svg", "Datadog Cloud SIEM"),
    ("sysdig", "falco.svg", "Sysdig Secure"),
    ("carbon-black-cloud", "carbon-black.svg", "Carbon Black Cloud"),
    ("harfanglab", "harfanglab.png", "HarfangLab"),
    ("graylog", "graylog.svg", "Graylog"),
    ("exabeam", "exabeam.png", "Exabeam"),
    ("bitdefender", "bitdefender.svg", "Bitdefender GravityZone"),
]


class Mono:
    """Monospaced text, each letter drawn once and reused."""

    #: What the font lacks, in the cell: a stroke's path, on a grid of 60 by 100 with the baseline at 76.
    DRAWN = {
        "│": "M30-16V116", "╭": "M30 116V62Q30 50 42 50H60", "╰": "M30-16V38Q30 50 42 50H60", "─": "M0 50H60",
        "━": "M2 40H58", "✓": "M6 52L22 70L54 26", "✗": "M10 26L50 70M50 26L10 70",
        "→": "M4 50H54M36 32L54 50L36 68", "▶": "M8 26L54 50L8 74Z",
    }

    def __init__(self, fonts: Path, size: float) -> None:
        self.type, self.size = Type(fonts / "jetbrains-mono-latin-wght-normal.woff2", wght=450), size
        self.cell = self.type.width("m", size)
        self.used: dict[str, str] = {}

    def letter(self, c: str) -> str:
        key = f"u{ord(c):x}"
        if c in self.DRAWN:
            s = self.size / 100
            fill = "currentColor" if c == "▶" else "none"
            heavy = 11 if c in "━✓✗→" else 7
            self.used[key] = (
                f'<path id="{key}" transform="scale({self.cell / 60:.4f} {s:.4f}) translate(0 -76)" fill="{fill}" '
                f'stroke="currentColor" stroke-width="{heavy}" d="{self.DRAWN[c]}"/>'
            )
        else:
            self.used[key] = f'<path id="{key}" fill="currentColor" d="{self.type.outline(c, 0, 0, self.size)}"/>'
        return key

    def line(self, text: str, x: float, y: float, ink: str = INK) -> str:
        out = ""
        for colour, marked, plain in re.findall(r"\{([a-z]):((?:[^}])*)\}|([^{]+)", text):
            letters = ""
            for c in marked or plain:
                if c != " ":
                    letters += f'<use href="#{self.letter(c)}" x="{x:.1f}" y="{y:.1f}"/>'
                x += self.cell
            if letters:
                out += f'<g color="{COLOUR[colour] if colour else ink}">{letters}</g>'
        return out

    def defs(self) -> str:
        return f"<defs>{''.join(v for _, v in sorted(self.used.items()))}</defs>"


def terminal(fonts: Path) -> str:
    mono, lead, left, top = Mono(fonts, 20.4), 32, 44, 62
    lines = TERMINAL.split("\n")
    height = top + lead * (len(lines) - 1) + 42
    body, style, clock = "", "", 0.6
    width = 1280 - 2 * left
    for i, line in enumerate(lines):
        y = top + i * lead
        if not line:
            continue
        if line[0] in "$#":
            typed = line[2:] if line[0] == "$" else line
            shown = f"{{y:$}} {{w:{typed}}}" if line[0] == "$" else f"{{d:{typed}}}"
            start = 2 if line[0] == "$" else 0
            clock += 0.9 if i else 0
            seconds = len(typed) * 0.045
            # A command is uncovered letter by letter, as someone types it.
            style += (
                f"#l{i}{{animation:s .01s {clock:.2f}s both}}"
                f"#c{i}{{transform:scaleX(0);transform-origin:{left}px 0;"
                f"animation:t {seconds:.2f}s {clock + 0.35:.2f}s steps({len(typed)}) both}}"
            )
            covered = left + start * mono.cell
            body += (
                f'<g id="l{i}">{mono.line(shown[:5] if start else "", left, y)}'
                f'<clipPath id="k{i}"><rect id="c{i}" x="{left}" y="{y - 24}" width="{covered - left + len(typed) * mono.cell:.1f}" '
                f'height="34"/></clipPath><g clip-path="url(#k{i})">{mono.line(shown, left, y)}</g></g>'
            )
            clock += 0.35 + seconds + 0.35
        else:
            style += f"#l{i}{{animation:s .01s {clock:.2f}s both}}"
            body += f'<g id="l{i}">{mono.line(line, left, y)}</g>'
            if i + 1 < len(lines) and not lines[i + 1]:
                clock += 0.25
        if i == 12:
            clock += 1.6
    assert max(len(re.sub(r"\{\w:|\}", "", line)) for line in lines) * mono.cell <= width
    label = (
        "opentide validate --strict finds a type error in a rule's KQL query, at its line and column, "
        "and says how to fix it. After the fix, the same command passes."
    )
    motion = (
        "@media (prefers-reduced-motion:no-preference){@keyframes s{from{opacity:0}to{opacity:1}}"
        f"@keyframes t{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}{style}}}"
    ).replace("transform:scaleX(0);transform-origin", "transform-origin")
    return SVG.format(
        w=1280, h=height, label=label, style=motion,
        body=f'{mono.defs()}<rect width="1280" height="{height}" rx="16" fill="{CODE}"/>{body}',
    )


def chain(fonts: Path) -> str:
    """Three files and the ids that tie them: a threat, the objective that covers it, the rule."""
    mono = Mono(fonts, 17.2)
    head = Type(fonts / "geist-latin-wght-normal.woff2", wght=600)
    text = Type(fonts / "geist-latin-wght-normal.woff2", wght=450)
    panel, gap, left, top, lead = 372, 34, 48, 138, 27
    height = top + lead * 12 + 64
    body = ""
    columns = [
        ("Threat", "what an attacker does", THREAT),
        ("Objective", "what to detect about it", OBJECTIVE),
        ("Rule", "the query on each platform", RULE),
    ]
    ends: dict[tuple[int, int], tuple[float, float]] = {}
    for i, (title, note, yaml) in enumerate(columns):
        x = left + i * (panel + gap)
        body += head.path(title, x, 62, 32, -0.035) + text.path(note, x, 94, 21, -0.015, "#aebcff")
        body += f'<rect x="{x}" y="{top - 22}" width="{panel}" height="{lead * 12 + 48}" rx="12" fill="{CODE}"/>'
        for n, line in enumerate(yaml.split("\n")):
            y = top + 20 + n * lead
            plain = re.sub(r"\{\w:|\}", "", line)
            assert len(plain) * mono.cell <= panel - 40, plain
            if "{y:" in line:
                named = plain.lstrip().startswith("uuid")
                at = plain.index(re.search(r"\{y:([^}]*)\}", line)[1]) if named else len(plain) - len(plain.lstrip())
                start = x + 20 + at * mono.cell
                stop = x + 20 + len(plain) * mono.cell
                ends[i, n] = (start, stop)
                # An id is marked where the file declares it; a line that points to one, whole.
                line = line.replace("{y:", "{q:") if named else f"{' ' * at}{{q:{plain.lstrip()}}}"
                body += f'<rect x="{start - 6:.1f}" y="{y - 19}" width="{stop - start + 12:.1f}" height="26" rx="4" fill="{YELLOW}"/>'
            COLOUR["q"] = BLUE
            body += mono.line(line, x + 20, y)
    links = ""
    for (a, an), (b, bn) in [((0, 2), (1, 6)), ((1, 2), (2, 2))]:
        x1, y1 = ends[a, an][1] + 6, top + 20 + an * lead - 6
        x2, y2 = ends[b, bn][0] - 6, top + 20 + bn * lead - 6
        # Out of the id, down the space between the two files, into the id that names it.
        mid = left + b * (panel + gap) - gap / 2
        r = 8
        bend = f"H{mid - r}Q{mid} {y1} {mid} {y1 + r}V{y2 - r}Q{mid} {y2} {mid + r} {y2}H{x2:.0f}" if y2 - y1 > 2 * r else f"H{x2:.0f}"
        links += f'<path d="M{x1:.0f} {y1}{bend}"/>'
    body += f'<g fill="none" stroke="{YELLOW}" stroke-width="2.5">{links}</g>'
    label = (
        "Three YAML files. A threat, Poisoned npm package in CI. The objective Stolen CI key in use, which names "
        "the threat's id. The rule CI key used outside CI, which names the objective's id and has a query for "
        "Microsoft Sentinel and one for Splunk."
    )
    return SVG.format(
        w=1280, h=height, label=label, style="",
        body=f'{mono.defs()}<rect width="1280" height="{height}" rx="16" fill="{BLUE}"/>{body}',
    )


def tile(icon: Path, name: str, fonts: Path) -> str:
    """A platform's mark and name on white, so that it reads on a light page and on a dark one."""
    geist = Type(fonts / "geist-latin-wght-normal.woff2", wght=550)
    data = base64.b64encode(icon.read_bytes()).decode()
    kind = "image/png" if icon.suffix == ".png" else "image/svg+xml"
    # Splunk's mark is its name.
    wordmark = name == "Splunk"
    width = 104 if wordmark else round(50 + geist.width(name, 17, -0.02) + 16)
    place = 'x="14" y="-16" width="76" height="76"' if wordmark else 'x="14" y="10" width="24" height="24"'
    words = "" if wordmark else geist.path(name, 50, 28, 17, -0.02, BLUE)
    return SVG.format(
        w=width, h=44, label=name, style="",
        body=f'<rect x=".5" y=".5" width="{width - 1}" height="43" rx="8" fill="#fff" stroke="#d3dbf5"/>'
        f'<image href="data:{kind};base64,{data}" {place}/>{words}',
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--fonts", type=Path, required=True)
    parser.add_argument("--icons", type=Path, required=True)
    options = parser.parse_args()
    (HERE / "terminal.svg").write_text(terminal(options.fonts), encoding="utf-8")
    (HERE / "chain.svg").write_text(chain(options.fonts), encoding="utf-8")
    (HERE / "platforms").mkdir(exist_ok=True)
    for file, icon, name in PLATFORMS:
        (HERE / "platforms" / f"{file}.svg").write_text(tile(options.icons / icon, name, options.fonts), encoding="utf-8")
