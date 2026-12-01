#!/usr/bin/env python3
"""Render an approximate desktop mockup per mode (for README + global-theme previews).
Not a screenshot: shapes are drawn from the same palette the real theme uses."""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from palette import THEMES  # noqa: E402
from build import mix  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1920, 1080
SANS = "Google Sans"
MONO = "Google Sans Code"


def text(x, y, s, size=13, fill="#000", weight=400, anchor="start", family=SANS, opacity=1):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" opacity="{opacity}" xml:space="preserve">{s}</text>')


def folder(x, y, s, body, tab):
    return (f'<path d="M{x} {y + s * .18}q0-{s * .1} {s * .1}-{s * .1}h{s * .3}l{s * .1} {s * .1}h{s * .4}q{s * .1} 0 {s * .1} {s * .1}v{s * .08}h-{s}z" fill="{tab}"/>'
            f'<rect x="{x}" y="{y + s * .26}" width="{s}" height="{s * .62}" rx="{s * .08}" fill="{body}"/>')


def flake(cx, cy, r, color, sw=2):
    import math
    out = []
    for k in range(6):
        a = math.radians(60 * k - 90)
        ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        out.append(f'<line x1="{cx}" y1="{cy}" x2="{ex:.1f}" y2="{ey:.1f}"/>')
        for side in (-1, 1):
            b = a + side * math.radians(35)
            mx, my = cx + r * .62 * math.cos(a), cy + r * .62 * math.sin(a)
            out.append(f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{mx + r * .3 * math.cos(b - side * math.radians(70)):.1f}" '
                       f'y2="{my + r * .3 * math.sin(b - side * math.radians(70)):.1f}"/>')
    return f'<g stroke="{color}" stroke-width="{sw}" stroke-linecap="round">{"".join(out)}</g>'


def wall_b64(path):
    import base64
    jpg = subprocess.run(["convert", path, "-resize", "%dx%d" % (W, H), "-quality", "92", "jpg:-"],
                         check=True, capture_output=True).stdout
    return base64.b64encode(jpg).decode()


def build(mode):
    t = THEMES[mode]
    dark = mode == "dark"
    wall = os.path.join(ROOT, "wallpapers/Nord/contents", "images_dark" if dark else "images", "3840x2160.png")
    base, raised, sunken, hover = t["surface_base"], t["surface_raised"], t["surface_sunken"], t["surface_hover"]
    view_bg = raised if dark else base
    win_bg = base if dark else raised
    ink, muted, acc, on_acc = t["ink"], t["ink_muted"], t["accent"], t["on_accent"]
    folder_body, folder_tab = ("#81A1C1", "#5E81AC") if dark else ("#81A1C1", "#5E81AC")
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}">',
         '<defs><filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="14" stdDeviation="22" flood-color="#000" flood-opacity="0.38"/></filter>'
         '<filter id="sh2" x="-20%" y="-50%" width="140%" height="250%"><feDropShadow dx="0" dy="6" stdDeviation="12" flood-color="#000" flood-opacity="0.30"/></filter></defs>',
         f'<image href="data:image/jpeg;base64,{wall_b64(wall)}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>']

    # top bar
    o.append(f'<rect width="{W}" height="34" fill="{base}" opacity="0.94"/>')
    o.append(flake(22, 17, 8.5, acc, 1.8))
    o.append(text(46, 22, "Dolphin", 13, ink, 700))
    mx = 112
    for m in ["File", "Edit", "View", "Go", "Tools", "Settings", "Help"]:
        o.append(text(mx, 22, m, 13, ink))
        mx += len(m) * 7.4 + 22
    o.append(text(W / 2, 22, "21:45   Mon 30 Nov", 13, ink, 500, "middle"))
    # tray: mode toggle, net, volume, bell
    tx = W - 150
    o.append(f'<circle cx="{tx}" cy="17" r="7" fill="none" stroke="{ink}" stroke-width="1.6"/><path d="M{tx} 10a7 7 0 0 1 0 14z" fill="{ink}"/>')
    o.append(f'<g fill="none" stroke="{ink}" stroke-width="1.6" stroke-linecap="round">'
             f'<path d="M{tx + 26} 15a10 10 0 0 1 14 0M{tx + 29} 18.5a5.5 5.5 0 0 1 8 0"/><circle cx="{tx + 33}" cy="22" r="1" fill="{ink}"/>'
             f'<path d="M{tx + 58} 14h3l4-4v14l-4-4h-3zM{tx + 69} 13a5 5 0 0 1 0 8"/>'
             f'<path d="M{tx + 90} 21h12l-2-3v-4a4 4 0 0 0-8 0v4zM{tx + 94} 23a2 2 0 0 0 4 0"/></g>')
    o.append(text(W - 14, 22, "", 13, ink, 400, "end"))

    # Dolphin window
    wx, wy, ww, wh = 230, 110, 1060, 640
    o.append(f'<g filter="url(#sh)"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="8" fill="{win_bg}"/></g>')
    o.append(f'<path d="M{wx} {wy + 8}q0-8 8-8h{ww - 16}q8 0 8 8v76h-{ww}z" fill="{base if dark else raised}"/>')
    o.append(text(wx + ww / 2, wy + 22, "Home — Dolphin", 13, ink, 500, "middle"))
    bx = wx + ww - 22
    for i, glyph in enumerate(["close", "max", "min"]):
        cx = bx - i * 30
        if glyph == "close":
            o.append(f'<circle cx="{cx}" cy="{wy + 17}" r="9" fill="{acc}"/><path d="M{cx - 3.5} {wy + 13.5}l7 7m0-7l-7 7" stroke="{on_acc}" stroke-width="1.6" stroke-linecap="round"/>')
        elif glyph == "max":
            o.append(f'<path d="M{cx - 4} {wy + 19}l4-4 4 4" fill="none" stroke="{ink}" stroke-width="1.6" stroke-linecap="round"/>')
        else:
            o.append(f'<path d="M{cx - 4} {wy + 15}l4 4 4-4" fill="none" stroke="{ink}" stroke-width="1.6" stroke-linecap="round"/>')
    # toolbar
    ty = wy + 44
    o.append(f'<g fill="none" stroke="{muted}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
             f'<path d="M{wx + 24} {ty + 12}l-6-6 6-6" transform="translate(0 6)"/><path d="M{wx + 48} {ty + 6}l6 6-6 6"/></g>')
    o.append(f'<rect x="{wx + 76}" y="{ty}" width="560" height="28" rx="4" fill="{view_bg}" stroke="{t["border"]}"/>')
    o.append(text(wx + 90, ty + 19, "chris", 13, muted) + text(wx + 128, ty + 19, "›", 13, muted) + text(wx + 142, ty + 19, "Home", 13, ink, 500))
    o.append(f'<rect x="{wx + ww - 250}" y="{ty}" width="230" height="28" rx="4" fill="{view_bg}" stroke="{t["border"]}"/>')
    o.append(text(wx + ww - 236, ty + 19, "Search…", 13, muted))
    # sidebar
    sy = wy + 84
    o.append(text(wx + 18, sy + 28, "Places", 12, muted, 700))
    places = ["Home", "Desktop", "Documents", "Downloads", "Music", "Pictures", "Videos", "Trash"]
    for i, p in enumerate(places):
        y = sy + 44 + i * 34
        if i == 0:
            o.append(f'<rect x="{wx + 8}" y="{y - 4}" width="204" height="30" rx="4" fill="{acc}"/>')
        col = on_acc if i == 0 else ink
        o.append(folder(wx + 20, y + 2, 18, folder_body if i else on_acc, folder_tab if i else mix(on_acc, acc, .3)))
        o.append(text(wx + 48, y + 16, p, 13, col, 500 if i == 0 else 400))
    o.append(text(wx + 18, sy + 340, "Devices", 12, muted, 700))
    for i, p in enumerate(["CachyOS", "Windows", "Games (2 TB)"]):
        y = sy + 356 + i * 34
        o.append(f'<rect x="{wx + 20}" y="{y + 4}" width="18" height="13" rx="2" fill="none" stroke="{muted}" stroke-width="1.5"/>')
        o.append(text(wx + 48, y + 16, p, 13, ink))
    # view
    vx, vy, vw, vh = wx + 220, sy, ww - 220, wh - 84 - 30
    o.append(f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="{view_bg}"/>')
    items = ["Cartulary", "portcull", "Desktop", "Documents", "Downloads", "Games", "Music", "Pictures", "Projects",
             "Videos", "dotfiles", "nord-plasma"]
    for i, name in enumerate(items):
        col, row = i % 6, i // 6
        ix, iy = vx + 36 + col * 132, vy + 30 + row * 140
        if name == "nord-plasma":
            o.append(f'<rect x="{ix - 14}" y="{iy - 10}" width="108" height="122" rx="6" fill="{acc}" opacity="0.28"/>'
                     f'<rect x="{ix - 14}" y="{iy - 10}" width="108" height="122" rx="6" fill="none" stroke="{acc}" stroke-width="1.5"/>')
        o.append(folder(ix + 4, iy, 72, folder_body, folder_tab))
        o.append(text(ix + 40, iy + 98, name, 13, ink, 400, "middle"))
    # status bar
    o.append(text(vx + 14, wy + wh - 10, "12 folders", 12, muted))
    o.append(f'<rect x="{wx + ww - 180}" y="{wy + wh - 19}" width="120" height="5" rx="2.5" fill="{hover}"/>'
             f'<rect x="{wx + ww - 180}" y="{wy + wh - 19}" width="46" height="5" rx="2.5" fill="{acc}"/>')
    o.append(text(wx + ww - 16, wy + wh - 10, "1.2 TB free", 12, muted, 400, "end"))

    # Konsole
    kx, ky, kw_, kh = 1250, 540, 620, 380
    term_bg = t["term_bg"]
    o.append(f'<g filter="url(#sh)"><rect x="{kx}" y="{ky}" width="{kw_}" height="{kh}" rx="8" fill="{term_bg}" opacity="0.97"/></g>')
    o.append(f'<path d="M{kx} {ky + 8}q0-8 8-8h{kw_ - 16}q8 0 8 8v26h-{kw_}z" fill="{base if dark else raised}"/>')
    o.append(text(kx + kw_ / 2, ky + 22, "~ : fish — Konsole", 13, ink, 500, "middle"))
    a = t["ansi"]
    lines = [
        [("chris", a["cyan"][0]), ("@", muted), ("cachyos", a["blue"][0]), (" ~ ", muted), ("❯ ", a["green"][0]), ("nord-mode status", t["term_fg"])],
        [(mode, t["term_fg"])],
        [("chris", a["cyan"][0]), ("@", muted), ("cachyos", a["blue"][0]), (" ~ ", muted), ("❯ ", a["green"][0]), ("git -C nord-plasma log --oneline -3", t["term_fg"])],
        [("a1f3c9e ", a["yellow"][0]), ("(HEAD -> main) ", a["magenta"][0]), ("Nord light/dark toggle", t["term_fg"])],
        [("7b20d14 ", a["yellow"][0]), ("Papirus-Nord overlay icons", t["term_fg"])],
        [("e09c5a2 ", a["yellow"][0]), ("Generate themes from design tokens", t["term_fg"])],
        [("chris", a["cyan"][0]), ("@", muted), ("cachyos", a["blue"][0]), (" ~ ", muted), ("❯ ", a["green"][0])],
    ]
    for i, segs in enumerate(lines):
        x = kx + 18
        y = ky + 64 + i * 24
        for s, c in segs:
            o.append(text(x, y, s, 14, c, 400, "start", MONO))
            x += len(s) * 8.45
        if i == len(lines) - 1:
            o.append(f'<rect x="{x}" y="{y - 13}" width="2" height="17" fill="{acc}"/>')
    # palette swatches line
    for i, n in enumerate(["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]):
        o.append(f'<rect x="{kx + 18 + i * 34}" y="{ky + kh - 52}" width="28" height="18" rx="3" fill="{a[n][0]}"/>')
        o.append(f'<rect x="{kx + 18 + i * 34}" y="{ky + kh - 30}" width="28" height="18" rx="3" fill="{a[n][1]}"/>')

    # dock
    apps = [("folder", "#5E81AC"), ("brave", "#D08770"), ("zed", "#4C6A92"), ("term", "#3B4252"),
            ("steam", "#2E3440"), ("settings", "#81A1C1")]
    n = len(apps)
    dw = 20 + n * 56 + 18 + 56
    dx, dy = (W - dw) / 2, H - 56 - 10
    o.append(f'<g filter="url(#sh2)"><rect x="{dx}" y="{dy}" width="{dw}" height="56" rx="12" fill="{base}" opacity="0.9"/></g>')
    for i, (kind, col) in enumerate(apps):
        ix, iy = dx + 16 + i * 56, dy + 6
        o.append(f'<rect x="{ix}" y="{iy}" width="44" height="44" rx="11" fill="{col}"/>')
        c = "#ECEFF4"
        cx, cy = ix + 22, iy + 22
        if kind == "folder":
            o.append(folder(ix + 9, iy + 9, 26, "#88C0D0", "#ECEFF4"))
        elif kind == "brave":
            o.append(f'<path d="M{cx} {cy - 12}l9 3 -2 12 -7 6 -7-6 -2-12z" fill="{c}"/>')
        elif kind == "zed":
            o.append(f'<path d="M{cx - 10} {cy - 9}h20l-18 18h18" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>')
        elif kind == "term":
            o.append(f'<path d="M{cx - 10} {cy - 6}l6 6-6 6M{cx} {cy + 7}h10" fill="none" stroke="#88C0D0" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
        elif kind == "steam":
            o.append(f'<circle cx="{cx + 4}" cy="{cy - 3}" r="7" fill="none" stroke="{c}" stroke-width="2.6"/><circle cx="{cx - 7}" cy="{cy + 6}" r="4" fill="{c}"/>')
        else:
            o.append(f'<circle cx="{cx}" cy="{cy}" r="9" fill="none" stroke="{c}" stroke-width="3" stroke-dasharray="4.7 2.4"/><circle cx="{cx}" cy="{cy}" r="3.5" fill="{c}"/>')
        if kind in ("folder", "term"):
            o.append(f'<rect x="{cx - 6}" y="{dy + 52}" width="12" height="2.5" rx="1.25" fill="{acc}"/>')
    sx = dx + 16 + n * 56 + 2
    o.append(f'<rect x="{sx}" y="{dy + 12}" width="1.5" height="32" fill="{t["border_strong"]}"/>')
    tx = sx + 16
    o.append(f'<g fill="none" stroke="{ink}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">'
             f'<path d="M{tx + 8} {dy + 18}h28M{tx + 18} {dy + 18}v-3h8v3M{tx + 11} {dy + 18}l2 24h18l2-24"/></g>')
    o.append("</svg>")
    path = f"/tmp/mock-{mode}.svg"
    open(path, "w").write("\n".join(o))
    return path


if __name__ == "__main__":
    outdir = os.path.join(ROOT, "docs")
    os.makedirs(outdir, exist_ok=True)
    for m in ("dark", "light"):
        svg = build(m)
        png = os.path.join(outdir, f"preview-{m}.png")
        subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), svg, "-o", png], check=True)
        lnf = os.path.join(ROOT, "look-and-feel", f"org.chris.nord.{m}", "contents", "previews")
        os.makedirs(lnf, exist_ok=True)
        subprocess.run(["convert", png, "-resize", "1280x720", "-quality", "88", os.path.join(lnf, "fullscreenpreview.jpg")], check=True)
        subprocess.run(["convert", png, "-resize", "400x225", os.path.join(lnf, "preview.png")], check=True)
        print(png)
