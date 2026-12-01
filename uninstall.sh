#!/usr/bin/env bash
# Restore the config backed up by install.sh and remove everything it added.
#   ./uninstall.sh              restore the most recent backup
#   ./uninstall.sh 20261130-2145  restore a specific one (see ~/.local/state/nord-plasma/backups)
#   ./uninstall.sh --keep-fonts   leave Google Sans installed
set -euo pipefail

DATA=${XDG_DATA_HOME:-$HOME/.local/share}
CONF=${XDG_CONFIG_HOME:-$HOME/.config}
STATE=${XDG_STATE_HOME:-$HOME/.local/state}/nord-plasma
KEEP_FONTS=0
WHICH=latest
for arg in "$@"; do
    case "$arg" in
        --keep-fonts) KEEP_FONTS=1 ;;
        *) WHICH=$arg ;;
    esac
done
BACKUP=$STATE/backups/$WHICH
[[ -d $BACKUP ]] || { echo "No backup at $BACKUP" >&2; exit 1; }
QDBUS=$(command -v qdbus6 || command -v qdbus || true)

# Stop plasmashell first so it can't write its in-memory layout over the restored one.
restart_shell=0
if systemctl --user -q is-active plasma-plasmashell.service; then
    systemctl --user stop plasma-plasmashell.service
    restart_shell=1
fi

while IFS= read -r f; do
    [[ -n $f ]] || continue
    if [[ -e $BACKUP/$f ]]; then
        mkdir -p "$CONF/$(dirname "$f")"
        cp -a "$BACKUP/$f" "$CONF/$f"
    elif [[ $f != zed/settings.json ]]; then
        rm -f "$CONF/$f" # didn't exist before install: back to Plasma defaults
    fi
done <"$BACKUP/.files"

rm -f "$DATA"/color-schemes/Nord{Dark,Light}.colors \
    "$DATA"/konsole/Nord{Dark,Light}.colorscheme "$DATA/konsole/Nord Dark.profile" "$DATA/konsole/Nord Light.profile" \
    "$DATA"/icons/hicolor/scalable/apps/nord-{snowflake,mode}.svg \
    "$DATA/applications/nord-mode.desktop" "$HOME/.local/bin/nord-mode" \
    "$CONF/zed/themes/nord-chris.json"
rm -rf "$DATA"/plasma/look-and-feel/org.chris.nord.{dark,light} "$DATA/wallpapers/Nord" \
    "$DATA"/icons/Papirus-Nord{,-Light} "$DATA/nord-plasma"
((KEEP_FONTS)) || { rm -rf "$DATA/fonts/google-sans" && fc-cache -f >/dev/null 2>&1 || true; }

if ((restart_shell)); then
    systemctl --user start plasma-plasmashell.service
else
    (setsid plasmashell --replace >/dev/null 2>&1 &)
fi
[[ -n $QDBUS ]] && "$QDBUS" org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
echo "Restored $(basename "$(readlink -f "$BACKUP")"). Log out and back in to finish."
