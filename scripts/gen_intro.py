"""Animated SVG: a fountain pen writes the intro text on a transparent background.

Usage: python gen_intro.py <out_dir>
Writes intro-dark.svg (light ink, for GitHub dark mode) and intro-light.svg.
Text is converted to outlines, so no font is needed by the viewer.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from textpath import text_path, glyph_runs  # noqa: E402

FONT = "C:/Windows/Fonts/segoesc.ttf"   # Segoe Script
SIZE = 30
MAXW = 860
X0 = 24
LINE_H = 50
PARA_GAP = 26
SPEED = 520          # units per second while writing
TRAVEL = 0.32        # seconds to move to the next line
HOLD = 9.0           # seconds the finished text stays before rewriting
FADE = 0.7

PARAGRAPHS = [
    "I build software end to end: the APIs, queues and databases underneath, "
    "the models and retrieval on top, and the deployment that puts it in front of people. "
    "Most of what's below runs live. I'd rather ship something small and solid than "
    "demo something big and fragile.",
    "Previously at EthifyAI (2026), working on a retrieval system and its web app. "
    "Studying Computer Science (AI) at MIT Bengaluru.",
]


def layout():
    lines = []  # (text, baseline_y)
    y = 128
    for p in PARAGRAPHS:
        cur = ""
        for w in p.split():
            trial = f"{cur} {w}".strip()
            if text_path(FONT, trial, SIZE)[1] > MAXW and cur:
                lines.append((cur, y))
                y += LINE_H
                cur = w
            else:
                cur = trial
        lines.append((cur, y))
        y += LINE_H + PARA_GAP
    return lines, y - LINE_H - PARA_GAP + 30


def pen_svg():
    """Fountain pen drawn along +x with the nib tip at the origin, then tilted."""
    return '''
<g transform="rotate(-34) scale(0.74)">
  <defs>
    <linearGradient id="gold" x1="0" y1="-1" x2="0" y2="1" gradientUnits="objectBoundingBox">
      <stop offset="0" stop-color="#fde68a"/><stop offset="0.45" stop-color="#d4a017"/><stop offset="1" stop-color="#8a6a12"/>
    </linearGradient>
    <linearGradient id="barrel" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#6d28d9"/><stop offset="0.35" stop-color="#3b0f7a"/><stop offset="1" stop-color="#14052e"/>
    </linearGradient>
    <linearGradient id="grip" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#3f3f46"/><stop offset="0.4" stop-color="#18181b"/><stop offset="1" stop-color="#050507"/>
    </linearGradient>
  </defs>
  <path d="M0 0 C 10 -3, 26 -9, 44 -9.5 L 44 9.5 C 26 9, 10 3, 0 0 Z" fill="url(#gold)" stroke="#6b4f0e" stroke-width="0.8"/>
  <line x1="3" y1="0" x2="30" y2="0" stroke="#4a3608" stroke-width="1.2"/>
  <circle cx="31" cy="0" r="2.2" fill="#4a3608"/>
  <rect x="42" y="-9.5" width="38" height="19" rx="3" fill="url(#grip)"/>
  <rect x="78" y="-11.5" width="7" height="23" rx="1.5" fill="url(#gold)"/>
  <rect x="84" y="-11.5" width="150" height="23" rx="5" fill="url(#barrel)"/>
  <rect x="90" y="-8" width="138" height="3" rx="1.5" fill="#ffffff" fill-opacity="0.28"/>
  <rect x="196" y="-11.5" width="5" height="23" fill="url(#gold)"/>
  <path d="M233 -11.5 C 246 -11.5, 250 -6, 250 0 C 250 6, 246 11.5, 233 11.5 Z" fill="url(#barrel)"/>
</g>'''


GLYPHS = {}


def gid(g):
    return "g" + "".join(c if c.isalnum() else "_" for c in g)


def build(ink, out):
    lines, height = layout()
    W = 1060
    # timeline
    t = 0.35
    segs = []  # (t_start, t_end, x_start, x_end, y, d)
    for text, y in lines:
        d, defs, w = glyph_runs(FONT, text, SIZE)
        GLYPHS.update(defs)
        dur = max(0.6, w / SPEED)
        segs.append((t, t + dur, X0, X0 + w, y, d))
        t += dur + TRAVEL
    t_written = t - TRAVEL
    T = t_written + HOLD + FADE + 0.3

    def k(v):
        return f"{v / T:.4f}"

    clips, paths, gdefs = [], [], {}
    for i, (ts, te, xs, xe, y, d) in enumerate(segs):
        w = xe - xs + 30
        clips.append(
            f'<clipPath id="c{i}"><rect x="{xs - 15}" y="{y - SIZE * 1.6}" height="{SIZE * 2.4}" width="0">'
            f'<animate attributeName="width" dur="{T:.2f}s" repeatCount="indefinite" calcMode="linear" '
            f'keyTimes="0;{k(ts)};{k(te)};{k(T - 0.15)};1" values="0;0;{w:.1f};{w:.1f};0"/></rect></clipPath>'
        )
        uses = "".join(f'<use xlink:href="#{gid(g)}" x="{xs + gx:.1f}" y="{y}"/>' for g, gx in d)
        paths.append(f'<g clip-path="url(#c{i})" fill="{ink}">{uses}</g>')

    # pen path: nib slightly above the baseline, like a real pen mid-stroke
    lift = SIZE * 0.28
    kt, vals = [0.0], [f"{segs[0][2]:.1f} {segs[0][4] - lift:.1f}"]
    for ts, te, xs, xe, y, _ in segs:
        kt += [ts, te]
        vals += [f"{xs:.1f} {y - lift:.1f}", f"{xe:.1f} {y - lift:.1f}"]
    rest_x, rest_y = W - 185, segs[-1][4] - 6
    kt += [t_written + 0.6, 1.0 * T]
    vals += [f"{rest_x:.1f} {rest_y:.1f}", f"{rest_x:.1f} {rest_y:.1f}"]
    pen_anim = (f'<animateTransform attributeName="transform" type="translate" dur="{T:.2f}s" repeatCount="indefinite" '
                f'calcMode="linear" keyTimes="{";".join(k(v) for v in kt)}" values="{";".join(vals)}"/>')

    fade = (f'<animate attributeName="opacity" dur="{T:.2f}s" repeatCount="indefinite" '
            f'keyTimes="0;{k(T - FADE - 0.3)};{k(T - 0.3)};1" values="1;1;0;0"/>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{height:.0f}" viewBox="0 0 {W} {height:.0f}" role="img" aria-label="{' '.join(PARAGRAPHS)}">
<title>{' '.join(PARAGRAPHS)}</title>
<defs>{"".join(clips)}<g id="glyphs">{"".join(f'<path id="{gid(g)}" d="{d}"/>' for g, d in GLYPHS.items())}</g></defs>
<g>{fade}
  {"".join(paths)}
  <g>{pen_anim}
    <g>
      <animateTransform attributeName="transform" type="translate" dur="0.34s" repeatCount="indefinite" values="0 0;0 -5;0 2;0 0"/>
      {pen_svg()}
    </g>
  </g>
</g>
</svg>'''
    Path(out).write_text(svg, encoding="utf-8")
    return T


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    T = build("#dbe4f5", out / "intro-dark.svg")
    build("#1f2a44", out / "intro-light.svg")
    print(f"cycle {T:.1f}s")
