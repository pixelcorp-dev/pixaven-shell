#!/usr/bin/env bash
# Pixelated Heaven power menu (rofi dmenu). Bound to SUPER + SHIFT + E.

set -euo pipefail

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
