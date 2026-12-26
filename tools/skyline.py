"""Generates the Madison-at-dusk skyline SVG used in the hero.

Run:  python3 tools/skyline.py
It rewrites the block between the SKYLINE markers in index.html.
The output is deterministic (fixed random seed), so re-running gives the same picture.
"""
import random
import re
from pathlib import Path

random.seed(1848)  # year UW–Madison was founded

W, H, HORIZON = 1600, 420, 262
CX = 800  # the Capitol sits on the isthmus, centered


def windows(x, y, w, h, density=0.45, cols_gap=9, rows_gap=11, size=(3, 4)):
    """Small lit windows inside a building. Each gets its own delay so the
    city lights up gradually on page load."""
    out = []
    wx, wy = size
    cx = x + 5
    while cx + wx < x + w - 3:
        cy = y + 6
        while cy + wy < y + h - 4:
            if random.random() < density:
                d = round(random.uniform(0.25, 2.6), 2)
                out.append(
                    f'<rect class="win" style="--d:{d}s" x="{cx}" y="{cy}" width="{wx}" height="{wy}"/>'
                )
            cy += rows_gap
        cx += cols_gap
    return out


def buildings(x0, x1, hmin, hmax, wmin, wmax, fill, lit, avoid=None):
    out, lights = [], []
    x = x0
    while x < x1:
        w = random.randint(wmin, wmax)
        h = random.randint(hmin, hmax)
        if avoid and avoid[0] - 20 < x + w and x < avoid[1] + 20:
            # keep it lower near the Capitol so the dome stays clear
            h = min(h, 34)
        y = HORIZON - h
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')
        if lit and h > 26:
            lights += windows(x, y, w, h)
        x += w + random.randint(0, 6)
    return out, lights


def trees(x0, x1, base, fill):
    out = []
    x = x0
    while x < x1:
        r = random.randint(9, 18)
        out.append(f'<circle cx="{x}" cy="{base - r + 4}" r="{r}" fill="{fill}"/>')
        if random.random() < 0.5:
            out.append(f'<path d="M{x} {base - 2*r - 10} l{-r*0.7:.1f} {r*1.6:.1f} h{r*1.4:.1f} Z" fill="{fill}"/>')
        x += random.randint(10, 20)
    return out


def capitol():
    c = "#17153a"
    s = []
    # wings and central block
    s.append(f'<rect x="{CX-190}" y="214" width="380" height="48" fill="{c}"/>')
    s.append(f'<rect x="{CX-140}" y="196" width="280" height="22" fill="{c}"/>')
    s.append(f'<path d="M{CX-70} 196 L{CX} 176 L{CX+70} 196 Z" fill="{c}"/>')
    # drum
    s.append(f'<rect x="{CX-46}" y="146" width="92" height="34" fill="{c}"/>')
    s.append(f'<rect x="{CX-38}" y="112" width="76" height="36" fill="{c}"/>')
    # dome
    s.append(f'<path d="M{CX-40} 114 C{CX-40} 70 {CX-18} 46 {CX} 42 C{CX+18} 46 {CX+40} 70 {CX+40} 114 Z" fill="{c}"/>')
    # lantern + statue
    s.append(f'<rect x="{CX-8}" y="26" width="16" height="18" fill="{c}"/>')
    s.append(f'<path d="M{CX-9} 27 Q{CX} 15 {CX+9} 27 Z" fill="{c}"/>')
    s.append(f'<rect x="{CX-1.5}" y="4" width="3" height="13" fill="{c}"/>')
    s.append(f'<circle cx="{CX}" cy="4" r="2.4" fill="{c}"/>')
    lights = []
    # lit colonnade slits around the drum
    for i, dx in enumerate(range(-32, 33, 8)):
        lights.append(f'<rect class="win" style="--d:{1.2 + i*0.06:.2f}s" x="{CX+dx-1.5}" y="118" width="3" height="24"/>')
    lights.append(f'<rect class="win" style="--d:1.9s" x="{CX-3}" y="30" width="6" height="10"/>')
    # wing windows
    for row_y in (222, 238):
        for dx in range(-180, 181, 12):
            if abs(dx) < 50:
                continue
            if random.random() < 0.55:
                d = round(random.uniform(0.6, 2.4), 2)
                lights.append(f'<rect class="win" style="--d:{d}s" x="{CX+dx}" y="{row_y}" width="4" height="6"/>')
    return s, lights


def build():
    back, _ = buildings(300, 1330, 30, 92, 18, 40, "#3a3473", lit=False, avoid=(CX - 80, CX + 80))
    front_l, lit_l = buildings(470, CX - 200, 26, 72, 20, 38, "#221e4c", lit=True)
    front_r, lit_r = buildings(CX + 200, 1140, 26, 78, 20, 38, "#221e4c", lit=True)
    cap, cap_lit = capitol()
    tl = trees(-10, 470, HORIZON + 2, "#1a1940")
    tr = trees(1140, 1620, HORIZON + 2, "#1a1940")

    cap_g = f'<g transform="translate({CX} {HORIZON}) scale(.8) translate({-CX} {-HORIZON})">' + "".join(cap) + "</g>"
    cap_lit_g = f'<g transform="translate({CX} {HORIZON}) scale(.8) translate({-CX} {-HORIZON})">' + "".join(cap_lit) + "</g>"
    city = "\n".join(back + front_l + front_r + [cap_g] + tl + tr)
    lights = "\n".join(lit_l + lit_r + [cap_lit_g])

    shimmer = []
    for _ in range(26):
        x = random.randint(0, W)
        y = random.randint(HORIZON + 14, H - 10)
        w = random.randint(30, 140)
        shimmer.append(f'<rect x="{x}" y="{y}" width="{w}" height="1.5" rx=".75" fill="#fff" opacity="{random.uniform(.08,.22):.2f}"/>')
    sun_refl = []
    y = HORIZON + 6
    i = 0
    while y < HORIZON + 130:
        w = max(6, 64 - i * 4 + random.randint(-14, 10))
        x = 1130 - w / 2 + random.randint(-9, 9)
        hgt = random.choice((2, 2.5, 3))
        sun_refl.append(f'<rect x="{x:.0f}" y="{y}" width="{w}" height="{hgt}" rx="1.25" fill="#ffe3b3" opacity="{max(.1, .75 - i*.05):.2f}"/>')
        y += random.randint(6, 12)
        i += 1

    return f'''<svg class="skyline" viewBox="0 -20 {W} {H + 20}" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">
  <defs>
    <radialGradient id="sunglow" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#ffe3b3" stop-opacity=".85"/>
      <stop offset=".35" stop-color="#f7b987" stop-opacity=".35"/>
      <stop offset="1" stop-color="#f7b987" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="water" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#e7a493"/>
      <stop offset=".3" stop-color="#9b73a9"/>
      <stop offset=".7" stop-color="#433f82"/>
      <stop offset="1" stop-color="#262a5e"/>
    </linearGradient>
    <clipPath id="lake"><rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}"/></clipPath>
  </defs>
  <circle cx="1130" cy="{HORIZON - 14}" r="170" fill="url(#sunglow)"/>
  <circle cx="1130" cy="{HORIZON - 14}" r="34" fill="#ffe6bb"/>
  <path d="M0 {HORIZON} C180 238 360 232 560 246 S 900 240 1100 236 S 1450 230 1600 244 L1600 {HORIZON} Z" fill="#7b5f9e" opacity=".55"/>
  <g id="city">
{city}
  </g>
  <g class="lights">
{lights}
  </g>
  <rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#water)"/>
  <g clip-path="url(#lake)" opacity=".3">
    <use href="#city" transform="translate(0 {2*HORIZON}) scale(1 -1)"/>
  </g>
  <g>{''.join(sun_refl)}</g>
  <g>{''.join(shimmer)}</g>
</svg>'''


def main():
    root = Path(__file__).resolve().parent.parent
    index = root / "index.html"
    html = index.read_text()
    svg = build()
    new = re.sub(r"(<!-- SKYLINE:START -->).*?(<!-- SKYLINE:END -->)",
                 lambda m: f"{m.group(1)}\n{svg}\n{m.group(2)}", html, flags=re.S)
    index.write_text(new)
    print(f"skyline written ({len(svg)//1024} KB)")


if __name__ == "__main__":
    main()
