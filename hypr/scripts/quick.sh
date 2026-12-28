#!/usr/bin/env bash
# pixaven quick settings (top bar drop-down cards).
#
#   quick.sh network     Wi-Fi card
#   quick.sh bluetooth   Bluetooth card
#   quick.sh battery     battery card
#   quick.sh audio       sound card
#   quick.sh power       power menu
#
# Clicking the same bar button again closes the card. Clicking another bar
# button switches the card to that page.

set -euo pipefail

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}"
APP="$CONFIG_DIR/pixaven/quick.py"
PAGE="${1:-power}"
MATCH="python3 .*pixaven/quick\\.py"

# Toggle: the same page is open, so close it.
if pgrep -f "$MATCH" >/dev/null 2>&1; then
    if pgrep -af "$MATCH" | grep -q "quick\\.py $PAGE\\b"; then
        pkill -f "$MATCH" 2>/dev/null || true
        exit 0
    fi
    pkill -f "$MATCH" 2>/dev/null || true
    sleep 0.12
fi

if [ -f "$APP" ]; then
    exec python3 "$APP" "$PAGE"
fi

notify-send "pixaven quick settings" "pixaven/quick.py was not found. Run: bash install.sh --skip-packages" 2>/dev/null || true
exit 1
