# nord-plasma

Nord for KDE Plasma 6, built from the **Chris** design system (Polar Night / Snow Storm tokens, Google Sans). It covers Plasma and your apps, with a top bar, a floating dock, and a one-key light/dark toggle. It uses only official Arch/CachyOS packages; there's no AUR and no third-party theme downloads.

| Dark | Light |
| --- | --- |
| ![dark](docs/preview-dark.png) | ![light](docs/preview-light.png) |

*These previews are mockups drawn from the same palette, not screenshots.*

## Install

```sh
git clone <this repo> ~/nord-plasma && cd ~/nord-plasma
./install.sh            # or: --light, --no-layout, --no-packages
```

Then log out and back in once.

Before it changes anything, the installer copies your Plasma/KWin/Konsole/GTK/Zed config to `~/.local/state/nord-plasma/backups/<timestamp>/`. `./uninstall.sh` puts that copy back and removes everything the installer added.

## What you get

**Desktop**
- **Color schemes** `NordDark` / `NordLight`. These are mapped to your tokens:
  - window = `surface-base`
  - views and inputs = `surface-raised` (dark)
  - selection = `accent` / `on-accent`
  - negative/neutral/positive = `danger` / `warning` / `success`
  - Lock/logout/OSD surfaces stay Polar Night in both modes.
- **Plasma style, app style and window decoration**: Breeze, which takes its colors from the scheme. You get no stale SVG themes, and Plasma updates can't break it. The decoration is borderless with a centered title, no outline, large shadows, and minimize/maximize/close only.
- **Blur** behind panels, menus (Breeze menus at 90% opacity) and Konsole.
- **Icons**: Papirus with Nord ("nordic") folders. These come as tiny overlay themes in `~/.local/share/icons`, built from symlinks into the repo's Papirus. Pacman updates keep working, and nothing in `/usr` is touched.
- **Fonts**: Google Sans for the UI and Google Sans Code for monospace, pulled from `github.com/google/fonts` (OFL). The installer sparse-clones just those two folders.
- **Panels**
  - Top bar: a snowflake Kickoff, the global menu, the clock in the center, then the light/dark toggle and the system tray.
  - Floating, auto-dodging bottom dock: Dolphin, Brave, Zed, Konsole, Steam (if installed), System Settings, then Trash.
- **Wallpaper** "Nord Ranges": a procedural 4K wallpaper with an aurora over ridgelines at night and winter haze by day. One Plasma wallpaper package ships both variants, and Plasma swaps it automatically with the scheme. It's also used on the lock screen.
- **Global themes** "Nord Dark" / "Nord Light" in System Settings → Colors & Themes, each with its own splash screen: a turning snowflake over a thin progress line.

**Apps**
- **Konsole**: profiles "Nord Dark" / "Nord Light" with Google Sans Code 11, centered 16px margins, a hidden scrollbar, an I-beam cursor in the accent color, and light translucency + blur. The light profile uses darkened ANSI colors so they stay readable on Snow Storm.
- **Zed**: the theme family "Nord (Chris)" with Dark and Light variants. `"mode": "system"` follows the toggle. If you already have a `settings.json`, the installer leaves it alone and prints the lines to merge in.
- **GTK / libadwaita / Flatpak**: Plasma's gtkconfig rebuilds GTK colors from the scheme. Flatpak apps get read access to those and to your icons, plus the Breeze GTK runtime theme.
- **Brave**: see below.

## Light/dark toggle

Use any of these:
- `Meta+Shift+T`
- the half-moon button in the top bar
- `nord-mode [toggle|dark|light|status]`

The switch changes:
- the color scheme
- the icons
- Konsole, including terminals that are already open
- the global-theme/splash record
- the wallpaper (it follows the scheme)

An OSD confirms the switch. Zed, Brave and GTK apps follow on their own through the desktop portal's `color-scheme`.

## Brave

Chromium themes can't be installed from a script, so pick one of these:

1. **Recommended:** Settings → Appearance → Theme → **QT**, and Brave colors → **Same as device**. Brave then paints its frame from the KDE scheme and follows the toggle.
2. Fixed theme: open `brave://extensions`, turn on Developer mode, click **Load unpacked**, and choose `~/.local/share/nord-plasma/brave/nord-dark` (or `nord-light`).

## Customizing

Everything is generated from one file:

```sh
$EDITOR src/palette.py      # tokens, syntax colors, ANSI colors
python3 src/build.py        # regenerates schemes, Konsole, Zed, Brave, icons + prints a WCAG report
python3 src/wallpaper.py    # new SVG sources (change SEED for a different range)
python3 src/mockup.py       # refresh preview images
./install.sh --no-layout    # re-apply without touching your panels
```

The contrast report currently flags only two kinds of color:
- Canonical Nord orange and purple in dark-mode syntax (4.4:1), kept on purpose.
- Inactive text on a selected row (secondary text by design).

## Notes

- This targets Plasma 6 on Wayland and was written against the KDE scripting API. I couldn't run it on your machine, so treat the first run as a test drive; the backup is there for that.
- The installer pins the top bar flush to the edge by editing `plasmashellrc` while plasmashell is briefly stopped. If your Plasma version stores that setting somewhere else, the bar just ends up floating too; you can change it with right-click → Edit Mode → *Floating*.
- These icons recolor themselves to the scheme through KDE's `ColorScheme-*` SVG classes:
  - the Kickoff snowflake (`nord-snowflake`)
  - the toggle (`nord-mode`)
