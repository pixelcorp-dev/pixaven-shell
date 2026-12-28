#!/usr/bin/env bash
# Pixelated Heaven power menu (SUPER + SHIFT + E).
# Uses the pixaven quick power card; falls back to a rofi list if GTK is missing.

set -euo pipefail

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}"
QUICK="$CONFIG_DIR/pixaven/quick.py"
QUICK_SH="$CONFIG_DIR/hypr/scripts/quick.sh"

if [ -f "$QUICK" ] && [ -x "$QUICK_SH" ] && \
    python3 -c 'import gi; gi.require_version("Gtk", "4.0"); gi.require_version("Gtk4LayerShell", "1.0"); from gi.repository import Gtk' >/dev/null 2>&1; then
    exec "$QUICK_SH" power
fi

entries=("lock" "logout" "suspend" "reboot" "shutdown")

choice="$(printf '%s\n' "${entries[@]}" |
    rofi -dmenu -i -p "Power" -theme-str 'window { width: 320px; } listview { lines: 5; columns: 1; }')" || exit 0

case "$choice" in
    lock) loginctl lock-session ;;
    logout) hyprctl dispatch 'hl.dsp.exit()' ;;
    suspend) systemctl suspend ;;
    reboot)
        confirm="$(printf '%s\n' "yes" "no" | rofi -dmenu -i -p "Reboot?")" || exit 0
        [ "$confirm" = "yes" ] && systemctl reboot
        ;;
    shutdown)
        confirm="$(printf '%s\n' "yes" "no" | rofi -dmenu -i -p "Shut down?")" || exit 0
        [ "$confirm" = "yes" ] && systemctl poweroff
        ;;
esac
