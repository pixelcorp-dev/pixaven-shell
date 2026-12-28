#!/usr/bin/env bash
# pixaven dock helper (nwg-dock-hyprland, a GTK dock for Hyprland).
#
#   dock.sh start     start the dock in the background (autostart uses this)
#   dock.sh stop      stop the dock
#   dock.sh restart   apply new pinned apps or a new style.css
#   dock.sh toggle    show / hide the dock
#
# Pinned apps are one app class per line in ~/.cache/nwg-dock-pinned. The
# pixaven launcher adds and removes lines there when you right-click an app
# (Pin to dock / Unpin), then calls `dock.sh restart`.
#
# Settings > Dock writes ~/.config/pixaven/dock.env (DOCK_AUTOHIDE=0 or 1).

set -euo pipefail

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}"
CACHE_DIR="${XDG_CACHE_HOME:-$HOME/.cache}"
PIN_FILE="$CACHE_DIR/nwg-dock-pinned"
DOCK="nwg-dock-hyprland"
DOCK_ENV="$CONFIG_DIR/pixaven/dock.env"

DOCK_AUTOHIDE=0
DOCK_ICON=44
# shellcheck disable=SC1090
[ -r "$DOCK_ENV" ] && . "$DOCK_ENV"

mkdir -p "$CACHE_DIR" "$CONFIG_DIR/nwg-dock-hyprland"

# First run: pin a few friendly default apps.
if [ ! -f "$PIN_FILE" ]; then
    printf '%s\n' "firefox" "kitty" "thunar" >"$PIN_FILE"
fi

# Nine-dot app drawer button. install.sh installs logos/app-drawer.svg as the
# icon `pixaven-apps`; fall back to the theme's app-grid icon.
ICON_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor/scalable/apps"
DOCK_LAUNCHER_ICON="view-app-grid-symbolic"
[ -f "$ICON_DIR/pixaven-apps.svg" ] && DOCK_LAUNCHER_ICON="pixaven-apps"

ARGS=(
    -p bottom
    -a center
    -i "$DOCK_ICON"
    -lp start
    -ico "$DOCK_LAUNCHER_ICON"
    -c "$CONFIG_DIR/hypr/scripts/launcher.sh"
    -s style.css
    -mb 10
    -l overlay
    -hd 0
)

# Decide the dock mode. If the user wants auto-hide AND there is a window on
# the screen, use auto-hide (-d, instant hotspot). Otherwise keep the dock
# resident (-r) so it stays visible when the desktop is empty.
WINDOWS_PRESENT=0
if command -v hyprctl >/dev/null 2>&1; then
    WINDOWS_PRESENT="$(hyprctl clients -j 2>/dev/null | python3 -c 'import sys,json; d=json.load(sys.stdin); print(sum(1 for w in d if not w.get("hidden") and not str(w.get("workspace",{}).get("name","")).startswith("special:")))' 2>/dev/null || echo 0)"
fi
if [ "$DOCK_AUTOHIDE" = "1" ] && [ "$WINDOWS_PRESENT" != "0" ]; then
    ARGS+=(-d) # show on hover of the bottom edge, hide when the mouse leaves
else
    ARGS+=(-r) # stay visible
fi

if ! command -v "$DOCK" >/dev/null 2>&1; then
    notify-send "pixaven dock" "nwg-dock-hyprland is not installed. Run: bash install.sh" 2>/dev/null || true
    exit 1
fi

case "${1:-start}" in
    start)
        # a second copy would exit by itself, so this is safe
        exec "$DOCK" "${ARGS[@]}"
        ;;
    stop)
        pkill -x "$DOCK" 2>/dev/null || true
        ;;
    restart)
        pkill -x "$DOCK" 2>/dev/null || true
        sleep 0.4
        nohup setsid "$DOCK" "${ARGS[@]}" >/dev/null 2>&1 &
        ;;
    toggle)
        if pidof "$DOCK" >/dev/null 2>&1; then
            pkill -RTMIN+1 -x "$DOCK" 2>/dev/null || true
        else
            nohup setsid "$DOCK" "${ARGS[@]}" >/dev/null 2>&1 &
        fi
        ;;
    *)
        echo "usage: dock.sh [start|stop|restart|toggle]" >&2
        exit 2
        ;;
esac
