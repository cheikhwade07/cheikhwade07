"""Generate the animated profile banner and typing line (light + dark).

Run from the profile repo root:  python tools/make_assets.py
Writes assets/banner-{light,dark}.svg and assets/typing-{light,dark}.svg.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace"

THEMES = {
    "dark": dict(bg1="#0d1117", bg2="#161b33", fg="#f0f6fc", sub="#c9d1d9", muted="#8b949e",
                 edge="#30363d", ball="#f0f6fc", seam="#1f2328", panel="#3b82f6", panel2="#facc15",
                 shadow="#000000", type="#58a6ff", cursor="#58a6ff"),
    "light": dict(bg1="#ffffff", bg2="#eef2ff", fg="#1f2328", sub="#24292f", muted="#57606a",
                  edge="#d0d7de", ball="#ffffff", seam="#1f2328", panel="#2563eb", panel2="#facc15",
                  shadow="#1f2328", type="#0969da", cursor="#0969da"),
}

NODES = [(930, 70), (1010, 120), (1090, 60), (1150, 140), (980, 200), (1070, 195), (890, 150)]
EDGES = [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (5, 3), (0, 6), (6, 4), (1, 5)]


def banner(t: dict) -> str:
    edges = "".join(
        f'<line x1="{NODES[a][0]}" y1="{NODES[a][1]}" x2="{NODES[b][0]}" y2="{NODES[b][1]}" '
        f'stroke="{t["edge"]}" stroke-width="1.5"/>' for a, b in EDGES)
    nodes = "".join(
        f'<circle class="p" style="animation-delay:{i * 0.45:.2f}s" cx="{x}" cy="{y}" '
        f'r="{10 if i % 3 == 0 else 7}" fill="url(#acc)"/>' for i, (x, y) in enumerate(NODES))
    ball = (
        f'<circle r="13" fill="{t["ball"]}" stroke="{t["seam"]}" stroke-width="1.6"/>'
        f'<path d="M-13 0 A13 13 0 0 1 0 -13 Q-2 -4 -13 0Z" fill="{t["panel"]}"/>'
        f'<path d="M0 13 A13 13 0 0 1 -11 7 Q-1 5 0 13Z" fill="{t["panel2"]}"/>'
        f'<path d="M6 -11.5 Q2 0 11.5 6" fill="none" stroke="{t["seam"]}" stroke-width="1.3"/>'
        f'<path d="M-13 0 Q-2 -4 0 -13" fill="none" stroke="{t["seam"]}" stroke-width="1.3"/>'
        f'<path d="M-11 7 Q-1 5 0 13" fill="none" stroke="{t["seam"]}" stroke-width="1.3"/>'
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="260" viewBox="0 0 1200 260" role="img" aria-label="Seydi Cheikh Wade, ML / AI Engineering">
<style>
.p{{transform-box:fill-box;transform-origin:center;animation:pulse 3.2s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:.55;transform:scale(1)}}50%{{opacity:1;transform:scale(1.25)}}}}
.bx{{animation:bx 7s linear infinite alternate}}
@keyframes bx{{from{{transform:translateX(800px)}}to{{transform:translateX(1165px)}}}}
.by{{animation:by .7s cubic-bezier(.45,0,.9,.6) infinite alternate}}
@keyframes by{{from{{transform:translateY(40px)}}to{{transform:translateY(232px)}}}}
.spin{{transform-box:fill-box;transform-origin:center;animation:spin 1.4s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.sh{{transform-box:fill-box;transform-origin:center;animation:sh .7s cubic-bezier(.45,0,.9,.6) infinite alternate}}
@keyframes sh{{from{{opacity:.05;transform:scaleX(.5)}}to{{opacity:.3;transform:scaleX(1)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg1"]}"/><stop offset="1" stop-color="{t["bg2"]}"/></linearGradient>
<linearGradient id="acc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3b82f6"/><stop offset="1" stop-color="#a855f7"/></linearGradient>
<clipPath id="card"><rect width="1200" height="260" rx="16"/></clipPath>
</defs>
<g clip-path="url(#card)">
<rect width="1200" height="260" fill="url(#bg)"/>
<g>{edges}{nodes}</g>
<g class="bx"><ellipse class="sh" cx="0" cy="249" rx="14" ry="3" fill="{t["shadow"]}"/></g>
<g class="bx"><g class="by"><g class="spin">{ball}</g></g></g>
<text x="64" y="108" font-family="{FONT}" font-size="52" font-weight="700" fill="{t["fg"]}">Seydi Cheikh Wade</text>
<rect x="66" y="128" width="96" height="5" rx="2.5" fill="url(#acc)"/>
<text x="64" y="172" font-family="{FONT}" font-size="26" font-weight="600" fill="{t["sub"]}">ML / AI Engineering · Software Engineering @ Carleton</text>
<text x="64" y="212" font-family="{FONT}" font-size="20" fill="{t["muted"]}">RAG · Computer Vision · FastAPI · 3x Hackathon Winner</text>
</g>
</svg>
'''


PHRASES = [
    "Building RAG systems...",
    "Training vision models...",
    "Shipping FastAPI services...",
    "Spiking volleyballs 🏐",
    "Grinding Persona 🎮",
    "Reading manga 📚",
    "Looping playlists 🎧",
]
FS = 20
CW = FS * 0.6          # monospace advance per column
TYPE, HOLD, DEL, GAP = 1.3, 1.4, 0.5, 0.3
SLOT = TYPE + HOLD + DEL + GAP
X0, Y0 = 4, 26


def cols(text: str) -> list[float]:
    """Cumulative rendered width after each character (emoji ~2 columns)."""
    out, w = [], 0.0
    for ch in text:
        w += CW * (2 if ord(ch) > 0x2000 else 1)
        out.append(w)
    return out


def typing(t: dict) -> str:
    total = SLOT * len(PHRASES)
    times, widths, texts = [], [], []
    for i, phrase in enumerate(PHRASES):
        start = i * SLOT
        steps = cols(phrase)
        times.append(start)
        widths.append(0.0)
        for k, w in enumerate(steps, 1):
            times.append(start + k * TYPE / len(steps))
            widths.append(w)
        for k in range(1, len(steps) + 1):
            times.append(start + TYPE + HOLD + k * DEL / len(steps))
            widths.append(steps[-k - 1] if k < len(steps) else 0.0)
        end = start + SLOT
        if i == 0:
            vis = f'values="visible;hidden" keyTimes="0;{end / total:.5f}"'
        elif i == len(PHRASES) - 1:
            vis = f'values="hidden;visible" keyTimes="0;{start / total:.5f}"'
        else:
            vis = f'values="hidden;visible;hidden" keyTimes="0;{start / total:.5f};{end / total:.5f}"'
        safe = phrase.replace("&", "&amp;").replace("<", "&lt;")
        texts.append(
            f'<text x="{X0}" y="{Y0}" font-family="{MONO}" font-size="{FS}" fill="{t["type"]}" '
            f'clip-path="url(#reveal)" visibility="hidden">{safe}'
            f'<animate attributeName="visibility" {vis} calcMode="discrete" dur="{total:.2f}s" '
            f'repeatCount="indefinite"/></text>')
    kt = ";".join(f"{x / total:.5f}" for x in times)
    wv = ";".join(f"{w:.1f}" for w in widths)
    xv = ";".join(f"{X0 + w + 2:.1f}" for w in widths)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="36" viewBox="0 0 600 36" role="img" aria-label="Building RAG systems, training vision models, shipping FastAPI services, volleyball, Persona, manga, music">
<defs><clipPath id="reveal"><rect x="0" y="0" height="36" width="0">
<animate attributeName="width" values="{wv}" keyTimes="{kt}" calcMode="discrete" dur="{total:.2f}s" repeatCount="indefinite"/>
</rect></clipPath></defs>
{"".join(texts)}
<rect y="8" width="2.5" height="22" fill="{t["cursor"]}" x="{X0}">
<animate attributeName="x" values="{xv}" keyTimes="{kt}" calcMode="discrete" dur="{total:.2f}s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/>
</rect>
</svg>
'''


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (OUT / f"banner-{name}.svg").write_text(banner(theme), encoding="utf-8")
        (OUT / f"typing-{name}.svg").write_text(typing(theme), encoding="utf-8")
    print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
