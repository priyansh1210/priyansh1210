"""Generate themed SVG project cards + header for the GitHub profile README."""
import math
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

FONT = "'Segoe UI', Inter, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'Cascadia Code', 'JetBrains Mono', Consolas, 'Courier New', monospace"
W, H = 880, 480


def wrap(text, n):
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    lines.append(cur)
    return lines


def chips(items, accent, y=392):
    x, out = 48, []
    for t in items:
        w = int(len(t) * 10.6 + 32)
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="38" rx="19" fill="#ffffff" fill-opacity="0.07" '
            f'stroke="{accent}" stroke-opacity="0.45"/>'
            f'<text x="{x + w / 2}" y="{y + 25}" text-anchor="middle" font-family="{FONT}" font-size="19" '
            f'font-weight="500" fill="#f1f5f9">{escape(t)}</text>'
        )
        x += w + 12
    return "".join(out)


def card(slug, title, category, tagline, tech, c0, c1, accent, motif):
    lines = wrap(tagline, 31)
    tag = "".join(
        f'<text x="48" y="{202 + i * 37}" font-family="{FONT}" font-size="27" fill="#e2e8f0" fill-opacity="0.88">'
        f"{escape(l)}</text>"
        for i, l in enumerate(lines)
    )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}: {escape(tagline)}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/>
  </linearGradient>
  <radialGradient id="glow" cx="0.78" cy="0.45" r="0.55">
    <stop offset="0" stop-color="{accent}" stop-opacity="0.28"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/>
  </radialGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1.3" fill="#ffffff" fill-opacity="0.07"/>
  </pattern>
  <clipPath id="clip"><rect width="{W}" height="{H}" rx="22"/></clipPath>
</defs>
<g clip-path="url(#clip)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" fill="url(#dots)"/>
  <rect width="{W}" height="{H}" fill="url(#glow)"/>
  <g>{motif(accent)}</g>
  <rect x="0" y="0" width="6" height="{H}" fill="{accent}"/>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="#ffffff" stroke-opacity="0.10"/>
<text x="48" y="78" font-family="{FONT}" font-size="18" font-weight="600" letter-spacing="3" fill="{accent}">{escape(category)}</text>
<text x="48" y="142" font-family="{FONT}" font-size="54" font-weight="700" fill="#ffffff">{escape(title)}</text>
{tag}
{chips(tech, accent)}
</svg>'''
    (OUT / f"{slug}.svg").write_text(svg, encoding="utf-8")


# ---------- motifs (drawn on the right side, x ~ 540..860) ----------

def m_nexo(a):
    bars = "".join(
        f'<rect x="{600 + i * 34}" y="{360 - h}" width="20" height="{h}" rx="4" fill="{a}" fill-opacity="{0.25 + i * 0.07}"/>'
        for i, h in enumerate([60, 95, 80, 130, 115, 170, 150])
    )
    pts = [(610, 250), (644, 222), (678, 236), (712, 190), (746, 204), (780, 150), (814, 128)]
    line = " ".join(f"{x},{y}" for x, y in pts)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#ffffff" stroke="{a}" stroke-width="3"/>' for x, y in pts)
    rows = "".join(
        f'<rect x="600" y="{72 + i * 22}" width="{180 - i * 30}" height="10" rx="5" fill="#ffffff" fill-opacity="0.14"/>'
        f'<circle cx="{820}" cy="{77 + i * 22}" r="5" fill="{a}" fill-opacity="{0.9 - i * 0.25}"/>'
        for i in range(3)
    )
    return (f'<rect x="575" y="50" width="275" height="335" rx="18" fill="#ffffff" fill-opacity="0.04" stroke="{a}" stroke-opacity="0.25"/>'
            f'{rows}{bars}<polyline points="{line}" fill="none" stroke="#ffffff" stroke-opacity="0.85" stroke-width="3" stroke-linejoin="round"/>{dots}')


def m_indicium(a):
    lines = []
    widths = [190, 160, 200, 120, 185, 150, 195, 110, 170]
    for i, w in enumerate(widths):
        y = 112 + i * 28
        if i == 4:
            lines.append(f'<rect x="618" y="{y - 9}" width="{w + 14}" height="22" rx="4" fill="{a}" fill-opacity="0.35"/>')
        lines.append(f'<rect x="625" y="{y}" width="{w}" height="7" rx="3.5" fill="#ffffff" fill-opacity="{0.55 if i == 4 else 0.16}"/>')
    checks = "".join(
        f'<circle cx="572" cy="{140 + i * 62}" r="15" fill="{a}" fill-opacity="0.18" stroke="{a}" stroke-opacity="0.8" stroke-width="2"/>'
        f'<path d="M564 {140 + i * 62} l6 6 l11 -12" fill="none" stroke="#ffffff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" stroke-opacity="{0.9 if i < 2 else 0.25}"/>'
        for i in range(4)
    )
    cross = f'<path d="M808 62 h14 v14 h14 v14 h-14 v14 h-14 v-14 h-14 v-14 h14 z" fill="{a}" fill-opacity="0.55"/>'
    return (f'<rect x="603" y="78" width="235" height="300" rx="14" fill="#ffffff" fill-opacity="0.06" stroke="#ffffff" stroke-opacity="0.14"/>'
            f'{"".join(lines)}{checks}{cross}')


def m_cursora(a):
    text = "".join(
        f'<rect x="{592}" y="{150 + i * 26}" width="{w}" height="8" rx="4" fill="#ffffff" fill-opacity="0.16"/>'
        for i, w in enumerate([220, 190, 235, 170, 205])
    )
    sel = (f'<rect x="640" y="168" width="182" height="24" rx="3" fill="{a}" fill-opacity="0.45"/>'
           f'<rect x="586" y="194" width="140" height="24" rx="3" fill="{a}" fill-opacity="0.45"/>')
    cursor = (f'<path d="M738 222 l0 46 l11 -10 l9 21 l8 -4 l-9 -20 l15 -1 z" fill="#ffffff" stroke="#111" stroke-width="2" stroke-linejoin="round"/>')
    popup = (f'<rect x="642" y="296" width="200" height="74" rx="12" fill="#0b0b0f" fill-opacity="0.85" stroke="{a}" stroke-opacity="0.7"/>'
             f'<rect x="658" y="312" width="52" height="24" rx="5" fill="none" stroke="#ffffff" stroke-opacity="0.6"/>'
             f'<text x="684" y="329" text-anchor="middle" font-family="{FONT}" font-size="13" fill="#fff">Ctrl</text>'
             f'<text x="720" y="329" font-family="{FONT}" font-size="15" fill="#fff" fill-opacity="0.7">+</text>'
             f'<rect x="734" y="312" width="28" height="24" rx="5" fill="none" stroke="#ffffff" stroke-opacity="0.6"/>'
             f'<text x="748" y="329" text-anchor="middle" font-family="{FONT}" font-size="13" fill="#fff">G</text>'
             f'<rect x="658" y="347" width="150" height="8" rx="4" fill="{a}" fill-opacity="0.6"/>')
    window = (f'<rect x="570" y="92" width="275" height="190" rx="12" fill="#ffffff" fill-opacity="0.05" stroke="#ffffff" stroke-opacity="0.16"/>'
              f'<line x1="570" y1="124" x2="845" y2="124" stroke="#ffffff" stroke-opacity="0.12"/>'
              + "".join(f'<circle cx="{590 + i * 18}" cy="108" r="5" fill="#ffffff" fill-opacity="0.3"/>' for i in range(3)))
    return window + text + sel + cursor + popup


def m_roleradar(a):
    cx, cy = 715, 235
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{a}" stroke-opacity="{0.35 - i * 0.07}" stroke-width="1.5"/>' for i, r in enumerate([55, 105, 155]))
    cross = (f'<line x1="{cx - 170}" y1="{cy}" x2="{cx + 170}" y2="{cy}" stroke="{a}" stroke-opacity="0.18"/>'
             f'<line x1="{cx}" y1="{cy - 170}" x2="{cx}" y2="{cy + 170}" stroke="{a}" stroke-opacity="0.18"/>')
    r = 155
    x2, y2 = cx + r * math.cos(math.radians(-50)), cy + r * math.sin(math.radians(-50))
    sweep = (f'<defs><linearGradient id="sw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a}" stop-opacity="0"/>'
             f'<stop offset="1" stop-color="{a}" stop-opacity="0.45"/></linearGradient></defs>'
             f'<g><path d="M{cx} {cy} L{cx + r} {cy} A{r} {r} 0 0 0 {x2:.1f} {y2:.1f} Z" fill="url(#sw)"/>'
             f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="-360 {cx} {cy}" dur="7s" repeatCount="indefinite"/></g>')
    blips = "".join(
        f'<circle cx="{bx}" cy="{by}" r="6" fill="{a}"><animate attributeName="fill-opacity" values="1;0.25;1" dur="{d}s" repeatCount="indefinite"/></circle>'
        for bx, by, d in [(770, 170, 2.2), (650, 290, 3.1), (800, 300, 2.7), (690, 140, 3.6), (610, 200, 2.9)]
    )
    return rings + cross + sweep + blips + f'<circle cx="{cx}" cy="{cy}" r="5" fill="#fff"/>'


def hexagon(cx, cy, r):
    pts = " ".join(f"{cx + r * math.cos(math.radians(60 * k + 30)):.1f},{cy + r * math.sin(math.radians(60 * k + 30)):.1f}" for k in range(6))
    return pts


def m_threat(a):
    hexes = []
    for row in range(6):
        for col in range(6):
            cx = 560 + col * 56 + (28 if row % 2 else 0)
            cy = 40 + row * 48
            hexes.append(f'<polygon points="{hexagon(cx, cy, 30)}" fill="none" stroke="{a}" stroke-opacity="0.13"/>')
    hexes.append(f'<polygon points="{hexagon(728, 184, 30)}" fill="{a}" fill-opacity="0.22" stroke="{a}" stroke-opacity="0.6"/>')
    shield = (f'<path d="M715 110 l90 32 v70 c0 62 -40 104 -90 124 c-50 -20 -90 -62 -90 -124 v-70 z" fill="{a}" fill-opacity="0.12" stroke="{a}" stroke-width="3" stroke-opacity="0.9"/>'
              f'<rect x="690" y="218" width="50" height="40" rx="6" fill="none" stroke="#fff" stroke-width="3"/>'
              f'<path d="M700 218 v-14 a15 15 0 0 1 30 0 v14" fill="none" stroke="#fff" stroke-width="3"/>'
              f'<circle cx="715" cy="238" r="5" fill="#fff"/>')
    term = "".join(
        f'<text x="600" y="{392 + i * 22}" font-family="{MONO}" font-size="14" fill="{a}" fill-opacity="{0.75 - i * 0.2}">{escape(t)}</text>'
        for i, t in enumerate(["$ threatlab run --defence on", "blocked  ✓  canary intact"])
    )
    return "".join(hexes) + shield + term


def m_pehleaap(a):
    out = []
    for i in range(24):
        x = 560 + i * 12
        if 11 <= i <= 13:
            out.append(f'<rect x="{x}" y="232" width="6" height="6" rx="3" fill="#ffffff" fill-opacity="0.3"/>')
            continue
        base = 30 + 90 * abs(math.sin(i * 0.9)) * (0.5 + 0.5 * math.sin(i * 0.37))
        h1, h2 = max(14, base), max(14, base * 0.45)
        col = a if i < 11 else "#ffffff"
        op = 0.9 if i < 11 else 0.55
        d = 0.9 + (i % 5) * 0.17
        out.append(
            f'<rect x="{x}" y="{235 - h1 / 2:.1f}" width="6" height="{h1:.1f}" rx="3" fill="{col}" fill-opacity="{op}">'
            f'<animate attributeName="height" values="{h1:.1f};{h2:.1f};{h1:.1f}" dur="{d:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{235 - h1 / 2:.1f};{235 - h2 / 2:.1f};{235 - h1 / 2:.1f}" dur="{d:.2f}s" repeatCount="indefinite"/></rect>'
        )
    labels = (f'<text x="580" y="350" font-family="{FONT}" font-size="15" fill="{a}" letter-spacing="2">CALLER</text>'
              f'<text x="720" y="350" font-family="{FONT}" font-size="15" fill="#ffffff" fill-opacity="0.6" letter-spacing="2">AGENT</text>'
              f'<line x1="700" y1="150" x2="700" y2="320" stroke="#ffffff" stroke-opacity="0.25" stroke-dasharray="4 6"/>')
    return "".join(out) + labels


def m_saavdhan(a):
    arcs = "".join(
        f'<path d="M{640 - i * 26} {170 - i * 26} a{80 + i * 37} {80 + i * 37} 0 0 0 0 {130 + i * 52}" fill="none" stroke="{a}" stroke-width="3" stroke-opacity="{0.5 - i * 0.13}" stroke-linecap="round"/>'
        for i in range(3)
    )
    tri = (f'<path d="M745 120 L835 290 L655 290 Z" fill="{a}" fill-opacity="0.16" stroke="{a}" stroke-width="4" stroke-linejoin="round"/>'
           f'<rect x="740" y="175" width="10" height="62" rx="5" fill="#fff"/><circle cx="745" cy="260" r="7" fill="#fff"/>')
    wave = "M560 360 " + " ".join(f"L{560 + i * 10} {360 + 22 * math.sin(i * 0.8) * (1 if i < 14 else 0.3):.1f}" for i in range(30))
    return arcs + tri + f'<path d="{wave}" fill="none" stroke="#ffffff" stroke-opacity="0.45" stroke-width="2.5"/>'


def m_domain(a):
    cx, cy, r = 735, 230, 135
    g = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{a}" fill-opacity="0.06" stroke="{a}" stroke-opacity="0.45" stroke-width="2"/>']
    for rx in (45, 90):
        g.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{r}" fill="none" stroke="{a}" stroke-opacity="0.3"/>')
    g.append(f'<line x1="{cx}" y1="{cy - r}" x2="{cx}" y2="{cy + r}" stroke="{a}" stroke-opacity="0.3"/>')
    for dy in (-90, -45, 0, 45, 90):
        hw = math.sqrt(r * r - dy * dy)
        g.append(f'<ellipse cx="{cx}" cy="{cy + dy}" rx="{hw:.1f}" ry="{hw * 0.12:.1f}" fill="none" stroke="{a}" stroke-opacity="0.25"/>')
    g.append(f'<path d="M575 360 C 640 300, 640 180, 720 170 S 800 130, 822 92" fill="none" stroke="#ffffff" stroke-opacity="0.8" stroke-width="2.5" stroke-dasharray="2 9" stroke-linecap="round"/>')
    for x, y, t in [(575, 360, ".com"), (720, 170, ".dev"), (822, 92, ".ai")]:
        w = len(t) * 10 + 22
        g.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#fff"/>'
                 f'<rect x="{x - w / 2}" y="{y + 12}" width="{w}" height="26" rx="13" fill="#0b0b1a" fill-opacity="0.8" stroke="{a}" stroke-opacity="0.7"/>'
                 f'<text x="{x}" y="{y + 30}" text-anchor="middle" font-family="{FONT}" font-size="14" fill="#fff">{t}</text>')
    return "".join(g)


CARDS = [
    ("nexo", "Nexo", "CUSTOMER SUCCESS PLATFORM",
     "A self-hostable CRM where an AI analyst answers with evidence and every action waits for approval.",
     ["Python", "FastAPI", "PostgreSQL", "LangGraph", "Docker"], "#03241c", "#0b5345", "#34d399", m_nexo),
    ("indicium", "Indicium", "HEALTHCARE  ·  CLINICAL REVIEW",
     "Prior-authorization review that maps each policy criterion to quoted evidence in the clinical notes.",
     ["Python", "FastAPI", "pgvector", "llama.cpp", "Azure"], "#061a33", "#0c3f6b", "#38bdf8", m_indicium),
    ("cursora", "Cursora", "DESKTOP APPLICATION",
     "Select text in any app, press Ctrl+G and ask. Local or cloud models, private by design.",
     ["Rust", "Tauri", "React", "Local models"], "#1a0d05", "#6b2710", "#fb923c", m_cursora),
    ("roleradar", "RoleRadar", "LABOUR MARKET INTELLIGENCE",
     "Turns a hiring request into a market brief where every number traces back to a real job posting.",
     ["Python", "LangGraph", "FastAPI", "React", "Three.js"], "#0a1204", "#2a3d0a", "#a3e635", m_roleradar),
    ("agent-threat-lab", "Agent Threat Lab", "SECURITY RESEARCH",
     "Tracks attacks on AI agents, reproduces them safely in a sandbox and turns each into a regression test.",
     ["Python", "MCP", "Sandboxing", "CI"], "#180406", "#4a0d12", "#f87171", m_threat),
    ("pehleaap", "pehleaap", "REAL-TIME VOICE",
     "Turn-taking for Hinglish voice agents on 8 kHz phone lines, so the agent lets the caller finish.",
     ["Python", "ONNX", "Pipecat", "Audio"], "#160a2e", "#45197f", "#c084fc", m_pehleaap),
    ("saavdhan", "Saavdhan", "FRAUD PREVENTION",
     "Listens to a call on speaker and warns you out loud, in the call's language, when it turns into a scam.",
     ["Python", "Speech models", "Real-time"], "#1a1203", "#5f3a0a", "#facc15", m_saavdhan),
    ("domain-trail", "Domain Trail", "WEB PRODUCT",
     "Describe your website in a sentence and get available domain names, ranked and grouped by price.",
     ["TypeScript", "Next.js", "Supabase", "Vercel"], "#0d0b2b", "#2e2a7a", "#818cf8", m_domain),
]

for c in CARDS:
    card(*c)

# ---------- header ----------
HW, HH = 1600, 380
nodes = [(1150, 110), (1260, 70), (1380, 130), (1480, 80), (1220, 210), (1340, 250), (1460, 220), (1540, 300), (1120, 300), (1250, 320)]
edges = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 6), (2, 6), (6, 7), (4, 8), (5, 9), (8, 9), (1, 4), (3, 6)]
eg = "".join(f'<line x1="{nodes[i][0]}" y1="{nodes[i][1]}" x2="{nodes[j][0]}" y2="{nodes[j][1]}" stroke="#a78bfa" stroke-opacity="0.35" stroke-width="1.5"/>' for i, j in edges)
ng = "".join(
    f'<circle cx="{x}" cy="{y}" r="{7 if k % 3 else 10}" fill="#0f0c24" stroke="#a78bfa" stroke-width="2.5">'
    f'<animate attributeName="stroke-opacity" values="1;0.35;1" dur="{2.5 + (k % 4) * 0.6:.1f}s" repeatCount="indefinite"/></circle>'
    for k, (x, y) in enumerate(nodes)
)
from textpath import text_path
_nd, _nw = text_path("C:/Windows/Fonts/VIVALDII.TTF", "Priyansh Kabra", 132, 84, 238)
NAME = (f'<defs><clipPath id="nc"><rect x="60" y="100" height="200" width="0">'
        f'<animate attributeName="width" from="0" to="{_nw + 60:.0f}" begin="0.3s" dur="2.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.4 0 0.3 1"/>'
        f'</rect></clipPath></defs><path d="{_nd}" fill="#ffffff" clip-path="url(#nc)"/>')
header = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{HW}" height="{HH}" viewBox="0 0 {HW} {HH}" role="img" aria-label="Priyansh Kabra, Software Engineer">
<defs>
  <linearGradient id="hbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a0a14"/><stop offset="0.55" stop-color="#151236"/><stop offset="1" stop-color="#2a1a5e"/></linearGradient>
  <radialGradient id="hg" cx="0.8" cy="0.4" r="0.5"><stop offset="0" stop-color="#7c3aed" stop-opacity="0.35"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>
  <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0 H0 V40" fill="none" stroke="#ffffff" stroke-opacity="0.04"/></pattern>
  <clipPath id="hc"><rect width="{HW}" height="{HH}" rx="26"/></clipPath>
</defs>
<g clip-path="url(#hc)">
  <rect width="{HW}" height="{HH}" fill="url(#hbg)"/>
  <rect width="{HW}" height="{HH}" fill="url(#grid)"/>
  <rect width="{HW}" height="{HH}" fill="url(#hg)"/>
  {eg}{ng}
</g>
<text x="90" y="118" font-family="{FONT}" font-size="22" font-weight="600" letter-spacing="5" fill="#a78bfa">SOFTWARE ENGINEER</text>
{NAME}
<text x="90" y="318" font-family="{FONT}" font-size="30" fill="#cbd5e1">Backend systems and applied AI  ·  Bengaluru, India</text>
</svg>'''
(OUT / "header.svg").write_text(header, encoding="utf-8")
print("ok", sorted(p.name for p in OUT.iterdir()))
