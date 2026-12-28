#!/usr/bin/env bash
# pixaven window helper: minimize, restore, maximize.
#
#   window.sh minimize   send the active window to the dock (hidden workspace)
#   window.sh restore    bring back the last minimized window
#   window.sh maximize   toggle maximize for the active window (like Windows)
#   window.sh close      close the active window
#
# Hyprland (0.57) has no built-in minimize. We use the official Hyprland wiki
# pattern: tag the window and move it to a hidden special workspace. The dock
# keeps its icon, and `restore` brings it back to the current workspace.
#
# NOTE for Hyprland 0.57+: the config is Lua, so runtime commands use the Lua
# dispatch form (`hyprctl dispatch 'hl.dsp...'`), not the old string form.

set -euo pipefail

run_lua() {
    # $1 = Lua chunk (multi-line). hyprctl eval runs it inside Hyprland.
    if ! command -v hyprctl >/dev/null 2>&1; then
        notify-send "pixaven" "hyprctl not found. Are you in a Hyprland session?" 2>/dev/null || true
        exit 1
    fi
    hyprctl eval "$1" >/dev/null
}

MINIMIZE_LUA='
local w = hl.get_active_window()
if w == nil then
    for _, candidate in ipairs(hl.get_windows()) do
        if not candidate.minimized then
            w = candidate
            break
        end
    end
end
if w == nil then return end
hl.dispatch(hl.dsp.window.tag({ tag = "minimized", window = w }))
hl.dispatch(hl.dsp.window.move({ workspace = "special:minimized", follow = false, window = w }))
'

RESTORE_LUA='
local ws = hl.get_active_workspace()
local list = hl.get_windows({ tag = "minimized" })
if #list == 0 then return end
local w = list[#list]
hl.dispatch(hl.dsp.window.move({ workspace = ws, window = w }))
hl.dispatch(hl.dsp.window.clear_tags({ window = w }))
hl.dispatch(hl.dsp.focus({ window = w }))
'

case "${1:-minimize}" in
    minimize)
        run_lua "$MINIMIZE_LUA"
        ;;
    restore)
        run_lua "$RESTORE_LUA"
        ;;
    maximize)
        hyprctl dispatch 'hl.dsp.window.fullscreen({ mode = "maximized", action = "toggle" })' >/dev/null
        ;;
    close)
        hyprctl eval 'hl.dispatch(hl.dsp.window.close())' >/dev/null
        ;;
    *)
        echo "usage: window.sh [minimize|restore|maximize|close]" >&2
        exit 2
        ;;
esac
