#!/usr/bin/env python3
"""Procedural Nord wallpapers: layered ridgelines under an aurora (dark) or
winter haze (light). Writes SVG sources; render with rsvg-convert:

    python3 src/wallpaper.py && for m in dark light; do
      rsvg-convert -w 3840 -h 2160 wallpapers/src/nord-$m.svg -o out.png; done

Change SEED for a different mountain range.
"""
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 3840, 2160
SEED = 1925  # Nord's Arctic vibe; any int works


def ridge(rng, base_y, amp, roughness, levels=9):
    """Midpoint-displacement ridgeline: jagged like real ranges, not sine hills."""
    n = 2 ** levels
    ys = [0.0] * (n + 1)
    ys[0], ys[n] = rng.uniform(-amp, amp) * 0.5, rng.uniform(-amp, amp) * 0.5
    step, disp = n, amp
    while step > 1:
        half = step // 2
        for i in range(half, n, step):
            ys[i] = (ys[i - half] + ys[i + half]) / 2 + rng.uniform(-disp, disp)
        step, disp = half, disp * roughness
    # one light smoothing pass so 4K doesn't show stair-steps
    ys = [ys[0]] + [(ys[i - 1] + 2 * ys[i] + ys[i + 1]) / 4 for i in range(1, n)] + [ys[n]]
    pts = [(-20 + (W + 40) * i / n, base_y + y) for i, y in enumerate(ys)]
    return "M-20 %d " % (H + 10) + " ".join("L%.1f %.1f" % p for p in pts) + " L%d %d Z" % (W + 20, H + 10)


def stars(rng, n, color, max_y):
    s = []
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, max_y) ** 1.0
        r = rng.choice([1.2, 1.4, 1.8, 2.2, 2.8]) if rng.random() > 0.04 else 3.6
        o = rng.uniform(0.25, 0.85) * (1 - y / max_y) ** 0.6
        s.append('<circle cx="%.0f" cy="%.0f" r="%.1f" fill="%s" opacity="%.2f"/>' % (x, y, r, color, o))
    return "\n".join(s)


def aurora(rng, colors, opacity):
    """Soft curtains: wide blurred bezier bands."""
    bands = []
    for i, c in enumerate(colors):
        y0 = H * (0.18 + 0.06 * i)
        tilt = rng.uniform(-0.12, 0.12)
        pts = [(x, y0 + tilt * x + rng.uniform(-150, 150)) for x in range(-1600, W + 1600, 900)]
        d = "M%d %.0f " % pts[0]
        for (x0, y_a), (x1, y_b) in zip(pts, pts[1:]):
            d += "C%.0f %.0f %.0f %.0f %.0f %.0f " % (x0 + 450, y_a, x1 - 450, y_b, x1, y_b)
        bands.append('<path d="%s" fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round" opacity="%.2f" filter="url(#blurBig)"/>'
                     % (d, c, rng.randint(180, 280), opacity * (1 - 0.18 * i)))
        # brighter, narrower core so it reads as a curtain rather than fog
        bands.append('<path d="%s" fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round" opacity="%.2f" filter="url(#blurMid)"/>'
                     % (d, c, rng.randint(26, 50), opacity * 0.9 * (1 - 0.25 * i)))
    return "\n".join(bands)


def build(mode):
    rng = random.Random(SEED)
    dark = mode == "dark"
    if dark:
        sky = [("0", "#1F232B"), ("0.55", "#2A303B"), ("1", "#343B4A")]
        layers = ["#3A4150", "#313745", "#292E39", "#21252D"]
        rim = "#88C0D0"
        extra = stars(rng, 420, "#ECEFF4", H * 0.62) + aurora(rng, ["#8FBCBB", "#88C0D0", "#B48EAD"], 0.30)
        glow = '<ellipse cx="%d" cy="%d" rx="1500" ry="380" fill="#88C0D0" opacity="0.07" filter="url(#blurBig)"/>' % (W * 0.58, H * 0.62)
    else:
        sky = [("0", "#C9D4E2"), ("0.5", "#E1E7EF"), ("1", "#F2F4F8")]
        layers = ["#C9D3E1", "#A7B8CD", "#8199B8", "#5E7BA2"]
        rim = "#FFFFFF"
        extra = aurora(rng, ["#ECEFF4", "#FFFFFF", "#E5E9F0"], 0.55)
        glow = '<ellipse cx="%d" cy="%d" rx="700" ry="700" fill="#FFFFFF" opacity="0.55" filter="url(#blurBig)"/>' % (W * 0.70, H * 0.30)

    rng = random.Random(SEED + 1)  # same mountains in both modes
    ridges = []
    bases = [0.62, 0.72, 0.83, 0.94]
    amps = [620, 520, 380, 200]
    for i, (col, b, a) in enumerate(zip(layers, bases, amps)):
        d = ridge(rng, H * b, a, 0.60 - 0.03 * i)
        haze = 'filter="url(#blurSmall)"' if i == 0 else ""
        ridges.append('<path d="%s" fill="%s" %s/>' % (d, col, haze))
        if i == 1:  # thin snow/frost rim on the second range catches the light
            ridges.append('<path d="%s" fill="none" stroke="%s" stroke-width="2.5" opacity="%s"/>'
                          % (d, rim, "0.10" if dark else "0.5"))
    stops = "".join('<stop offset="%s" stop-color="%s"/>' % s for s in sky)
    mist = "#2E3440" if dark else "#ECEFF4"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>
  <linearGradient id="mist" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{mist}" stop-opacity="0"/><stop offset="1" stop-color="{mist}" stop-opacity="0.35"/>
  </linearGradient>
  <filter id="blurBig" filterUnits="userSpaceOnUse" x="-1500" y="-1500" width="{W + 3000}" height="{H + 3000}"><feGaussianBlur stdDeviation="90"/></filter>
  <filter id="blurMid" filterUnits="userSpaceOnUse" x="-1500" y="-1500" width="{W + 3000}" height="{H + 3000}"><feGaussianBlur stdDeviation="28"/></filter>
  <filter id="blurSmall" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="4"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{glow}
{extra}
{ridges[0]}
<rect y="{H * 0.45:.0f}" width="{W}" height="{H * 0.4:.0f}" fill="url(#mist)"/>
{chr(10).join(ridges[1:])}
</svg>
"""
    path = os.path.join(ROOT, "wallpapers", "src", "nord-%s.svg" % mode)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(svg)
    return path


if __name__ == "__main__":
    for m in ("dark", "light"):
        print(build(m))
