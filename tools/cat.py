"""Black cat that walks the contribution graph and eats the green squares.

Usage: GITHUB_TOKEN=... python tools/cat.py <username>
Writes assets/cat-light.svg and assets/cat-dark.svg. Standard library only.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
THEMES = {
    "light": dict(cells=["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
                  cat="#111111", outline="none", eye="#facc15", pupil="#111111"),
    "dark": dict(cells=["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
                 cat="#0b0d10", outline="#c9d1d9", eye="#facc15", pupil="#0b0d10"),
}
CELL, PITCH, PAD, TOP = 11, 14, 10, 16
STEP, PAUSE = 0.07, 2.5   # seconds per cell, pause once everything is eaten


def fetch(user: str) -> list[list[int]]:
    query = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar"
             "{weeks{contributionDays{contributionLevel weekday}}}}}}")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"u": user}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        weeks = json.load(resp)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    grid = []
    for week in weeks:
        col = [None] * 7
        for day in week["contributionDays"]:
            col[day["weekday"]] = LEVEL[day["contributionLevel"]]
        grid.append(col)
    return grid


def center(c: int, r: int) -> tuple[float, float]:
    return PAD + c * PITCH + CELL / 2, TOP + r * PITCH + CELL / 2


def cat_sprite(t: dict) -> str:
    o = f'stroke="{t["outline"]}" stroke-width="0.8"' if t["outline"] != "none" else ""
    return (
        f'<g transform="translate(0,-4) scale(1.35)">'
        f'<path d="M-6 2 Q-13 0 -11 -8" fill="none" stroke="{t["cat"]}" stroke-width="2.6" stroke-linecap="round">'
        f'<animateTransform attributeName="transform" type="rotate" values="-14 -6 2;14 -6 2;-14 -6 2" dur="0.8s" repeatCount="indefinite"/></path>'
        f'<ellipse cx="-1" cy="3" rx="7" ry="4.6" fill="{t["cat"]}" {o}/>'
        f'<circle cx="5" cy="-3" r="5" fill="{t["cat"]}" {o}/>'
        f'<path d="M1.5 -6 L2.6 -11.5 L5.6 -7.6Z M5.6 -7.6 L8.8 -11.5 L9.4 -5.6Z" fill="{t["cat"]}" {o}/>'
        f'<ellipse cx="3.6" cy="-3.4" rx="1.3" ry="1.5" fill="{t["eye"]}"/>'
        f'<ellipse cx="7" cy="-3.4" rx="1.3" ry="1.5" fill="{t["eye"]}"/>'
        f'<rect x="3.3" y="-4.4" width="0.6" height="2" fill="{t["pupil"]}"/>'
        f'<rect x="6.7" y="-4.4" width="0.6" height="2" fill="{t["pupil"]}"/>'
        f'</g>')


def render(grid: list[list[int]], t: dict) -> str:
    route = []
    for c in range(len(grid)):
        rows = range(7) if c % 2 == 0 else range(6, -1, -1)
        route += [(c, r) for r in rows if grid[c][r] is not None]
    walk = STEP * (len(route) - 1)
    total = walk + PAUSE
    arrive = {cell: i * STEP for i, cell in enumerate(route)}
    cells = []
    for (c, r), at in arrive.items():
        x, y = PAD + c * PITCH, TOP + r * PITCH
        lvl = grid[c][r]
        fill = t["cells"][lvl]
        anim = ""
        if lvl:
            anim = (f'<animate attributeName="fill" values="{fill};{t["cells"][0]}" '
                    f'keyTimes="0;{max(at, 0.001) / total:.5f}" calcMode="discrete" '
                    f'dur="{total:.2f}s" repeatCount="indefinite"/>')
        cells.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{fill}">{anim}</rect>')
    path = "M" + " L".join("{:.1f} {:.1f}".format(*center(c, r)) for c, r in route)
    width = PAD * 2 + len(grid) * PITCH - (PITCH - CELL)
    height = TOP + 7 * PITCH + PAD
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="A black cat eating the contribution graph">
{"".join(cells)}
<g>{cat_sprite(t)}
<animateMotion path="{path}" keyPoints="0;1;1" keyTimes="0;{walk / total:.5f};1" calcMode="linear" dur="{total:.2f}s" repeatCount="indefinite"/>
</g>
</svg>
'''


if __name__ == "__main__":
    data = fetch(sys.argv[1])
    OUT.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (OUT / f"cat-{name}.svg").write_text(render(data, theme), encoding="utf-8")
    print("cat: rendered", len(data), "weeks")
