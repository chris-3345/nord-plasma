"""Single source of truth for the rice: Nord + Chris's design-system tokens.

Raw Nord values are the canonical palette. Semantic tokens come from the
"Chris" design system (tokens.json) so the desktop matches Cartulary & co.
Everything else in this repo is generated from this file by build.py.
"""

NORD = {
    "nord0": "#2E3440", "nord1": "#3B4252", "nord2": "#434C5E", "nord3": "#4C566A",
    "nord4": "#D8DEE9", "nord5": "#E5E9F0", "nord6": "#ECEFF4",
    "nord7": "#8FBCBB", "nord8": "#88C0D0", "nord9": "#81A1C1", "nord10": "#5E81AC",
    "nord11": "#BF616A", "nord12": "#D08770", "nord13": "#EBCB8B", "nord14": "#A3BE8C",
    "nord15": "#B48EAD",
}

# Semantic tokens. Values marked "ds" are copied verbatim from the design system;
# the rest are derived here (darkened Aurora/Frost for legibility on Snow Storm).
THEMES = {
    "dark": {
        "name": "Nord Dark",
        "surface_sunken": "#252A33",   # ds
        "surface_base": "#2E3440",     # ds
        "surface_raised": "#3B4252",   # ds
        "surface_hover": "#434C5E",    # ds
        "border": "#434C5E",           # ds
        "ink": "#ECEFF4",              # ds
        "ink_body": "#D8DEE9",         # nord4, long-form text / editor fg
        "ink_muted": "#B4BCC9",        # ds
        "ink_faint": "#7B88A1",        # comments, disabled-ish
        "accent": "#88C0D0",           # ds
        "accent_hover": "#81A1C1",
        "on_accent": "#2E3440",        # ds
        "danger": "#E39BA2",           # ds
        "warning": "#EBCB8B",
        "success": "#A3BE8C",
        "info": "#81A1C1",
        "visited": "#B48EAD",
        # syntax
        "syn_keyword": "#81A1C1", "syn_function": "#88C0D0", "syn_type": "#8FBCBB",
        "syn_string": "#A3BE8C", "syn_number": "#B48EAD", "syn_comment": "#939DB0",
        "syn_escape": "#EBCB8B", "syn_preproc": "#81A1C1", "syn_variable": "#D8DEE9",
        "syn_punct": "#ECEFF4", "syn_attr": "#8FBCBB", "syn_orange": "#D08770",
        # terminal: (normal, bright)
        "ansi": {
            "black": ("#3B4252", "#4C566A"), "red": ("#BF616A", "#BF616A"),
            "green": ("#A3BE8C", "#A3BE8C"), "yellow": ("#EBCB8B", "#EBCB8B"),
            "blue": ("#81A1C1", "#81A1C1"), "magenta": ("#B48EAD", "#B48EAD"),
            "cyan": ("#88C0D0", "#8FBCBB"), "white": ("#E5E9F0", "#ECEFF4"),
        },
        "term_bg": "#2E3440", "term_fg": "#D8DEE9",
    },
    "light": {
        "name": "Nord Light",
        "surface_sunken": "#D8DEE9",   # ds
        "surface_base": "#ECEFF4",     # ds
        "surface_raised": "#E5E9F0",   # ds
        "surface_hover": "#D8DEE9",    # ds
        "border": "#D8DEE9",           # ds (hairline); controls use border_strong
        "border_strong": "#BAC4D3",
        "ink": "#2E3440",              # ds
        "ink_body": "#2E3440",
        "ink_muted": "#4C566A",        # ds
        "ink_faint": "#5F6980",
        "accent": "#4C6A92",           # ds
        "accent_hover": "#5E81AC",
        "on_accent": "#ECEFF4",        # ds
        "danger": "#96474F",           # ds
        "warning": "#7A611B",          # ds (rating)
        "success": "#526E3B",
        "info": "#4C6A92",
        "visited": "#7D5A76",
        "syn_keyword": "#4C6A92", "syn_function": "#2F6E80", "syn_type": "#3B7472",
        "syn_string": "#526E3B", "syn_number": "#7D5A76", "syn_comment": "#5F6980",
        "syn_escape": "#7A611B", "syn_preproc": "#56667F", "syn_variable": "#2E3440",
        "syn_punct": "#4C566A", "syn_attr": "#3B7472", "syn_orange": "#9A5638",
        "ansi": {
            "black": ("#3B4252", "#4C566A"), "red": ("#A3505A", "#BF616A"),
            "green": ("#526E3B", "#6F8F55"), "yellow": ("#7A611B", "#8F7322"),
            "blue": ("#4C6A92", "#5E81AC"), "magenta": ("#7D5A76", "#9A7393"),
            "cyan": ("#2F6E80", "#3F8597"), "white": ("#4C566A", "#2E3440"),
        },
        "term_bg": "#ECEFF4", "term_fg": "#2E3440",
    },
}
THEMES["dark"]["border_strong"] = "#4C566A"
