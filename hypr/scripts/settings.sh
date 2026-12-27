#!/usr/bin/env bash
# Open the pixaven Settings app.
# Settings edits theme, monitors, input devices, keybinds, dock, bar and more.
# It writes ~/.config/pixaven/user.lua + ~/.config/pixaven/keybinds.json and
# reloads Hyprland for you.

set -euo pipefail

CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
APP="$CFG/pixaven/settings.py"

if [ ! -f "$APP" ]; then
    notify-send "pixaven Settings" "settings.py not found. Run install.sh again." 2>/dev/null || true
    exit 1
fi

if ! python3 -c 'import gi; gi.require_version("Gtk", "4.0"); from gi.repository import Gtk' >/dev/null 2>&1; then
    notify-send "pixaven Settings" "Python GTK 4 is not installed. Run: bash install.sh" 2>/dev/null || true
    exit 1
fi

exec python3 "$APP" "$@"
