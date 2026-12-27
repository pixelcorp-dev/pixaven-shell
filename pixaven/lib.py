"""Shared helpers for the pixaven launcher and the pixaven Settings app.

Only the Python standard library is used here, so the file can be imported
and tested without GTK. GTK is imported inside the functions that need it.
"""

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import time
from pathlib import Path

HOME = Path.home()
CFG = Path(os.environ.get("XDG_CONFIG_HOME", HOME / ".config"))
CACHE = Path(os.environ.get("XDG_CACHE_HOME", HOME / ".cache"))
STATE_DIR = CFG / "pixaven"
SETTINGS_FILE = STATE_DIR / "settings.json"
BINDS_FILE = STATE_DIR / "keybinds.json"
DOCK_ENV = STATE_DIR / "dock.env"
USER_LUA = CFG / "hypr" / "modules" / "user.lua"
PIN_FILE = CACHE / "nwg-dock-pinned"
SCRIPTS = CFG / "hypr" / "scripts"
APPS_DIR = Path(os.environ.get("XDG_DATA_HOME", HOME / ".local/share")) / "applications"


# ----------------------------------------------------------------- repo + theme

def repo_dir() -> Path | None:
    """Find the dotfiles repo (needed to recompile the theme)."""
    marker = STATE_DIR / "repo"
    candidates: list[Path] = []
    try:
        if marker.is_file():
            candidates.append(Path(marker.read_text().strip()))
    except OSError:
        pass
    candidates += [HOME / "dotfiles", HOME / "pixaven", HOME / "Pixelated-Heaven"]
    for c in candidates:
        try:
            if (c / "theme" / "theme.json").is_file():
                return c
        except OSError:
            continue
    return None


def theme_file() -> Path | None:
    repo = repo_dir()
    if repo:
        return repo / "theme" / "theme.json"
    return None


def read_theme() -> dict:
    path = theme_file()
    if path is None:
        return {}
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def write_theme(theme: dict) -> bool:
    path = theme_file()
    if path is None:
        return False
    try:
        path.write_text(json.dumps(theme, indent=2) + "\n")
        return True
    except OSError:
        return False


def compile_theme() -> tuple[bool, str]:
    """Run `node theme/apply.mjs` in the repo. Returns (ok, message)."""
    repo = repo_dir()
    node = shutil.which("node")
    if repo is None or node is None:
        return False, "node or the dotfiles repo was not found"
    try:
        res = subprocess.run(
            [node, str(repo / "theme" / "apply.mjs")],
            cwd=str(repo),
            capture_output=True,
            text=True,
            timeout=60,
        )
        return res.returncode == 0, (res.stdout + res.stderr).strip()
    except (OSError, subprocess.SubprocessError) as err:
        return False, str(err)


def regenerate_wallpaper() -> tuple[bool, str]:
    repo = repo_dir()
    node = shutil.which("node")
    if repo is None or node is None:
        return False, "node or the dotfiles repo was not found"
    try:
        res = subprocess.run(
            [node, str(repo / "theme" / "wallpaper.mjs")],
            cwd=str(repo),
            capture_output=True,
            text=True,
            timeout=180,
        )
        return res.returncode == 0, (res.stdout + res.stderr).strip()
    except (OSError, subprocess.SubprocessError) as err:
        return False, str(err)


# ------------------------------------------------------------------ processes

def run(cmd: list[str], timeout: int = 10) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None


def spawn(cmd: list[str]) -> None:
    try:
        subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL,
            start_new_session=True,
        )
    except OSError:
        pass


def notify(title: str, body: str) -> None:
    if shutil.which("notify-send"):
        spawn(["notify-send", title, body])


def os_name() -> str:
    try:
        for line in Path("/etc/os-release").read_text().splitlines():
            if line.startswith("PRETTY_NAME="):
                return line.split("=", 1)[1].strip().strip('"')
    except OSError:
        pass
    return "Linux"


# ---------------------------------------------------------------- hyprctl IPC

def hyprctl_json(what: str):
    res = run(["hyprctl", "-j", what], timeout=6)
    if res is None or res.returncode != 0:
        return None
    try:
        return json.loads(res.stdout)
    except ValueError:
        return None


def hyprctl_eval(lua: str) -> tuple[bool, str]:
    """Run a Lua chunk inside the running Hyprland (0.57+ Lua config)."""
    res = run(["hyprctl", "eval", lua], timeout=8)
    if res is None:
        return False, "hyprctl not found"
    out = (res.stdout + res.stderr).strip()
    return res.returncode == 0 and "error" not in out.lower(), out


def reload_hypr() -> None:
    run(["hyprctl", "reload"], timeout=8)


def reload_waybar() -> None:
    spawn(["pkill", "-SIGUSR2", "-x", "waybar"])


def restart_dock() -> None:
    script = SCRIPTS / "dock.sh"
    if script.is_file():
        spawn([str(script), "restart"])


# ------------------------------------------------------------------ settings

DEFAULT_SETTINGS: dict = {
    "gaps_in": None,
    "gaps_out": None,
    "rounding": None,
    "border_size": None,
    "active_opacity": None,
    "inactive_opacity": None,
    "blur_enabled": True,
    "blur_size": None,
    "blur_passes": None,
    "animations": True,
    "shadow_enabled": True,
    "input": {},
    "monitors": [],
}


def load_settings() -> dict:
    data = json.loads(json.dumps(DEFAULT_SETTINGS))
    try:
        saved = json.loads(SETTINGS_FILE.read_text())
        if isinstance(saved, dict):
            for key, value in saved.items():
                if key == "input" and isinstance(value, dict):
                    data["input"].update(value)
                elif key == "monitors" and isinstance(value, list):
                    data["monitors"] = value
                else:
                    data[key] = value
    except (OSError, ValueError):
        pass
    return data


def save_settings(data: dict) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    SETTINGS_FILE.write_text(json.dumps(data, indent=2) + "\n")


# actions that Settings > Keybinds can rebind: id -> (label, kind, value, default keys)
BIND_ACTIONS: list[tuple[str, str, str, str, str]] = [
    ("launcher", "Open the launcher", "exec", "~/.config/hypr/scripts/launcher.sh", "SUPER + R"),
    ("settings", "Open Settings", "exec", "~/.config/hypr/scripts/settings.sh", "SUPER + I"),
    ("terminal", "Open the terminal", "exec", "kitty", "SUPER + RETURN"),
    ("files", "Open the file manager", "exec", "xdg-open ~", "SUPER + E"),
    ("close", "Close the window", "lua", "hl.dsp.window.close()", "SUPER + Q"),
    ("minimize", "Minimize to the dock", "exec", "~/.config/hypr/scripts/window.sh minimize", "SUPER + H"),
    ("restore", "Restore minimized window", "exec", "~/.config/hypr/scripts/window.sh restore", "SUPER + SHIFT + H"),
    ("maximize", "Maximize / restore", "lua", 'hl.dsp.window.fullscreen({ mode = "maximized", action = "toggle" })', "SUPER + M"),
    ("fullscreen", "Fullscreen", "lua", 'hl.dsp.window.fullscreen({ mode = "fullscreen", action = "toggle" })', "SUPER + F"),
    ("float", "Float / tile window", "lua", 'hl.dsp.window.float({ action = "toggle" })', "SUPER + V"),
    ("screenshot", "Screenshot", "exec", "~/.config/hypr/scripts/screenshot.sh region", "SUPER + SHIFT + S"),
    ("powermenu", "Power menu", "exec", "~/.config/hypr/scripts/powermenu.sh", "SUPER + SHIFT + E"),
    ("lock", "Lock the screen", "exec", "loginctl lock-session", "SUPER + L"),
]


def load_binds() -> dict:
    try:
        data = json.loads(BINDS_FILE.read_text())
        if isinstance(data, dict):
            return {str(k): str(v) for k, v in data.items()}
    except (OSError, ValueError):
        pass
    return {}


def save_binds(binds: dict) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    BINDS_FILE.write_text(json.dumps(binds, indent=2, sort_keys=True) + "\n")


def _lua_str(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def write_user_lua(settings: dict | None = None, binds: dict | None = None) -> None:
    """Write ~/.config/hypr/modules/user.lua from the Settings state.

    hyprland.lua loads this module last (after clearing the Lua module cache),
    so these calls win over the defaults in hypr/modules/*.lua.
    """
    s = settings if settings is not None else load_settings()
    b = binds if binds is not None else load_binds()
    lines: list[str] = ["-- Written by the pixaven Settings app. Do not edit by hand;", "-- change values in Settings (SUPER + I) instead."]

    general: dict = {}
    for key in ("gaps_in", "gaps_out", "border_size"):
        if isinstance(s.get(key), (int, float)):
            general[key] = s[key]
    if general:
        body = ", ".join(f"{k} = {v}" for k, v in general.items())
        lines.append(f"hl.config({{ general = {{ {body} }} }})")

    deco: dict = {}
    for key in ("rounding", "active_opacity", "inactive_opacity"):
        if isinstance(s.get(key), (int, float)):
            deco[key] = s[key]
    if isinstance(s.get("shadow_enabled"), bool):
        deco["shadow"] = {"enabled": s["shadow_enabled"]}
    blur: dict = {}
    if isinstance(s.get("blur_enabled"), bool):
        blur["enabled"] = s["blur_enabled"]
    for key in ("blur_size", "blur_passes"):
        if isinstance(s.get(key), (int, float)):
            blur[key[5:]] = s[key]
    if blur:
        deco["blur"] = blur
    if deco:
        parts = []
        for k, v in deco.items():
            if isinstance(v, dict):
                inner = ", ".join(f"{ik} = {'true' if iv is True else 'false' if iv is False else iv}" for ik, iv in v.items())
                parts.append(f"{k} = {{ {inner} }}")
            else:
                parts.append(f"{k} = {v}")
        lines.append(f"hl.config({{ decoration = {{ {', '.join(parts)} }} }})")

    if isinstance(s.get("animations"), bool):
        lines.append(f"hl.config({{ animations = {{ enabled = {'true' if s['animations'] else 'false'} }} }})")

    inp = s.get("input") or {}
    if inp:
        touchpad_keys = {"natural_scroll", "tap-to-click", "disable_while_typing", "scroll_method", "left_handed", "drag_lock"}

        def fmt_value(v):
            if isinstance(v, bool):
                return "true" if v else "false"
            if isinstance(v, (int, float)):
                return str(v)
            return _lua_str(str(v))

        def fmt_key(k):
            return k if k.replace("_", "a").isalnum() else f'["{k}"]'

        parts = []
        tp = []
        for k, v in inp.items():
            if v is None or v == "":
                continue
            if k in touchpad_keys:
                tp.append(f"{fmt_key(k)} = {fmt_value(v)}")
            else:
                parts.append(f"{fmt_key(k)} = {fmt_value(v)}")
        if tp:
            parts.append("touchpad = { " + ", ".join(tp) + " }")
        if parts:
            lines.append(f"hl.config({{ input = {{ {', '.join(parts)} }} }})")

    for mon in s.get("monitors") or []:
        if not isinstance(mon, dict) or not mon.get("name"):
            continue
        opts = [f'output = {_lua_str(str(mon["name"]))}']
        if mon.get("disabled"):
            opts.append("disabled = true")
        else:
            for key in ("mode", "position", "scale", "transform"):
                if mon.get(key) not in (None, ""):
                    val = mon[key]
                    opts.append(f"{key} = {val if isinstance(val, (int, float)) else _lua_str(str(val))}")
        lines.append(f"hl.monitor({{ {', '.join(opts)} }})")

    defaults = {a[0]: a[4] for a in BIND_ACTIONS}
    for action, _label, kind, value, _default in BIND_ACTIONS:
        keys = b.get(action)
        if not keys or keys == defaults[action]:
            continue
        if kind == "exec":
            cmd = value.replace("~", str(HOME), 1) if value.startswith("~/") else value
            lines.append(f"hl.bind({_lua_str(keys)}, hl.dsp.exec_cmd({_lua_str(cmd)}))")
        else:
            lines.append(f"hl.bind({_lua_str(keys)}, {value})")

    STATE_DIR.mkdir(parents=True, exist_ok=True)
    USER_LUA.write_text("\n".join(lines) + "\n")


# ------------------------------------------------------------------ dock pins

def load_pins() -> list[str]:
    try:
        return [line.strip() for line in PIN_FILE.read_text().splitlines() if line.strip()]
    except OSError:
        return []


def save_pins(pins: list[str]) -> None:
    PIN_FILE.parent.mkdir(parents=True, exist_ok=True)
    # keep order, drop duplicates
    seen: list[str] = []
    for pin in pins:
        if pin and pin not in seen:
            seen.append(pin)
    PIN_FILE.write_text("\n".join(seen) + ("\n" if seen else ""))


def toggle_pin(key: str) -> bool:
    """Pin or unpin an app class. Returns True when the app is now pinned."""
    pins = load_pins()
    if key in pins:
        pins.remove(key)
        pinned = False
    else:
        pins.append(key)
        pinned = True
    save_pins(pins)
    restart_dock()
    return pinned


# ----------------------------------------------------------------- desktop apps

_SKIP_EXEC_FIELDS = ("%f", "%F", "%u", "%U", "%d", "%D", "%n", "%N", "%i", "%c", "%k", "%v", "%m")


def clean_exec(exec_line: str) -> list[str]:
    try:
        parts = shlex.split(exec_line)
    except ValueError:
        parts = exec_line.split()
    return [p for p in parts if p not in _SKIP_EXEC_FIELDS]


def parse_desktop_file(path: Path) -> dict | None:
    try:
        text = path.read_text(errors="replace")
    except OSError:
        return None
    in_entry = False
    data: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            in_entry = line == "[Desktop Entry]"
            continue
        if not in_entry or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if "[" in key:  # localized key like Name[de]
            continue
        data[key.strip()] = value.strip().strip('"')
    if data.get("Type", "Application") != "Application":
        return None
    if data.get("NoDisplay", "false").lower() == "true":
        return None
    name = data.get("Name", "").strip()
    exec_line = data.get("Exec", "").strip()
    if not name or not exec_line:
        return None
    app_id = path.stem
    return {
        "id": app_id,
        "name": name,
        "comment": data.get("Comment") or data.get("GenericName") or "",
        "icon": data.get("Icon", ""),
        "exec": exec_line,
        "terminal": data.get("Terminal", "false").lower() == "true",
        "keywords": data.get("Keywords", ""),
        "class_key": data.get("StartupWMClass") or app_id,
        "path": str(path),
    }


def desktop_entries() -> list[dict]:
    dirs = [APPS_DIR, Path("/usr/share/applications"), Path("/usr/local/share/applications")]
    flatpak = Path("/var/lib/flatpak/exports/share/applications")
    dirs.append(flatpak)
    dirs.append(HOME / ".local/share/flatpak/exports/share/applications")
    seen: dict[str, dict] = {}
    for d in dirs:
        try:
            files = sorted(d.glob("*.desktop"))
        except OSError:
            continue
        for f in files:
            if f.stem in seen:
                continue  # user overrides system entries
            entry = parse_desktop_file(f)
            if entry:
                seen[entry["id"]] = entry
    return sorted(seen.values(), key=lambda a: a["name"].lower())


def launch_entry(entry: dict) -> None:
    if entry.get("terminal"):
        cmd = ["kitty"] + clean_exec(entry["exec"])
        try:
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            return
        except OSError:
            pass
    gtk_launch = shutil.which("gtk-launch")
    if gtk_launch:
        res = run([gtk_launch, entry["id"]], timeout=6)
        if res is not None and res.returncode == 0:
            return
    cmd = clean_exec(entry["exec"])
    if cmd:
        try:
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        except OSError:
            notify("pixaven", f"Could not start {entry['name']}")


def uptime_text() -> str:
    try:
        secs = int(float(Path("/proc/uptime").read_text().split()[0]))
    except (OSError, ValueError, IndexError):
        secs = int(time.monotonic())
    days, rem = divmod(secs, 86400)
    hours, rem = divmod(rem, 3600)
    mins = rem // 60
    if days:
        return f"{days}d {hours}h"
    if hours:
        return f"{hours}h {mins}m"
    return f"{mins}m"
