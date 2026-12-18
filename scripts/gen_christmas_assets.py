#!/usr/bin/env python3
"""クリスマス用のアニメーションSVG（ヘッダー・電飾の区切り線・フッター）を生成する。

  python3 scripts/gen_christmas_assets.py

乱数シード固定なので何度実行しても同じSVGになる。
"""
import math
import pathlib
import random

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "christmas"
W = 1200
BULB_COLORS = ["#ff3b4e", "#ffd700", "#2ecc71", "#4da3ff", "#ff8c1a"]
FONT = "Georgia, 'Times New Roman', serif"


def snow(rnd, n, h, r=(1.2, 3.6)):
    out = []
    for _ in range(n):
        x = rnd.uniform(0, W)
        rad = rnd.uniform(*r)
        dur = rnd.uniform(7, 16) * (3.6 / (rad + 1.2))
        begin = -rnd.uniform(0, dur)
        sway = rnd.uniform(8, 25)
        op = rnd.uniform(0.55, 1)
        out.append(
            f'<circle cx="{x:.1f}" cy="-10" r="{rad:.1f}" fill="#fff" opacity="{op:.2f}">'
            f'<animate attributeName="cy" from="-10" to="{h + 10}" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cx" values="{x:.1f};{x + sway:.1f};{x:.1f}" dur="{dur / 2:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
            "</circle>"
        )
    return "\n".join(out)


def garland(rnd, y0, sag, n_bulbs, width=W, swags=4):
    """たるんだ電線と点滅する電球"""
    seg = width / swags
    d = f"M0,{y0}"
    for i in range(swags):
        d += f" Q{seg * i + seg / 2:.1f},{y0 + sag * 2} {seg * (i + 1):.1f},{y0}"
    parts = [f'<path d="{d}" stroke="#1d3a24" stroke-width="3" fill="none"/>']
    per = n_bulbs // swags
    for i in range(swags):
        for j in range(per):
            t = (j + 0.5) / per
            x = seg * i + seg * t
            y = y0 + sag * 2 * 2 * t * (1 - t)  # 2次ベジェの y
            c = BULB_COLORS[(i * per + j) % len(BULB_COLORS)]
            dur = rnd.choice([1.2, 1.6, 2.0])
            begin = rnd.uniform(0, 2)
            parts.append(
                f'<g transform="translate({x:.1f},{y:.1f})">'
                f'<rect x="-3" y="0" width="6" height="5" fill="#3a3a3a"/>'
                f'<ellipse cx="0" cy="12" rx="6" ry="9" fill="{c}" filter="url(#glow)">'
                f'<animate attributeName="opacity" values="1;0.25;1" dur="{dur}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
                "</ellipse></g>"
            )
    return "\n".join(parts)


def tree(rnd, cx, base_y, h):
    w = h * 0.62
    parts = [f'<rect x="{cx - h * 0.05:.1f}" y="{base_y - h * 0.08:.1f}" width="{h * 0.1:.1f}" height="{h * 0.1:.1f}" fill="#5a3a1e"/>']
    for k, (top, bot, ww) in enumerate([(0.0, 0.42, 0.55), (0.22, 0.68, 0.8), (0.45, 0.94, 1.0)]):
        ty, by = base_y - h + h * top, base_y - h + h * bot
        hw = w * ww / 2
        parts.append(f'<polygon points="{cx},{ty:.1f} {cx - hw:.1f},{by:.1f} {cx + hw:.1f},{by:.1f}" fill="{["#0f7a35", "#0c6a2d", "#0a5a26"][k]}"/>')
        parts.append(f'<path d="M{cx - hw * 0.9:.1f},{by - 2:.1f} Q{cx},{by + 6:.1f} {cx + hw * 0.9:.1f},{by - 2:.1f}" stroke="#fff" stroke-width="2.5" fill="none" opacity="0.85"/>')
    # オーナメント
    for _ in range(9):
        fy = rnd.uniform(0.25, 0.9)
        y = base_y - h + h * fy
        x = cx + rnd.uniform(-1, 1) * w / 2 * fy * 0.8
        c = rnd.choice(BULB_COLORS)
        parts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(3.5, 5.5):.1f}" fill="{c}" filter="url(#glow)">'
            f'<animate attributeName="opacity" values="1;0.35;1" dur="{rnd.choice([1.4, 1.8, 2.4])}s" begin="{rnd.uniform(0, 2):.1f}s" repeatCount="indefinite"/></circle>'
        )
    # 星
    sy = base_y - h - 4
    pts = " ".join(
        f"{cx + (14 if i % 2 == 0 else 6) * math.sin(math.pi * i / 5):.1f},{sy - (14 if i % 2 == 0 else 6) * math.cos(math.pi * i / 5):.1f}"
        for i in range(10)
    )
    parts.append(
        f'<polygon points="{pts}" fill="#ffd700" filter="url(#glow)">'
        '<animate attributeName="opacity" values="1;0.6;1" dur="2s" repeatCount="indefinite"/></polygon>'
    )
    return "\n".join(parts)


def gift(x, y, w, h, color, ribbon):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{color}"/>'
        f'<rect x="{x + w / 2 - 4}" y="{y}" width="8" height="{h}" fill="{ribbon}"/>'
        f'<rect x="{x}" y="{y + h / 2 - 4}" width="{w}" height="8" fill="{ribbon}"/>'
        f'<path d="M{x + w / 2},{y} q-14,-16 -18,-2 q6,6 18,2 q14,-16 18,-2 q-6,6 -18,2" fill="{ribbon}"/>'
    )


DEFS = f"""<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#000000"/><stop offset="1" stop-color="#0b1424"/>
  </linearGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#ffe680"/><stop offset="0.5" stop-color="#ffd700"/><stop offset="1" stop-color="#ffb300"/>
  </linearGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>"""


def header():
    rnd = random.Random(25)
    H = 320
    stars = "\n".join(
        f'<circle cx="{rnd.uniform(0, W):.1f}" cy="{rnd.uniform(40, 200):.1f}" r="{rnd.uniform(0.6, 1.6):.1f}" fill="#fff">'
        f'<animate attributeName="opacity" values="0.2;1;0.2" dur="{rnd.uniform(2, 5):.1f}s" begin="{rnd.uniform(0, 3):.1f}s" repeatCount="indefinite"/></circle>'
        for _ in range(60)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
{DEFS}
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{stars}
{garland(rnd, 0, 18, 24)}
{tree(rnd, 140, 285, 190)}
{tree(rnd, 1060, 285, 190)}
<text x="600" y="150" text-anchor="middle" font-family="{FONT}" font-style="italic" font-weight="bold" font-size="72" fill="url(#gold)" filter="url(#glow)">Merry Christmas</text>
<text x="600" y="198" text-anchor="middle" font-family="{FONT}" font-size="24" fill="#e6e6e6" letter-spacing="2">Koki Furue  ·  Web / Backend Developer</text>
<path d="M0,{H - 30} Q150,{H - 52} 300,{H - 34} T600,{H - 34} T900,{H - 30} T1200,{H - 38} V{H} H0 Z" fill="#f4f8ff"/>
{snow(rnd, 90, H)}
</svg>
"""


def divider():
    rnd = random.Random(1225)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 50" width="{W}" height="50">
{DEFS}
{garland(rnd, 4, 9, 36, swags=6)}
</svg>
"""


def footer():
    rnd = random.Random(2412)
    H = 220
    snowman = """
<g transform="translate(600,0)">
  <circle cx="0" cy="160" r="38" fill="#f4f8ff"/>
  <circle cx="0" cy="104" r="27" fill="#f4f8ff"/>
  <circle cx="-9" cy="98" r="3" fill="#111"/><circle cx="9" cy="98" r="3" fill="#111"/>
  <polygon points="0,104 22,108 0,110" fill="#ff8c1a"/>
  <path d="M-10,114 q10,8 20,0" stroke="#111" stroke-width="2" fill="none"/>
  <rect x="-28" y="122" width="56" height="9" rx="4" fill="#d6203a"/>
  <rect x="12" y="122" width="10" height="26" rx="3" fill="#d6203a"/>
  <rect x="-20" y="70" width="40" height="8" fill="#111"/><rect x="-14" y="44" width="28" height="28" fill="#111"/>
  <rect x="-14" y="62" width="28" height="5" fill="#d6203a"/>
  <circle cx="0" cy="148" r="3" fill="#111"/><circle cx="0" cy="164" r="3" fill="#111"/>
  <path d="M-26,136 l-30,-22" stroke="#5a3a1e" stroke-width="3"/><path d="M26,136 l30,-22" stroke="#5a3a1e" stroke-width="3"/>
</g>"""
    gifts = (
        gift(420, 168, 52, 40, "#d6203a", "#ffd700")
        + gift(480, 182, 36, 26, "#1f8f45", "#ffffff")
        + gift(690, 176, 44, 32, "#2b5bd6", "#ffd700")
        + gift(742, 186, 30, 22, "#ffd700", "#d6203a")
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
{DEFS}
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<text x="600" y="34" text-anchor="middle" font-family="{FONT}" font-style="italic" font-size="26" fill="url(#gold)" filter="url(#glow)">Happy Holidays &amp; thanks for visiting!</text>
<path d="M0,{H - 24} Q300,{H - 44} 600,{H - 26} T1200,{H - 30} V{H} H0 Z" fill="#f4f8ff"/>
{tree(rnd, 230, H - 12, 130)}
{tree(rnd, 970, H - 12, 130)}
{gifts}
{snowman}
{snow(rnd, 60, H)}
</svg>
"""


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, svg in [("header.svg", header()), ("divider.svg", divider()), ("footer.svg", footer())]:
        (OUT / name).write_text(svg, encoding="utf-8")
        print("wrote", OUT / name)
