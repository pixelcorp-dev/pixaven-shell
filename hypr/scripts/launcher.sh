#!/usr/bin/env bash
# pixaven launcher (SUPER + SPACE, or click the launcher button on the dock).
# Press the key again while it is open to close it.
#
# Primary launcher: `pixaven/launcher.py` (GTK 4 + gtk4-layer-shell). It runs
# as an overlay on the OVERLAY layer, so it does not appear in the dock. It has
# a left sidebar with the OS logo, OS name, user, host, theme, clock, date and
# uptime, a search bar above ONE app list with real app icons, and right-click
# on an app to pin or unpin it on the dock.
#
# Fallback launcher: rofi (rofi/launcher.rasi.tpl, same sidebar layout), which
# is also an overlay, when Python GTK 4 or gtk4-layer-shell is missing.
# `bash install.sh` installs Python GTK 4 and gtk4-layer-shell.
#
#   launcher.sh            open the launcher
#   launcher.sh --rofi     force the rofi launcher
#   launcher.sh --print    print the generated rofi theme path (debug)

set -euo pipefail

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}"
ROFI_DIR="$CONFIG_DIR/rofi"
TPL="$ROFI_DIR/launcher.rasi.tpl"
STATIC_THEME="$ROFI_DIR/theme.rasi"
OUT="${XDG_RUNTIME_DIR:-/tmp}/pixaven-rofi-${UID:-$(id -u)}.rasi"
GTK_APP="$CONFIG_DIR/pixaven/launcher.py"

# ---------------------------------------------------------- primary launcher
# Only use the GTK launcher when GTK 4 AND layer shell work. Without layer
# shell it would open as a normal window that shows up in the dock; rofi
# (below) is always an overlay.
layer_shell_ok() {
    python3 - <<'PY' >/dev/null 2>&1
import sys
from ctypes import CDLL
for name in ("libgtk4-layer-shell.so.0", "libgtk4-layer-shell.so"):
    try:
        CDLL(name, mode=2)
        break
    except OSError:
        continue
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gtk4LayerShell", "1.0")
from gi.repository import Gtk, Gtk4LayerShell
sys.exit(0 if Gtk4LayerShell.is_supported() else 1)
PY
}
GTK_MATCH="python3 .*pixaven/launcher\\.py"
if [ "${1:-}" != "--rofi" ] && [ "${1:-}" != "--print" ] && [ -f "$GTK_APP" ]; then
    # Toggle: a second press closes the open launcher.
    if pgrep -f "$GTK_MATCH" >/dev/null 2>&1; then
        pkill -f "$GTK_MATCH" 2>/dev/null || true
        exit 0
    fi
    if layer_shell_ok; then
        exec python3 "$GTK_APP" "$@"
    fi
fi

# ---------------------------------------------------------- rofi fallback
os_name="Linux"
os_logo="✦"
if [ -r /etc/os-release ]; then
    # shellcheck disable=SC1091
    . /etc/os-release
    os_name="${PRETTY_NAME:-${NAME:-Linux}}"
    case " ${ID:-} ${ID_LIKE:-} " in
        *" arch "*|*" cachyos "*|*" endeavouros "*|*" manjaro "*|*" garuda "*|*" artix "*)
            os_logo="$(printf '\uf303')" # Arch logo glyph from a Nerd Font
            ;;
    esac
fi

host="$(hostname 2>/dev/null || echo pixaven)"
user="${USER:-$(id -un 2>/dev/null || echo user)}"
clock="$(date +%H:%M)"
today="$(date +'%a, %d %b')"
uptime_txt="$(uptime -p 2>/dev/null | sed 's/^up //' || true)"
[ -n "$uptime_txt" ] || uptime_txt="just now"

theme_name="Pixelated Heaven"
shell_name="pixaven"
palette_lua="$CONFIG_DIR/hypr/modules/palette.lua"
if [ -r "$palette_lua" ]; then
    parsed="$(sed -n 's/^    name = "\(.*\)",$/\1/p' "$palette_lua" | head -n 1 || true)"
    [ -n "$parsed" ] && theme_name="$parsed"
    parsed="$(sed -n 's/^    shell = "\(.*\)",$/\1/p' "$palette_lua" | head -n 1 || true)"
    [ -n "$parsed" ] && shell_name="$parsed"
fi

esc() {
    printf '%s' "$1" | sed -e 's/[\\"&|]/\\&/g'
}

OUT_PATH=""
if [ -r "$TPL" ]; then
    {
        sed \
            -e "s|{{ROFI_DIR}}|$(esc "$ROFI_DIR")|g" \
            -e "s|{{OS_LOGO}}|$(esc "$os_logo")|g" \
            -e "s|{{OS_NAME}}|$(esc "$os_name")|g" \
            -e "s|{{SHELL}}|$(esc "$shell_name")|g" \
            -e "s|{{USER}}|$(esc "$user")|g" \
            -e "s|{{HOST}}|$(esc "$host")|g" \
            -e "s|{{THEME}}|$(esc "$theme_name")|g" \
            -e "s|{{CLOCK}}|$(esc "$clock")|g" \
            -e "s|{{DATE}}|$(esc "$today")|g" \
            -e "s|{{UPTIME}}|$(esc "$uptime_txt")|g" \
            "$TPL" >"$OUT" 2>/dev/null && OUT_PATH="$OUT"
    } || OUT_PATH=""
fi

if [ "${1:-}" = "--print" ]; then
    if [ -n "$OUT_PATH" ]; then printf '%s\n' "$OUT_PATH"; else printf '%s\n' "$STATIC_THEME"; fi
    exit 0
fi

if ! command -v rofi >/dev/null 2>&1; then
    notify-send "pixaven launcher" "Neither Python GTK 4 nor rofi is installed. Run: bash install.sh" 2>/dev/null || true
    exit 1
fi

THEME="$STATIC_THEME"
if [ -n "$OUT_PATH" ] && [ -s "$OUT_PATH" ] && rofi -theme "$OUT_PATH" -dump-theme >/dev/null 2>&1; then
    THEME="$OUT_PATH"
fi

exec rofi -show drun -theme "$THEME"
