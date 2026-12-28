#!/usr/bin/env bash
# pixaven float-small: make active window floating and resize to ~70% of monitor, centered.
set -euo pipefail
if ! command -v hyprctl >/dev/null 2>&1; then
    notify-send "pixaven" "hyprctl not found. Are you in a Hyprland session?" 2>/dev/null || true
    exit 1
fi
# Float the active window (set, not toggle, so repeated presses keep it floating)
hyprctl dispatch 'hl.dsp.window.float({ action = "set" })' >/dev/null
# Compute a size ~70% of the active monitor and resize + center
python3 - <<'PY'
import json, subprocess
monitors = json.loads(subprocess.check_output(["hyprctl", "monitors", "-j"]))
active = None
for m in monitors:
    if m.get("focused"):
        active = m
        break
if active is None:
    active = monitors[0] if monitors else {}
scale = active.get("scale", 1) or 1
w = int(active.get("width", 1920) / scale * 0.7)
h = int(active.get("height", 1080) / scale * 0.7)
if w > 0 and h > 0:
    subprocess.run(["hyprctl", "dispatch", f"resizeactive exact {w} {h}"], check=False)
# Center the window
subprocess.run(["hyprctl", "dispatch", "hl.dsp.window.center()"], check=False)
PY