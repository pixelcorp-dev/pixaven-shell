#!/usr/bin/env bash
# Pixelated Heaven screenshot helper.
#   screenshot.sh region   pick an area with slurp   (SUPER + SHIFT + S)
#   screenshot.sh full     the whole screen          (Print)
# Saves to ~/Pictures/Screenshots, copies to the clipboard and sends a toast.
# Needs: grim, slurp, wl-clipboard, libnotify (notify-send).

set -euo pipefail

mode="${1:-region}"
dir="${XDG_PICTURES_DIR:-$HOME/Pictures}/Screenshots"
mkdir -p "$dir"
stamp="$(date +%Y-%m-%d_%H-%M-%S)"
file="$dir/Pixaven_${stamp}.png"

case "$mode" in
    region)
        if ! command -v slurp >/dev/null || ! command -v grim >/dev/null; then
            notify-send "Screenshot" "Install grim and slurp first." 2>/dev/null || true
            exit 1
        fi
        geom="$(slurp)" || exit 0 # Esc cancels
        grim -g "$geom" "$file"
        ;;
    full)
        grim "$file"
        ;;
    *)
        echo "usage: screenshot.sh [region|full]" >&2
        exit 2
        ;;
esac

# clipboard (wl-copy forks and serves the selection in the background)
if command -v wl-copy >/dev/null; then
    wl-copy --type image/png <"$file" || true
fi

# toast
if command -v notify-send >/dev/null; then
    notify-send -i "$file" "Screenshot saved" "$(basename "$file")" || true
fi

echo "$file"
