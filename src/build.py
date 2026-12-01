#!/usr/bin/env python3
"""Generate every theme file in this repo from src/palette.py.

    python3 src/build.py          # regenerate + print a WCAG contrast report

Edit palette.py, re-run, re-run install.sh. No third-party modules needed.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from palette import NORD, THEMES  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------- colour helpers ----------
def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexs(c):
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(v))) for v in c)


def mix(a, b, t):
    """t=0 -> a, t=1 -> b"""
    ca, cb = rgb(a), rgb(b)
    return hexs(tuple(ca[i] + (cb[i] - ca[i]) * t for i in range(3)))


def kde(h):
    return ",".join(str(v) for v in rgb(h))


def lum(h):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


# ---------- KDE colour scheme ----------
def kde_colors(mode):
    t = THEMES[mode]
    dark = mode == "dark"
    scheme_id = "NordDark" if dark else "NordLight"

    def group(bg, alt, fg=None, inactive=None, active=None):
        fg = fg or t["ink"]
        inactive = inactive or t["ink_muted"]
        active = active or t["accent"]
        bgtint = lambda c: mix(bg, c, 0.22 if dark else 0.16)  # noqa: E731
        return {
            "BackgroundNormal": bg, "BackgroundAlternate": alt,
            "BackgroundActive": bgtint(t["accent"]), "BackgroundLink": bgtint(t["accent"]),
            "BackgroundVisited": bgtint(t["visited"]),
            "BackgroundNegative": bgtint(t["danger"]), "BackgroundNeutral": bgtint(t["warning"]),
            "BackgroundPositive": bgtint(t["success"]),
            "DecorationFocus": t["accent"], "DecorationHover": t["accent_hover"],
            "ForegroundNormal": fg, "ForegroundInactive": inactive, "ForegroundActive": active,
            "ForegroundLink": t["accent"], "ForegroundVisited": t["visited"],
            "ForegroundNegative": t["danger"], "ForegroundNeutral": t["warning"],
            "ForegroundPositive": t["success"],
        }

    def complementary():
        d = THEMES["dark"]
        return {
            "BackgroundNormal": d["surface_sunken"], "BackgroundAlternate": d["surface_base"],
            "BackgroundActive": mix(d["surface_sunken"], d["accent"], 0.22),
            "BackgroundLink": mix(d["surface_sunken"], d["accent"], 0.22),
            "BackgroundVisited": mix(d["surface_sunken"], d["visited"], 0.22),
            "BackgroundNegative": mix(d["surface_sunken"], d["danger"], 0.22),
            "BackgroundNeutral": mix(d["surface_sunken"], d["warning"], 0.22),
            "BackgroundPositive": mix(d["surface_sunken"], d["success"], 0.22),
            "DecorationFocus": d["accent"], "DecorationHover": d["accent_hover"],
            "ForegroundNormal": d["ink"], "ForegroundInactive": d["ink_muted"],
            "ForegroundActive": d["accent"], "ForegroundLink": d["accent"],
            "ForegroundVisited": d["visited"], "ForegroundNegative": d["danger"],
            "ForegroundNeutral": d["warning"], "ForegroundPositive": d["success"],
        }

    base, raised, sunken, hover = t["surface_base"], t["surface_raised"], t["surface_sunken"], t["surface_hover"]
    groups = {
        # Chrome: dialogs, sidebars (Dolphin Places), toolbars
        "Colors:Window": group(base, raised),
        # Content: lists, text fields, editors
        "Colors:View": group(raised if dark else "#F4F6F9", mix(raised, base, 0.5) if dark else raised),
        "Colors:Button": group(raised, hover),
        # Unified titlebar + toolbar (Breeze, Plasma 6)
        "Colors:Header": group(base, raised),
        "Colors:Tooltip": group(raised if dark else t["surface_base"], hover),
        # Always-dark surfaces (lock/logout screens, OSDs)
        "Colors:Complementary": complementary(),
        "Colors:Selection": dict(group(t["accent"], t["accent_hover"], t["on_accent"],
                                       mix(t["on_accent"], t["accent"], 0.2), t["on_accent"]),
                                 **{k: t["on_accent"] for k in ("ForegroundLink", "ForegroundVisited",
                                    "ForegroundNegative", "ForegroundNeutral", "ForegroundPositive")}),
    }
    if not dark:
        groups["Colors:View"]["BackgroundNormal"] = t["surface_base"]
        groups["Colors:View"]["BackgroundAlternate"] = mix(t["surface_base"], t["surface_raised"], 0.6)
        groups["Colors:Window"]["BackgroundNormal"] = t["surface_raised"]
        groups["Colors:Window"]["BackgroundAlternate"] = t["surface_sunken"]
        groups["Colors:Header"]["BackgroundNormal"] = t["surface_raised"]
        groups["Colors:Header"]["BackgroundAlternate"] = t["surface_sunken"]
    inactive_header = dict(groups["Colors:Header"], ForegroundNormal=t["ink_muted"])

    out = [
        "[ColorEffects:Disabled]", "ChangeSelectionColor=", "Color=" + kde(t["surface_base"]),
        "ColorAmount=0", "ColorEffect=0", "ContrastAmount=0.65", "ContrastEffect=1",
        "Enable=", "IntensityAmount=0.1", "IntensityEffect=2", "",
        "[ColorEffects:Inactive]", "ChangeSelectionColor=true", "Color=" + kde(t["surface_base"]),
        "ColorAmount=0.025", "ColorEffect=2", "ContrastAmount=0.1", "ContrastEffect=2",
        "Enable=false", "IntensityAmount=0", "IntensityEffect=0", "",
    ]
    for name, vals in groups.items():
        out.append("[%s]" % name)
        out += ["%s=%s" % (k, kde(v)) for k, v in sorted(vals.items())]
        out.append("")
        if name == "Colors:Header":
            out.append("[Colors:Header][Inactive]")
            out += ["%s=%s" % (k, kde(v)) for k, v in sorted(inactive_header.items())]
            out.append("")
    hdr = groups["Colors:Header"]
    out += [
        "[General]", "ColorScheme=" + scheme_id, "Name=" + t["name"],
        "shadeSortColumn=true", "",
        "[KDE]", "contrast=4", "",
        "[WM]",
        "activeBackground=" + kde(hdr["BackgroundNormal"]),
        "activeBlend=" + kde(hdr["BackgroundNormal"]),
        "activeForeground=" + kde(t["ink"]),
        "inactiveBackground=" + kde(hdr["BackgroundNormal"]),
        "inactiveBlend=" + kde(hdr["BackgroundNormal"]),
        "inactiveForeground=" + kde(t["ink_muted"]), "",
    ]
    write("color-schemes/%s.colors" % scheme_id, "\n".join(out))
    return groups


# ---------- Konsole ----------
def konsole(mode):
    t = THEMES[mode]
    scheme_id = "NordDark" if mode == "dark" else "NordLight"
    names = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
    lines = []

    def block(sec, c):
        lines.extend(["[%s]" % sec, "Color=" + kde(c), ""])

    block("Background", t["term_bg"])
    block("BackgroundFaint", t["term_bg"])
    block("BackgroundIntense", t["surface_raised"])
    for i, n in enumerate(names):
        normal, bright = t["ansi"][n]
        block("Color%d" % i, normal)
        block("Color%dFaint" % i, mix(normal, t["term_bg"], 0.35))
        block("Color%dIntense" % i, bright)
    block("Foreground", t["term_fg"])
    block("ForegroundFaint", t["ink_muted"])
    block("ForegroundIntense", t["ink"])
    lines += ["[General]", "Anchor=0.5,0.5", "Blur=true", "ColorRandomization=false",
              "Description=" + t["name"], "FillStyle=Tile",
              "Opacity=%s" % ("0.94" if mode == "dark" else "0.97"),
              "Wallpaper=", "WallpaperFlipType=NoFlip", "WallpaperOpacity=1", ""]
    write("konsole/%s.colorscheme" % scheme_id, "\n".join(lines))

    profile = "\n".join([
        "[Appearance]",
        "ColorScheme=" + scheme_id,
        "Font=Google Sans Code,11,-1,5,400,0,0,0,0,0,0,0,0,0,0,1",
        "LineSpacing=1",
        "", "[Cursor Options]", "CursorShape=1", "UseCustomCursorColor=true",
        "CustomCursorColor=" + kde(t["accent"]),
        "", "[General]", "Name=" + t["name"], "Parent=FALLBACK/",
        "TerminalCenter=true", "TerminalMargin=16",
        "", "[Interaction Options]", "TextEditorCmd=6", "TextEditorCmdCustom=zeditor PATH:LINE:COLUMN",
        "", "[Scrolling]", "HistoryMode=2", "ScrollBarPosition=2",
        "", "[Terminal Features]", "BlinkingCursorEnabled=true", "",
    ])
    write("konsole/%s.profile" % t["name"], profile)


# ---------- Zed ----------
def zed_theme(mode):
    t = THEMES[mode]
    dark = mode == "dark"
    a = lambda c, alpha: c + alpha  # noqa: E731  hex + 2-digit alpha
    editor_bg = t["surface_base"]
    chrome = t["surface_sunken"] if dark else t["surface_raised"]
    panel = t["surface_sunken"] if dark else t["surface_raised"]
    status = {"error": t["danger"], "warning": t["warning"], "success": t["success"],
              "info": t["info"], "hint": t["ink_faint"], "created": t["success"],
              "deleted": t["danger"], "modified": t["warning"], "conflict": t["syn_orange"],
              "renamed": t["accent"], "ignored": t["ink_faint"], "hidden": t["ink_faint"],
              "predictive": t["ink_faint"], "unreachable": t["ink_faint"]}
    style = {
        "background": chrome,
        "border": t["border"], "border.variant": mix(t["border"], chrome, 0.5),
        "border.focused": t["accent"], "border.selected": t["accent"],
        "border.transparent": "#00000000", "border.disabled": t["border"],
        "elevated_surface.background": t["surface_raised"],
        "surface.background": panel,
        "element.background": t["surface_raised"], "element.hover": t["surface_hover"],
        "element.active": t["border_strong"], "element.selected": t["surface_hover"],
        "element.disabled": t["surface_raised"],
        "drop_target.background": a(t["accent"], "33"),
        "ghost_element.background": "#00000000", "ghost_element.hover": a(t["surface_hover"], "CC"),
        "ghost_element.active": t["surface_hover"], "ghost_element.selected": t["surface_hover"],
        "ghost_element.disabled": "#00000000",
        "text": t["ink"], "text.muted": t["ink_muted"], "text.placeholder": t["ink_faint"],
        "text.disabled": t["ink_faint"], "text.accent": t["accent"],
        "icon": t["ink_muted"], "icon.muted": t["ink_faint"], "icon.disabled": t["ink_faint"],
        "icon.placeholder": t["ink_faint"], "icon.accent": t["accent"],
        "status_bar.background": chrome, "title_bar.background": chrome,
        "title_bar.inactive_background": chrome, "toolbar.background": editor_bg,
        "tab_bar.background": chrome, "tab.inactive_background": chrome,
        "tab.active_background": editor_bg,
        "search.match_background": a(t["accent"], "44"),
        "panel.background": panel, "panel.focused_border": t["accent"],
        "pane.focused_border": a(t["accent"], "00"),
        "scrollbar.thumb.background": a(t["ink_faint"], "4D"),
        "scrollbar.thumb.hover_background": a(t["ink_faint"], "80"),
        "scrollbar.thumb.border": "#00000000",
        "scrollbar.track.background": "#00000000", "scrollbar.track.border": "#00000000",
        "editor.foreground": t["ink_body"], "editor.background": editor_bg,
        "editor.gutter.background": editor_bg, "editor.subheader.background": t["surface_raised"],
        "editor.active_line.background": a(t["surface_raised"], "99" if dark else "CC"),
        "editor.highlighted_line.background": t["surface_raised"],
        "editor.line_number": t["border_strong"] if dark else "#9AA4B6",
        "editor.active_line_number": t["ink"],
        "editor.invisible": t["border_strong"], "editor.wrap_guide": a(t["border"], "AA"),
        "editor.active_wrap_guide": t["border_strong"],
        "editor.document_highlight.read_background": a(t["accent"], "26"),
        "editor.document_highlight.write_background": a(t["accent"], "40"),
        "terminal.background": t["term_bg"], "terminal.foreground": t["term_fg"],
        "terminal.bright_foreground": t["ink"], "terminal.dim_foreground": t["ink_muted"],
        "link_text.hover": t["accent"],
    }
    for n, (normal, bright) in t["ansi"].items():
        style["terminal.ansi.%s" % n] = normal
        style["terminal.ansi.bright_%s" % n] = bright
        style["terminal.ansi.dim_%s" % n] = mix(normal, t["term_bg"], 0.35)
    for k, v in status.items():
        style[k] = v
        style[k + ".background"] = a(v, "1A")
        style[k + ".border"] = a(v, "55")
    cursors = [t["accent"], NORD["nord15"], NORD["nord14"], NORD["nord12"], NORD["nord13"], NORD["nord7"]]
    style["players"] = [{"cursor": c, "background": c, "selection": a(c, "3D")} for c in cursors]

    def s(color, italic=False, weight=None):
        return {"color": color, "font_style": "italic" if italic else None, "font_weight": weight}

    syn = {
        "attribute": s(t["syn_attr"]), "boolean": s(t["syn_keyword"]),
        "comment": s(t["syn_comment"], italic=True), "comment.doc": s(t["syn_comment"], italic=True),
        "constant": s(t["syn_keyword"]), "constructor": s(t["syn_type"]),
        "embedded": s(t["syn_variable"]), "emphasis": s(t["accent"], italic=True),
        "emphasis.strong": s(t["syn_orange"], weight=700), "enum": s(t["syn_type"]),
        "function": s(t["syn_function"]), "hint": s(t["ink_faint"], italic=True),
        "keyword": s(t["syn_keyword"]), "label": s(t["syn_type"]),
        "link_text": s(t["syn_function"]), "link_uri": s(t["syn_type"], italic=True),
        "number": s(t["syn_number"]), "operator": s(t["syn_keyword"]),
        "predictive": s(t["ink_faint"], italic=True), "preproc": s(t["syn_preproc"]),
        "primary": s(t["syn_variable"]), "property": s(t["syn_variable"]),
        "punctuation": s(t["syn_punct"]), "punctuation.bracket": s(t["ink_muted"]),
        "punctuation.delimiter": s(t["ink_muted"]), "punctuation.list_marker": s(t["syn_function"]),
        "punctuation.special": s(t["syn_escape"]), "string": s(t["syn_string"]),
        "string.escape": s(t["syn_escape"]), "string.regex": s(t["syn_escape"]),
        "string.special": s(t["syn_escape"]), "string.special.symbol": s(t["syn_type"]),
        "tag": s(t["syn_keyword"]), "text.literal": s(t["syn_string"]),
        "title": s(t["syn_function"], weight=700), "type": s(t["syn_type"]),
        "variable": s(t["syn_variable"]), "variable.special": s(t["syn_keyword"]),
        "variant": s(t["syn_type"]),
    }
    style["syntax"] = syn
    return {"name": t["name"] + " (Chris)", "appearance": mode, "style": style}


def zed():
    doc = {"$schema": "https://zed.dev/schema/themes/v0.2.0.json",
           "name": "Nord (Chris)", "author": "Chris",
           "themes": [zed_theme("dark"), zed_theme("light")]}
    write("zed/themes/nord-chris.json", json.dumps(doc, indent=2) + "\n")


# ---------- Brave / Chromium theme ----------
def brave(mode):
    t = THEMES[mode]
    c = lambda h: list(rgb(h))  # noqa: E731
    frame = t["surface_sunken"] if mode == "dark" else t["surface_hover"]
    toolbar = t["surface_base"]
    manifest = {
        "manifest_version": 3, "version": "1.0.0",
        "name": t["name"] + " (Chris)",
        "description": "Nord from Chris's design system",
        "theme": {"colors": {
            "frame": c(frame), "frame_inactive": c(frame),
            "frame_incognito": c(THEMES["dark"]["surface_sunken"]),
            "frame_incognito_inactive": c(THEMES["dark"]["surface_sunken"]),
            "toolbar": c(toolbar), "toolbar_text": c(t["ink"]),
            "toolbar_button_icon": c(t["ink_muted"]),
            "tab_text": c(t["ink"]), "tab_background_text": c(t["ink_muted"]),
            "tab_background_text_inactive": c(t["ink_muted"]),
            "bookmark_text": c(t["ink"]),
            "omnibox_background": c(t["surface_raised"]), "omnibox_text": c(t["ink"]),
            "ntp_background": c(t["surface_base"]), "ntp_text": c(t["ink"]),
            "ntp_link": c(t["accent"]),
            "button_background": c(t["surface_raised"]),
        }, "properties": {"ntp_background_alignment": "bottom"}},
    }
    write("brave/nord-%s/manifest.json" % mode, json.dumps(manifest, indent=2) + "\n")


# ---------- icons (recolour themselves via KDE's ColorScheme classes) ----------
def _snowflake():
    """Six-armed flake; each stroke carries the ColorScheme class so QtSvg/KIconLoader recolour it."""
    import math
    segs = []
    for k in range(6):
        ang = math.radians(60 * k)
        def pt(x, y):
            # rotate (x,y) relative to centre 12,12
            dx, dy = x - 12, y - 12
            return (12 + dx * math.cos(ang) - dy * math.sin(ang), 12 + dx * math.sin(ang) + dy * math.cos(ang))
        a, b = pt(12, 12), pt(12, 2.5)
        c, d, e = pt(9.3, 4.4), pt(12, 6.3), pt(14.7, 4.4)
        segs.append("M%.2f %.2fL%.2f %.2f" % (a + b))
        segs.append("M%.2f %.2fL%.2f %.2fL%.2f %.2f" % (c + d + e))
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <style id="current-color-scheme" type="text/css">.ColorScheme-Highlight{color:#88C0D0}</style>
  <path class="ColorScheme-Highlight" style="fill:none;stroke:currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="%s"/>
</svg>
""" % " ".join(segs)


MODE_ICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <style id="current-color-scheme" type="text/css">.ColorScheme-Text{color:#ECEFF4}</style>
  <circle class="ColorScheme-Text" style="fill:none;stroke:currentColor" cx="12" cy="12" r="8.2" stroke-width="1.8"/>
  <path class="ColorScheme-Text" style="fill:currentColor" d="M12 3.8a8.2 8.2 0 0 1 0 16.4z"/>
</svg>
"""


def icons():
    write("icons/nord-snowflake.svg", _snowflake())
    write("icons/nord-mode.svg", MODE_ICON)


# ---------- report ----------
def report(groups_by_mode):
    print("WCAG contrast (text needs >= 4.5, large/UI >= 3.0)")
    worst = []
    for mode, groups in groups_by_mode.items():
        for g, v in groups.items():
            for fgk in ("ForegroundNormal", "ForegroundInactive", "ForegroundLink",
                        "ForegroundNegative", "ForegroundNeutral", "ForegroundPositive"):
                r = contrast(v[fgk], v["BackgroundNormal"])
                if r < 4.5:
                    worst.append((r, mode, g, fgk, v[fgk], v["BackgroundNormal"]))
        t = THEMES[mode]
        for k in [k for k in t if k.startswith("syn_")]:
            r = contrast(t[k], t["surface_base"])
            if r < 4.5:
                worst.append((r, mode, "zed-editor", k, t[k], t["surface_base"]))
    if not worst:
        print("  all pairs pass 4.5:1")
    for r, *rest in sorted(worst):
        print("  %.2f  %-5s %-22s %-20s %s on %s" % (r, *rest))


if __name__ == "__main__":
    gm = {m: kde_colors(m) for m in ("dark", "light")}
    for m in ("dark", "light"):
        konsole(m)
        brave(m)
    zed()
    icons()
    report(gm)
