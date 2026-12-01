#!/usr/bin/env bash
# nord-plasma installer: Nord (Chris design system) for KDE Plasma 6 + apps.
#
#   ./install.sh               full install, starts in dark mode
#   ./install.sh --light       start in light mode
#   ./install.sh --no-layout   keep your current panels (themes only)
#   ./install.sh --no-packages skip pacman (you install deps yourself)
#
# Only official Arch/CachyOS packages. No AUR. Everything else is written
# from this repo into ~/.local and ~/.config, with a backup taken first.
set -euo pipefail

REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
DATA=${XDG_DATA_HOME:-$HOME/.local/share}
CONF=${XDG_CONFIG_HOME:-$HOME/.config}
STATE=${XDG_STATE_HOME:-$HOME/.local/state}/nord-plasma
BIN=$HOME/.local/bin
STAMP=$(date +%Y%m%d-%H%M%S)
BACKUP=$STATE/backups/$STAMP

START_MODE=dark
DO_LAYOUT=1
DO_PACKAGES=1
for arg in "$@"; do
    case "$arg" in
        --light) START_MODE=light ;;
        --dark) START_MODE=dark ;;
        --no-layout) DO_LAYOUT=0 ;;
        --no-packages) DO_PACKAGES=0 ;;
        -h | --help) sed -n '2,11p' "$0"; exit 0 ;;
        *) echo "unknown option: $arg" >&2; exit 2 ;;
    esac
done

# ---------- pretty output ----------
c_frost=$'\e[38;2;136;192;208m' c_green=$'\e[38;2;163;190;140m' c_yellow=$'\e[38;2;235;203;139m'
c_dim=$'\e[38;2;180;188;201m' c_off=$'\e[0m'
step() { printf '%s❄%s %s\n' "$c_frost" "$c_off" "$*"; }
ok() { printf '  %s✓%s %s\n' "$c_green" "$c_off" "$*"; }
warn() { printf '  %s!%s %s\n' "$c_yellow" "$c_off" "$*"; }
note() { printf '  %s%s%s\n' "$c_dim" "$*" "$c_off"; }

# ---------- preflight ----------
[[ $EUID -ne 0 ]] || { echo "Run as your normal user, not root (sudo is used only for pacman)." >&2; exit 1; }
[[ ${XDG_CURRENT_DESKTOP:-} == *KDE* ]] || { echo "Run this from inside a Plasma session." >&2; exit 1; }

step "Packages (official repos only)"
need=(papirus-icon-theme git qt6-tools kconfig breeze breeze-gtk kde-gtk-config xdg-desktop-portal-kde fontconfig)
if ((DO_PACKAGES)); then
    mapfile -t missing < <(pacman -T "${need[@]}" || true)
    if ((${#missing[@]})); then
        note "installing: ${missing[*]}"
        sudo pacman -S --needed --noconfirm "${missing[@]}"
    fi
    ok "dependencies present"
else
    note "skipped (--no-packages); needs: ${need[*]}"
fi
QDBUS=$(command -v qdbus6 || command -v qdbus || true)
[[ -n $QDBUS ]] || { echo "qdbus6 not found (package qt6-tools)." >&2; exit 1; }
kw() { kwriteconfig6 "$@"; }

# ---------- backup ----------
step "Backing up current config → ${BACKUP/#$HOME/~}"
mkdir -p "$BACKUP"
BACKUP_FILES=(kdeglobals kwinrc breezerc plasmashellrc plasma-org.kde.plasma.desktop-appletsrc
    kscreenlockerrc ksplashrc konsolerc kglobalshortcutsrc kcminputrc plasmarc
    gtk-3.0/settings.ini gtk-4.0/settings.ini zed/settings.json)
for f in "${BACKUP_FILES[@]}"; do
    if [[ -e $CONF/$f ]]; then
        mkdir -p "$BACKUP/$(dirname "$f")"
        cp -a "$CONF/$f" "$BACKUP/$f"
    fi
done
printf '%s\n' "${BACKUP_FILES[@]}" >"$BACKUP/.files"
ln -sfn "$BACKUP" "$STATE/backups/latest"
ok "saved ${#BACKUP_FILES[@]} candidates (uninstall.sh restores them)"

# ---------- fonts ----------
step "Fonts: Google Sans + Google Sans Code (OFL, from github.com/google/fonts)"
if fc-list : family | grep -qx 'Google Sans' && fc-list : family | grep -qx 'Google Sans Code'; then
    ok "already installed"
else
    tmp=$(mktemp -d)
    trap 'rm -rf "$tmp"' EXIT
    git clone -q --depth 1 --filter=blob:none --sparse https://github.com/google/fonts "$tmp/fonts"
    git -C "$tmp/fonts" sparse-checkout set ofl/googlesans ofl/googlesanscode
    mkdir -p "$DATA/fonts/google-sans"
    cp "$tmp"/fonts/ofl/googlesans/*.ttf "$tmp"/fonts/ofl/googlesanscode/*.ttf "$tmp"/fonts/ofl/googlesans/OFL.txt "$DATA/fonts/google-sans/"
    fc-cache -f "$DATA/fonts" >/dev/null
    ok "installed to ${DATA/#$HOME/~}/fonts/google-sans"
fi

# ---------- theme files ----------
step "Theme files"
install -Dm644 -t "$DATA/color-schemes" "$REPO"/color-schemes/*.colors
install -Dm644 -t "$DATA/konsole" "$REPO"/konsole/*.colorscheme "$REPO"/konsole/*.profile
mkdir -p "$DATA/plasma/look-and-feel" "$DATA/wallpapers"
for p in "$REPO"/look-and-feel/*/; do
    rm -rf "$DATA/plasma/look-and-feel/$(basename "$p")"
    cp -r "$p" "$DATA/plasma/look-and-feel/"
done
rm -rf "$DATA/wallpapers/Nord" && cp -r "$REPO/wallpapers/Nord" "$DATA/wallpapers/"
install -Dm644 -t "$DATA/icons/hicolor/scalable/apps" "$REPO"/icons/*.svg
install -Dm755 "$REPO/bin/nord-mode" "$BIN/nord-mode"
ok "color schemes, Konsole profiles, global themes + splash, wallpaper, icons"

# Papirus with Nord folders, as a tiny overlay theme in ~/.local (pacman updates stay untouched).
make_papirus_overlay() {
    local name=$1 inherits=$2 src=/usr/share/icons/Papirus dst=$DATA/icons/$1
    rm -rf "$dst"
    local -a dirs=()
    local d size f target new
    for d in "$src"/*/places; do
        size=$(basename "$(dirname "$d")")
        mkdir -p "$dst/$size/places"
        for f in "$d"/*; do
            [[ -L $f ]] || continue
            target=$(readlink "$f")
            [[ $target == *-blue* ]] || continue
            new=${target//-blue/-nordic}
            [[ -e $d/$new ]] && ln -s "$d/$new" "$dst/$size/places/$(basename "$f")"
        done
        dirs+=("$size/places")
    done
    {
        printf '[Icon Theme]\nName=%s\nComment=Papirus with Nord folders\nInherits=%s,breeze,hicolor\n' "$name" "$inherits"
        printf 'Directories=%s\n\n' "$(IFS=,; echo "${dirs[*]}")"
        for d in "${dirs[@]}"; do
            # copy each directory's Size/Context/Type block from Papirus' own index
            awk -v sec="[$d]" '$0==sec{p=1;print;next} /^\[/{p=0} p' "$src/index.theme"
            echo
        done
    } >"$dst/index.theme"
}
make_papirus_overlay Papirus-Nord Papirus-Dark
make_papirus_overlay Papirus-Nord-Light Papirus-Light
ok "Papirus-Nord + Papirus-Nord-Light (nordic folders)"

# ---------- desktop look ----------
step "Plasma, KWin and Breeze settings"
sans="Google Sans,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
kw --file kdeglobals --group General --key font "$sans"
kw --file kdeglobals --group General --key menuFont "$sans"
kw --file kdeglobals --group General --key toolBarFont "Google Sans,9,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
kw --file kdeglobals --group General --key smallestReadableFont "Google Sans,8,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
kw --file kdeglobals --group General --key fixed "Google Sans Code,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
kw --file kdeglobals --group WM --key activeFont "Google Sans,10,-1,5,500,0,0,0,0,0,0,0,0,0,0,1"
kw --file kdeglobals --group KDE --key widgetStyle Breeze

# Window decoration: Breeze, borderless, centered title, minimise/maximise/close.
kw --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
kw --file kwinrc --group org.kde.kdecoration2 --key theme Breeze
kw --file kwinrc --group org.kde.kdecoration2 --key BorderSize None
kw --file kwinrc --group org.kde.kdecoration2 --key BorderSizeAuto false
kw --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnLeft ""
kw --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnRight IAX
kw --file breezerc --group Common --key OutlineIntensity OutlineOff
kw --file breezerc --group Common --key ShadowSize ShadowLarge
kw --file breezerc --group Windeco --key TitleAlignment AlignCenterFullWidth
kw --file breezerc --group Windeco --key DrawBackgroundGradient false
kw --file breezerc --group Style --key MenuOpacity 90
# Frosted glass behind panels, menus, Konsole.
kw --file kwinrc --group Plugins --key blurEnabled true
kw --file kwinrc --group Plugins --key contrastEnabled true
kw --file kwinrc --group Effect-blur --key BlurStrength 8
kw --file kwinrc --group Effect-blur --key NoiseStrength 3
"$QDBUS" org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true

plasma-apply-cursortheme breeze_cursors >/dev/null 2>&1 || true
kw --file ksplashrc --group KSplash --key Engine KSplashQML
wall_url="file://$DATA/wallpapers/Nord/"
for k in Image PreviewImage; do
    kw --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key "$k" "$wall_url"
done
ok "fonts, decoration, blur, cursor, lock screen"

# ---------- toggle: launcher + Meta+Shift+T ----------
step "Light/dark toggle"
mkdir -p "$DATA/applications"
cat >"$DATA/applications/nord-mode.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Toggle Nord Light/Dark
Comment=Switch the desktop between Nord Dark and Nord Light
Exec=$BIN/nord-mode toggle
Icon=nord-mode
Categories=Settings;DesktopSettings;
Keywords=theme;dark;light;nord;
StartupNotify=false
EOF
kw --file kglobalshortcutsrc --group services --group nord-mode.desktop --key _launch "Meta+Shift+T"
ok "Meta+Shift+T, the half-moon button, or run: nord-mode [dark|light]"

# ---------- apps ----------
step "Apps"
# Zed: themes always; settings only if you don't have any yet (never clobber yours).
install -Dm644 "$REPO/zed/themes/nord-chris.json" "$CONF/zed/themes/nord-chris.json"
if [[ ! -s $CONF/zed/settings.json ]]; then
    install -Dm644 "$REPO/zed/settings.json" "$CONF/zed/settings.json"
    ok "Zed: theme + settings (follows light/dark automatically)"
else
    ok "Zed: theme installed; merge these into your settings.json:"
    sed 's/^/      /' "$REPO/zed/settings.json"
fi

# Brave: Chromium themes can't be installed from the CLI; stage them for "Load unpacked".
mkdir -p "$DATA/nord-plasma/brave"
cp -r "$REPO"/brave/nord-dark "$REPO"/brave/nord-light "$DATA/nord-plasma/brave/"
ok "Brave: see README → Brave (QT mode, or load ${DATA/#$HOME/~}/nord-plasma/brave/nord-*)"

# GTK + libadwaita: Plasma's gtkconfig module regenerates GTK colors from the scheme.
"$QDBUS" org.kde.kded6 /kded org.kde.kded6.loadModule gtkconfig >/dev/null 2>&1 || true
if command -v flatpak >/dev/null; then
    flatpak override --user --filesystem=xdg-config/gtk-3.0:ro --filesystem=xdg-config/gtk-4.0:ro \
        --filesystem=xdg-data/icons:ro >/dev/null
    if flatpak remotes --columns=name 2>/dev/null | grep -qx flathub; then
        flatpak install --user --noninteractive -y flathub org.gtk.Gtk3theme.Breeze >/dev/null 2>&1 || true
    fi
    ok "Flatpak: GTK colors + icons exposed to sandboxed apps"
fi

# ---------- apply ----------
step "Applying Nord ${START_MODE^}"
"$BIN/nord-mode" "$START_MODE"
ok "done"

# ---------- layout ----------
if ((DO_LAYOUT)); then
    step "Panels: top bar + floating dock"
    find_desktop() { # first existing .desktop id among candidates
        local id dir
        for id in "$@"; do
            for dir in "$DATA/applications" /usr/share/applications \
                "$DATA/flatpak/exports/share/applications" /var/lib/flatpak/exports/share/applications; do
                [[ -f $dir/$id ]] && { echo "applications:$id"; return; }
            done
        done
    }
    launchers=()
    for group in "org.kde.dolphin.desktop" \
        "brave-browser.desktop brave.desktop com.brave.Browser.desktop" \
        "dev.zed.Zed.desktop zed.desktop" \
        "org.kde.konsole.desktop" \
        "steam.desktop com.valvesoftware.Steam.desktop" \
        "systemsettings.desktop"; do
        # shellcheck disable=SC2086
        l=$(find_desktop $group) && [[ -n $l ]] && launchers+=("\"$l\"")
    done
    prelude="var NORD_LAUNCHERS = [$(IFS=,; echo "${launchers[*]}")];
var NORD_TOGGLE_URL = \"file://$DATA/applications/nord-mode.desktop\";
var NORD_WALLPAPER = \"$wall_url\";"
    out=$("$QDBUS" org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript \
        "$prelude
$(cat "$REPO/plasma/layout.js")")
    read -r _ top_id _dock_id < <(grep '^NORD_PANELS' <<<"$out" || echo "x 0 0")
    ok "panels created (${#launchers[@]} dock launchers)"

    # The scripting API can't un-float a panel on every Plasma 6 release, so set it
    # in plasmashellrc while plasmashell is stopped, then bring it back.
    if [[ $top_id != 0 ]]; then
        if systemctl --user -q is-active plasma-plasmashell.service; then
            systemctl --user stop plasma-plasmashell.service
            kw --file plasmashellrc --group PlasmaViews --group "Panel $top_id" --key floating 0
            systemctl --user start plasma-plasmashell.service
        else
            kquitapp6 plasmashell >/dev/null 2>&1 || true
            kw --file plasmashellrc --group PlasmaViews --group "Panel $top_id" --key floating 0
            (setsid plasmashell >/dev/null 2>&1 &)
        fi
        ok "top bar pinned flush to the edge"
    fi
    plasma-apply-wallpaperimage "$DATA/wallpapers/Nord" >/dev/null 2>&1 || true
fi

echo
step "All set. Log out and back in once so the splash, shortcut and fonts settle everywhere."
note "Toggle: Meta+Shift+T · Undo everything: ./uninstall.sh"
