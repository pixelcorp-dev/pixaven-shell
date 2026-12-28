#!/usr/bin/env python3
"""pixaven Settings (Pixelated Heaven).

One simple window with a search bar, a category list and cards of options:

  Appearance  accent color, gaps, corners, borders, opacity, animation, shadow
  Display     monitors: enable, resolution, scale, rotation, position
  Input       keyboard layout, repeat, mouse speed, acceleration, touchpad
  Keybinds    change the keys for common actions (press the new keys)
  Dock        auto-hide, icon size, pinned apps
  About       system info and quick fix buttons

Every change applies immediately and is saved to ~/.config/pixaven/ (user.lua,
settings.json, keybinds.json, dock.env). The theme files in the dotfiles repo
are only touched for theme colors, through `node theme/apply.mjs`.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as pv  # noqa: E402
import sysinfo as si  # noqa: E402

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
from gi.repository import Gdk, Gio, GLib, Gtk  # noqa: E402

try:
    gi.require_version("Gtk4LayerShell", "1.0")
    from gi.repository import Gtk4LayerShell as LayerShell  # noqa: E402
except (ValueError, ImportError):
    LayerShell = None

ACCENTS = [
    ("Blue", "#7aa7f7", "#e79ac2", "#7ec4f2"),
    ("Teal", "#63cdbc", "#e9b08f", "#8fd8f5"),
    ("Green", "#8ed69b", "#e8b3c9", "#8fd3e8"),
    ("Amber", "#e9b96e", "#dba0c9", "#8fd0f0"),
    ("Violet", "#a48cf4", "#f0a3c8", "#9fc4f7"),
    ("Rose", "#ef93b4", "#f0b28a", "#a9cdf7"),
]

DARK_PALETTE = {
    "crust": "#0d0f15", "mantle": "#13161f", "base": "#191d28",
    "surface0": "#212635", "surface1": "#2a3044", "surface2": "#39415a",
    "overlay": "#737d9c", "subtext": "#aab3c9", "text": "#f0f2f8",
    "accent": "#7aa7f7", "accent2": "#e79ac2", "sky": "#7ec4f2",
    "teal": "#6cd3c1", "green": "#8ed69b", "yellow": "#f0cb80",
    "peach": "#f0b38d", "red": "#ee8d8d", "pink": "#efb6d8",
}

LIGHT_PALETTE = {
    "crust": "#dde3ef", "mantle": "#e9edf6", "base": "#f5f7fc",
    "surface0": "#e6ebf5", "surface1": "#d9e0ee", "surface2": "#c4cde0",
    "overlay": "#7a849c", "subtext": "#4f5a72", "text": "#1b2232",
    "accent": "#3b6fd8", "accent2": "#bc558d", "sky": "#2680c4",
    "teal": "#1f9a88", "green": "#3c9652", "yellow": "#a97a12",
    "peach": "#bf6c36", "red": "#cf4444", "pink": "#b95f9e",
}

SECTIONS = [
    ("overview", "System", "Live CPU, GPU, memory, battery and quick actions"),
    ("appearance", "Appearance", "Colors, spacing, corners, blur and shadows"),
    ("bar", "Top bar", "Waybar: size, opacity, spacing and border"),
    ("dock", "Dock", "The bottom dock and pinned apps"),
    ("launcher", "Launcher & notifications", "Launcher card, sidebar and notification pop-ups"),
    ("terminal", "Terminal", "kitty: font size, opacity, blur and padding"),
    ("display", "Display", "Monitors: resolution, scale, rotation and position"),
    ("input", "Input", "Keyboard, mouse and touchpad"),
    ("windows", "Windows", "Layout, tiling, focus and dimming"),
    ("keybinds", "Keybinds", "Change the keys for common actions"),
    ("about", "About", "System info and quick actions"),
]

PALETTE_KEYS = [
    "accent", "accent2", "sky", "teal", "green", "yellow", "peach", "pink", "red",
    "crust", "mantle", "base", "surface0", "surface1", "surface2", "overlay", "subtext", "text",
]
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
BLUR_VARIANTS = [
    "kawase", "acrylic", "aurora", "drops", "fluid_jar", "frost",
    "haze", "heat_shimmer", "prism", "ripple", "water",
]

MODIFIER_KEYS = {
    "Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R",
    "Super_L", "Super_R", "Meta_L", "Meta_R", "ISO_Level3_Shift", "Caps_Lock",
}


def load_css() -> None:
    css = pv.STATE_DIR / "theme.css"
    if not css.is_file():
        return
    provider = Gtk.CssProvider()
    try:
        provider.load_from_path(str(css))
    except GLib.Error:
        return
    display = Gdk.Display.get_default()
    if display is not None:
        Gtk.StyleContext.add_provider_for_display(display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)


def numstr(value) -> str:
    if isinstance(value, str):
        return value
    try:
        f = float(value)
    except (TypeError, ValueError):
        return ""
    return str(int(f)) if f == int(f) else str(f)


def read_dock_env() -> dict:
    data = {"DOCK_AUTOHIDE": "0", "DOCK_ICON": "44"}
    try:
        for line in pv.DOCK_ENV.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                data[k.strip()] = v.strip().strip('"')
    except OSError:
        pass
    return data


def write_dock_env(data: dict) -> None:
    pv.STATE_DIR.mkdir(parents=True, exist_ok=True)
    lines = [f"{k}={v}" for k, v in data.items()]
    pv.DOCK_ENV.write_text("\n".join(lines) + "\n")


class KeyCapture(Gtk.Window):
    """Small dialog that records the next key combination."""

    def __init__(self, parent: Gtk.Window, action_label: str, on_done):
        super().__init__(title="Press keys", transient_for=parent, modal=True)
        self.set_default_size(380, 170)
        self.on_done = on_done
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_halign(Gtk.Align.CENTER)
        box.set_valign(Gtk.Align.CENTER)
        title = Gtk.Label(label=f"Press the new keys for\n{action_label}")
        title.set_justify(Gtk.Justification.CENTER)
        title.add_css_class("setting-title")
        box.append(title)
        self.preview = Gtk.Label(label="…")
        self.preview.add_css_class("key-capture")
        box.append(self.preview)
        hint = Gtk.Label(label="Esc cancels")
        hint.add_css_class("footer-hint")
        box.append(hint)
        self.set_child(box)

        keys = Gtk.EventControllerKey()
        keys.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        keys.connect("key-pressed", self.on_key)
        self.add_controller(keys)

    def on_key(self, _controller, keyval, _keycode, state) -> bool:
        name = Gdk.keyval_name(keyval) or ""
        if name == "Escape":
            self.close()
            return True
        if name in MODIFIER_KEYS:
            return True
        mods = []
        if state & Gdk.ModifierType.SUPER_MASK:
            mods.append("SUPER")
        if state & Gdk.ModifierType.CONTROL_MASK:
            mods.append("CTRL")
        if state & Gdk.ModifierType.MOD1_MASK:
            mods.append("ALT")
        if state & Gdk.ModifierType.SHIFT_MASK:
            mods.append("SHIFT")
        key = Gdk.keyval_name(Gdk.keyval_to_upper(keyval)) or name
        if len(key) == 1:
            key = key.upper()
        combo = " + ".join(mods + [key])
        self.preview.set_text(combo)
        self.on_done(combo)
        self.close()
        return True


class SettingsWindow(Gtk.ApplicationWindow):
    def __init__(self, app: Gtk.Application):
        super().__init__(application=app, title="pixaven-settings")
        self.set_default_size(1040, 700)
        self.add_css_class("settings-window")
        if LayerShell is not None:
            LayerShell.init_for_window(self)
            LayerShell.set_namespace(self, "pixaven-settings")
            LayerShell.set_layer(self, LayerShell.Layer.OVERLAY)
            LayerShell.set_keyboard_mode(self, LayerShell.KeyboardMode.ON_DEMAND)
        else:
            self.set_title("pixaven-settings")

        self.theme_data = pv.read_theme()
        self.s = pv.load_settings()
        self.bindings = pv.load_binds()
        self.dock_env = read_dock_env()
        self.section = "overview"
        self.rows: list[dict] = []
        self.section_widgets: dict[str, tuple[Gtk.Widget, Gtk.Widget]] = {}
        self.section_rows: dict[str, list[dict]] = {key: [] for key, _t, _d in SECTIONS}
        self.live: dict[str, Gtk.Label] = {}
        self._apply_source = 0
        self._status_source = 0
        self._theme_source = 0
        self._theme_note = ""
        self._filling = False

        keys = Gtk.EventControllerKey()
        keys.connect("key-pressed", self.on_key)
        self.add_controller(keys)

        self.build_ui()
        self.build_rows()
        self.apply_filter()
        self.update_live()
        self.search.grab_focus()

    # ---------------------------------------------------------------- UI

    def build_ui(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        root.add_css_class("settings")
        self.set_child(root)

        header = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        header.add_css_class("settings-header")
        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        titles = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        titles.set_hexpand(True)
        title = Gtk.Label(label="Settings", xalign=0)
        title.add_css_class("settings-title")
        self.status = Gtk.Label(label="Changes apply right away and are saved for the next login.", xalign=0)
        self.status.add_css_class("settings-subtitle")
        titles.append(title)
        titles.append(self.status)
        top.append(titles)

        self.search = Gtk.SearchEntry()
        self.search.add_css_class("search-entry")
        self.search.set_placeholder_text("Search settings…")
        self.search.set_size_request(280, -1)
        self.search.set_valign(Gtk.Align.CENTER)
        self.search.connect("search-changed", lambda *_: self.apply_filter())
        top.append(self.search)
        header.append(top)
        root.append(header)

        body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        body.set_vexpand(True)
        root.append(body)

        # sidebar navigation
        nav = Gtk.ListBox()
        nav.add_css_class("sidebar-nav")
        nav.set_selection_mode(Gtk.SelectionMode.SINGLE)
        nav.set_size_request(210, -1)
        for key, label, _desc in SECTIONS:
            row = Gtk.ListBoxRow()
            lbl = Gtk.Label(label=label, xalign=0)
            row.set_child(lbl)
            row.section_key = key
            nav.append(row)
        nav.connect("row-selected", self.on_nav_selected)
        body.append(nav)
        self.nav = nav

        # content
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_hexpand(True)
        scroll.set_vexpand(True)
        self.content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        self.content.set_margin_top(6)
        self.content.set_margin_bottom(24)
        self.content.set_margin_start(22)
        self.content.set_margin_end(22)
        scroll.set_child(self.content)
        body.append(scroll)

        for key, label, desc in SECTIONS:
            head = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
            h = Gtk.Label(label=label, xalign=0)
            h.add_css_class("section-title")
            d = Gtk.Label(label=desc, xalign=0)
            d.add_css_class("section-desc")
            head.append(h)
            head.append(d)
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
            card.add_css_class("card")
            self.content.append(head)
            self.content.append(card)
            self.section_widgets[key] = (head, card)

        first = nav.get_row_at_index(0)
        if first is not None:
            nav.select_row(first)

    def on_nav_selected(self, _nav, row) -> None:
        if row is None or not hasattr(row, "section_key"):
            return
        self.section = row.section_key
        if self.search.get_text().strip():
            self._filling = True
            self.search.set_text("")
            self._filling = False
        self.apply_filter()

    def on_key(self, _controller, keyval, _keycode, _state) -> bool:
        if (Gdk.keyval_name(keyval) or "") == "Escape" and not self.search.has_focus():
            self.close()
            return True
        return False

    # ----------------------------------------------------------- rows

    def card(self, section: str) -> Gtk.Box:
        return self.section_widgets[section][1]

    def add_row(self, section: str, title: str, desc: str, keywords: str, control: Gtk.Widget) -> Gtk.Box:
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        row.add_css_class("setting-row")
        text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        text.set_hexpand(True)
        text.set_valign(Gtk.Align.CENTER)
        t = Gtk.Label(label=title, xalign=0)
        t.add_css_class("setting-title")
        text.append(t)
        if desc:
            d = Gtk.Label(label=desc, xalign=0)
            d.add_css_class("setting-desc")
            d.set_wrap(True)
            d.set_max_width_chars(64)
            text.append(d)
        row.append(text)
        control.set_valign(Gtk.Align.CENTER)
        row.append(control)
        self.card(section).append(row)
        entry = {"widget": row, "section": section, "keywords": f"{title} {desc} {keywords}".lower()}
        self.rows.append(entry)
        self.section_rows[section].append(entry)
        return row

    # control helpers ------------------------------------------------------

    def add_switch(self, section, title, desc, keywords, getter, setter):
        sw = Gtk.Switch(active=bool(getter()))

        def on_state(widget, state):
            setter(bool(state))
            self.queue_apply()
            return False

        sw.connect("state-set", on_state)
        self.add_row(section, title, desc, keywords, sw)
        return sw

    def add_dropdown(self, section, title, desc, keywords, options, getter, setter):
        dd = Gtk.DropDown.new_from_strings([o[0] for o in options])
        values = [o[1] for o in options]
        current = getter()
        for i, value in enumerate(values):
            if str(value) == str(current):
                dd.set_selected(i)
                break

        def on_changed(widget, _pspec):
            i = widget.get_selected()
            if 0 <= i < len(values):
                setter(values[i])
                self.queue_apply()

        dd.connect("notify::selected", on_changed)
        self.add_row(section, title, desc, keywords, dd)
        return dd

    def add_scale(self, section, title, desc, keywords, lo, hi, step, getter, setter, fmt="{:.0f}", cast=int):
        try:
            value = float(getter())
        except (TypeError, ValueError):
            value = lo
        adj = Gtk.Adjustment(value=value, lower=lo, upper=hi, step_increment=step, page_increment=step * 5)
        scale = Gtk.Scale(orientation=Gtk.Orientation.HORIZONTAL, adjustment=adj)
        scale.set_draw_value(False)
        scale.set_size_request(210, -1)
        scale.add_css_class("scale")
        label = Gtk.Label(label=fmt.format(value))
        label.add_css_class("setting-value")
        label.set_size_request(56, -1)
        label.set_xalign(1)
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        box.append(scale)
        box.append(label)

        def on_changed(widget):
            v = round(widget.get_value() / step) * step
            v = cast(round(v, 4))
            label.set_text(fmt.format(v))
            setter(v)
            self.queue_apply()

        scale.connect("value-changed", on_changed)
        self.add_row(section, title, desc, keywords, box)
        return scale

    def add_entry(self, section, title, desc, keywords, getter, setter, placeholder=""):
        entry = Gtk.Entry()
        entry.set_text(str(getter() or ""))
        entry.set_placeholder_text(placeholder)
        entry.set_size_request(190, -1)

        def on_changed(widget):
            setter(widget.get_text().strip())
            self.queue_apply()

        entry.connect("changed", on_changed)
        self.add_row(section, title, desc, keywords, entry)
        return entry

    def add_button(self, section, title, desc, keywords, label, callback, css="pv-button"):
        button = Gtk.Button(label=label)
        button.add_css_class(css)
        button.connect("clicked", lambda *_: callback())
        self.add_row(section, title, desc, keywords, button)
        return button

    def add_info(self, section, title, value, keywords=""):
        label = Gtk.Label(label=value)
        label.add_css_class("setting-value")
        label.set_selectable(True)
        label.set_max_width_chars(48)
        label.set_wrap(True)
        label.set_xalign(1)
        self.add_row(section, title, "", keywords, label)
        return label

    def add_live_row(self, section, key, title, desc, keywords=""):
        label = Gtk.Label(label="…")
        label.add_css_class("setting-value")
        label.set_xalign(1)
        label.set_wrap(True)
        label.set_max_width_chars(44)
        self.add_row(section, title, desc, keywords, label)
        self.live[key] = label
        return label

    # ------------------------------------------------ theme.json helpers

    def theme_get(self, path: str, default=None):
        cur = self.theme_data
        for part in path.split("."):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                return default
        return default if cur is None else cur

    def theme_set(self, path: str, value) -> None:
        cur = self.theme_data
        parts = path.split(".")
        for part in parts[:-1]:
            if not isinstance(cur.get(part), dict):
                cur[part] = {}
            cur = cur[part]
        cur[parts[-1]] = value

    def queue_theme_apply(self, note: str = "") -> None:
        if self._filling:
            return
        if note:
            self._theme_note = note
        if self._theme_source:
            GLib.source_remove(self._theme_source)
        self._theme_source = GLib.timeout_add(450, self._do_theme_apply)

    def _do_theme_apply(self) -> bool:
        self._theme_source = 0
        self.apply_theme(self._theme_note)
        return False

    def add_theme_switch(self, section, title, desc, keywords, path, note=None):
        def setter(value):
            self.theme_set(path, bool(value))
            self.queue_theme_apply(note or f"{title} updated.")

        return self.add_switch(section, title, desc, keywords, lambda: bool(self.theme_get(path, False)), setter)

    def add_theme_dropdown(self, section, title, desc, keywords, options, path, note=None):
        def setter(value):
            self.theme_set(path, value)
            self.queue_theme_apply(note or f"{title} updated.")

        default = options[0][1] if options else None
        return self.add_dropdown(section, title, desc, keywords, options, lambda: self.theme_get(path, default), setter)

    def add_theme_scale(self, section, title, desc, keywords, path, lo, hi, step, fmt="{:.0f}", cast=float, note=None):
        def getter():
            try:
                return float(self.theme_get(path, lo))
            except (TypeError, ValueError):
                return lo

        def setter(value):
            self.theme_set(path, cast(round(float(value), 4)))
            self.queue_theme_apply(note or f"{title} updated.")

        return self.add_scale(section, title, desc, keywords, lo, hi, step, getter, setter, fmt, cast)

    def _sbool(self, key: str, default: bool) -> bool:
        value = self.s.get(key)
        return value if isinstance(value, bool) else default

    # --------------------------------------------------- apply / status

    def toast(self, text: str) -> None:
        self.status.set_text(text)
        if self._status_source:
            GLib.source_remove(self._status_source)
        self._status_source = GLib.timeout_add_seconds(
            4, lambda: (self.status.set_text("Changes apply right away and are saved for the next login."), False)[1]
        )

    def queue_apply(self) -> None:
        if self._filling:
            return
        if self._apply_source:
            GLib.source_remove(self._apply_source)
        self._apply_source = GLib.timeout_add(350, self.do_apply)

    def do_apply(self) -> bool:
        self._apply_source = 0
        pv.save_settings(self.s)
        pv.write_user_lua(self.s, self.bindings)
        pv.reload_hypr()
        self.toast("Applied and saved.")
        return False

    def apply_theme(self, note: str = "") -> None:
        if self._theme_source:
            GLib.source_remove(self._theme_source)
            self._theme_source = 0
        if not pv.write_theme(self.theme_data):
            self.toast("Could not write theme/theme.json (is the dotfiles repo in place?).")
            return
        ok, msg = pv.compile_theme()
        if not ok:
            self.toast(f"Theme compile failed: {msg.splitlines()[-1][:70] if msg else 'unknown error'}")
            return
        pv.reload_hypr()
        pv.reload_waybar()
        pv.restart_dock()
        pv.reload_swaync()
        pv.reload_kitty()
        self.toast(note or "Theme compiled and applied. Reopen Settings to see its new colors.")

    # ------------------------------------------------------ all sections

    def build_rows(self) -> None:
        self._filling = True
        try:
            self.build_overview()
            self.build_appearance()
            self.build_bar()
            self.build_dock()
            self.build_launcher()
            self.build_terminal()
            self.build_display()
            self.build_input()
            self.build_windows()
            self.build_keybinds()
            self.build_about()
        finally:
            self._filling = False

    def build_overview(self) -> None:
        sec = "overview"
        cores = si.cpu_cores()
        self.add_live_row(sec, "cpu", "CPU", f"{si.cpu_model()} · {cores} threads", "cpu processor load usage temperature temp model")
        self.add_live_row(sec, "gpu", "GPU", "Graphics card load, temperature and video memory", "gpu graphics card video vram temperature load")
        self.add_live_row(sec, "memory", "Memory (RAM)", "Used memory and total", "ram memory usage")
        self.add_live_row(sec, "swap", "Swap", "Swap memory in use", "swap memory")
        self.add_live_row(sec, "disk", "Disk (/)", "Root filesystem usage", "disk storage ssd hdd space")
        self.add_live_row(sec, "battery", "Battery", "Battery level and charging state", "battery power charging")
        self.add_live_row(sec, "uptime", "Uptime", "Time since the last boot", "uptime boot time")
        self.add_info(sec, "System", pv.os_name(), "system os linux distro")
        self.add_info(sec, "Kernel", si.kernel_version(), "kernel linux version")
        self.add_info(sec, "Host", si.hostname(), "host hostname computer")
        ver = pv.run(["hyprctl", "version"], timeout=5)
        hypr_ver = ver.stdout.splitlines()[0] if ver is not None and ver.returncode == 0 and ver.stdout else "not running"
        self.add_info(sec, "Hyprland", hypr_ver, "hyprland version compositor")
        self.add_button(
            sec, "Lock screen", "Lock this session now", "lock screen session", "Lock screen",
            lambda: (pv.spawn(["loginctl", "lock-session"]), self.toast("Locking the screen.")),
        )
        self.add_button(
            sec, "Power menu", "Lock, log out, suspend, reboot or shut down", "power menu logout reboot shutdown suspend",
            "Open power menu", lambda: pv.spawn([str(pv.SCRIPTS / "powermenu.sh")]),
        )
        self.add_button(
            sec, "Launcher", "Search and open apps", "launcher apps open",
            "Open launcher", lambda: pv.spawn([str(pv.SCRIPTS / "launcher.sh")]),
        )
        GLib.timeout_add_seconds(2, self.update_live)

    def update_live(self) -> bool:
        live = getattr(self, "live", {})
        if not live:
            return False
        try:
            cpu = live.get("cpu")
            if cpu is not None:
                usage = si.cpu_usage()
                temp = si.cpu_temp()
                parts = []
                if usage is not None:
                    parts.append(f"{usage:.0f}%")
                if temp is not None:
                    parts.append(f"{temp:.0f} °C")
                cpu.set_text(" · ".join(parts) if parts else "—")
            gpu = live.get("gpu")
            if gpu is not None:
                g = si.gpu_info()
                parts = [str(g.get("name") or "GPU")]
                if g.get("usage") is not None:
                    parts.append(f"{g['usage']:.0f}%")
                if g.get("temp") is not None:
                    parts.append(f"{g['temp']:.0f} °C")
                if g.get("vram_total"):
                    parts.append(f"{si.fmt_bytes(g.get('vram_used'))} / {si.fmt_bytes(g.get('vram_total'))} VRAM")
                gpu.set_text(" · ".join(parts))
            mem = live.get("memory")
            if mem is not None:
                m = si.memory_info()
                mem.set_text(f"{si.fmt_bytes(m['used'])} / {si.fmt_bytes(m['total'])} ({m['percent']:.0f}%)")
            swap = live.get("swap")
            if swap is not None:
                m = si.memory_info()
                swap.set_text(f"{si.fmt_bytes(m['swap_used'])} / {si.fmt_bytes(m['swap_total'])}" if m["swap_total"] else "No swap")
            disk = live.get("disk")
            if disk is not None:
                d = si.disk_info("/")
                disk.set_text(f"{si.fmt_bytes(d['used'])} / {si.fmt_bytes(d['total'])} ({d['percent']:.0f}%)" if d else "—")
            bat = live.get("battery")
            if bat is not None:
                b = si.battery_info()
                if b is None:
                    bat.set_text("No battery (desktop or VM)")
                else:
                    text = f"{b['capacity']}% · {b['status']}"
                    if b.get("power"):
                        text += f" · {b['power']:.1f} W"
                    bat.set_text(text)
            up = live.get("uptime")
            if up is not None:
                up.set_text(si.uptime_text())
        except Exception:
            pass
        return True

    def build_appearance(self) -> None:
        sec = "appearance"
        palette = self.theme_data.get("palette", {})
        hypr = self.theme_data.get("hypr", {})

        def mode_set(value):
            src = LIGHT_PALETTE if value == "light" else DARK_PALETTE
            palette.update(src)
            mode = "light" if value == "light" else "dark"
            self.theme_data["mode"] = mode
            pv.write_gtk_mode(mode)
            self.apply_theme("Light mode set." if mode == "light" else "Dark mode set.")

        self.add_dropdown(
            sec, "Mode", "Dark is the default. Light changes the palette and GTK apps",
            "dark light mode theme appearance night day",
            [("Dark (default)", "dark"), ("Light", "light")],
            lambda: "light" if str(self.theme_data.get("mode", "dark")) == "light" else "dark",
            mode_set,
        )

        def accent_get():
            current = str(palette.get("accent", "")).lower()
            for i, (_label, a1, _a2, _sky) in enumerate(ACCENTS):
                if a1.lower() == current:
                    return i
            return -1

        def accent_set(index):
            if not (0 <= index < len(ACCENTS)):
                return
            label, a1, a2, sky = ACCENTS[index]
            palette["accent"], palette["accent2"], palette["sky"] = a1, a2, sky
            self.apply_theme(f"Accent set to {label}. All apps picked it up.")

        self.add_dropdown(
            sec, "Accent color", "Used for highlights, the active border, the dock and the login screen",
            "accent color theme palette highlight blue teal green amber violet rose",
            [(label, i) for i, (label, *_rest) in enumerate(ACCENTS)],
            lambda: accent_get() if accent_get() >= 0 else -1,
            accent_set,
        )

        for key in PALETTE_KEYS:
            def palette_get(k=key):
                return str(self.theme_get(f"palette.{k}", ""))

            def palette_set(value, k=key):
                value = value.strip()
                if HEX_RE.match(value):
                    self.theme_set(f"palette.{k}", value.lower())
                    self.queue_theme_apply(f"{k} color updated.")
                elif value:
                    self.toast(f"Use a hex color like #7aa7f7 for {k}.")

            self.add_entry(
                sec, f"Color: {key}", "Custom hex color (#rrggbb). Used by every app",
                f"palette color theme {key} hex custom", palette_get, palette_set, "#rrggbb",
            )

        def gaps_in_get():
            return self.s["gaps_in"] if self.s["gaps_in"] is not None else hypr.get("gaps_in", 8)

        def gaps_in_set(v):
            self.s["gaps_in"] = int(v)

        self.add_scale(
            sec, "Gaps between windows", "Space between tiled windows", "gaps inner spacing windows", 0, 30, 1,
            gaps_in_get, gaps_in_set, "{:.0f}px",
        )

        def gaps_out_get():
            return self.s["gaps_out"] if self.s["gaps_out"] is not None else hypr.get("gaps_out", 16)

        def gaps_out_set(v):
            self.s["gaps_out"] = int(v)

        self.add_scale(
            sec, "Gaps around the screen edge", "Space between windows and the screen edge", "gaps outer margin border screen",
            0, 40, 1, gaps_out_get, gaps_out_set, "{:.0f}px",
        )

        def rounding_get():
            return self.s["rounding"] if self.s["rounding"] is not None else hypr.get("rounding", 12)

        def rounding_set(v):
            self.s["rounding"] = int(v)

        self.add_scale(
            sec, "Window corner radius", "0 = square corners", "rounding corners radius window shape", 0, 24, 1,
            rounding_get, rounding_set, "{:.0f}px",
        )
        self.add_theme_scale(
            sec, "Corner curve", "Higher values make a smoother, truly curved (squircle) corner",
            "rounding power curve squircle corners radius shape", "hypr.rounding_power", 1.0, 10.0, 0.2,
            "{:.1f}", float, "Corner curve updated.",
        )

        def border_get():
            return self.s["border_size"] if self.s["border_size"] is not None else hypr.get("border_size", 2)

        def border_set(v):
            self.s["border_size"] = int(v)

        self.add_scale(
            sec, "Window border width", "Border around the active window", "border size outline width window", 0, 6, 1,
            border_get, border_set, "{:.0f}px",
        )

        def active_op_get():
            v = self.s["active_opacity"] if self.s["active_opacity"] is not None else hypr.get("active_opacity", 1.0)
            return float(v) * 100

        def active_op_set(v):
            self.s["active_opacity"] = round(float(v) / 100, 2)

        self.add_scale(
            sec, "Active window opacity", "Lower it to see the wallpaper through the focused window",
            "opacity transparency active window glass", 50, 100, 1, active_op_get, active_op_set, "{:.0f}%",
        )

        def inactive_op_get():
            v = self.s["inactive_opacity"] if self.s["inactive_opacity"] is not None else hypr.get("inactive_opacity", 0.96)
            return float(v) * 100

        def inactive_op_set(v):
            self.s["inactive_opacity"] = round(float(v) / 100, 2)

        self.add_scale(
            sec, "Inactive window opacity", "Opacity of windows that are not focused", "opacity transparency inactive window",
            30, 100, 1, inactive_op_get, inactive_op_set, "{:.0f}%",
        )

        self.add_switch(
            sec, "Animations", "Smooth open and close motion. Turn off to save battery", "animations motion effects speed fluid",
            lambda: bool(self.s.get("animations", True)), lambda v: self.s.__setitem__("animations", v),
        )

        self.add_theme_switch(
            sec, "Blur", "Blur the wallpaper behind glass surfaces", "blur frosted glass transparency",
            "hypr.blur.enabled", "Blur setting updated.",
        )
        self.add_theme_dropdown(
            sec, "Blur style", "How Hyprland draws the blur", "blur style variant algorithm",
            [(v.replace("_", " ").title(), v) for v in BLUR_VARIANTS], "hypr.blur.variant", "Blur style updated.",
        )
        self.add_theme_scale(
            sec, "Blur size", "Bigger values blur more. Costs GPU time", "blur size radius strength",
            "hypr.blur.size", 0, 16, 1, "{:.0f}px", int, "Blur size updated.",
        )
        self.add_theme_scale(
            sec, "Blur passes", "More passes make the blur smoother", "blur passes quality",
            "hypr.blur.passes", 1, 6, 1, "{:.0f}", int, "Blur passes updated.",
        )
        self.add_theme_scale(
            sec, "Blur vibrancy", "Make colors behind the blur more vivid", "blur vibrancy color saturate",
            "hypr.blur.vibrancy", 0, 1, 0.05, "{:.2f}", float, "Blur vibrancy updated.",
        )
        self.add_theme_scale(
            sec, "Blur noise", "Add a little grain to the blur", "blur noise grain",
            "hypr.blur.noise", 0, 0.1, 0.005, "{:.3f}", float, "Blur noise updated.",
        )
        self.add_theme_scale(
            sec, "Blur contrast", "Contrast of the blurred background", "blur contrast",
            "hypr.blur.contrast", 0.5, 1.5, 0.05, "{:.2f}", float, "Blur contrast updated.",
        )
        self.add_theme_scale(
            sec, "Blur brightness", "Brightness of the blurred background", "blur brightness dark light",
            "hypr.blur.brightness", 0.5, 1.5, 0.05, "{:.2f}", float, "Blur brightness updated.",
        )
        self.add_theme_switch(
            sec, "Blur popups", "Also blur menus and pop-up windows", "blur popups menus dropdowns",
            "hypr.blur.popups", "Popup blur updated.",
        )

        self.add_theme_switch(
            sec, "Window shadows", "Soft shadow around windows", "shadow depth window",
            "hypr.shadow.enabled", "Shadow setting updated.",
        )
        self.add_theme_scale(
            sec, "Shadow size", "How far the shadow reaches", "shadow range size blur",
            "hypr.shadow.range", 0, 60, 1, "{:.0f}px", int, "Shadow size updated.",
        )
        self.add_theme_scale(
            sec, "Shadow vertical offset", "Push the shadow down", "shadow offset down y",
            "hypr.shadow.offset_y", -10, 20, 1, "{:.0f}px", int, "Shadow offset updated.",
        )
        self.add_theme_scale(
            sec, "Shadow opacity", "Strength of the shadow", "shadow opacity alpha strength",
            "hypr.shadow.alpha", 0, 1, 0.05, "{:.2f}", float, "Shadow opacity updated.",
        )

        def reload_wallpaper():
            ok, msg = pv.reload_wallpaper()
            if ok:
                self.toast("Wallpaper reloaded.")
            else:
                self.toast(f"Wallpaper failed: {msg[:70]}")

        def switch_wallpaper():
            pv.spawn([str(pv.SCRIPTS / "wallpaper.sh")])
            self.toast("Wallpaper switcher opened.")

        self.add_button(
            sec, "Wallpaper", "Restart hyprpaper to load the real photo wallpaper again", "wallpaper background image reload refresh restore",
            "Reload wallpaper", reload_wallpaper,
        )
        self.add_button(
            sec, "Wallpaper", "Pick or upload a new wallpaper (SUPER + W)", "wallpaper switch change upload pick new background image",
            "Switch wallpaper", switch_wallpaper,
        )

    def build_bar(self) -> None:
        sec = "bar"
        self.add_theme_scale(sec, "Bar height", "Height of the top bar", "bar waybar height size", "bar.height", 24, 64, 1, "{:.0f}px", int, "Bar height updated.")
        self.add_theme_scale(sec, "Bar opacity", "How much of the wallpaper shows through the bar", "bar waybar opacity transparency glass", "bar.opacity", 0.2, 1.0, 0.02, "{:.2f}", float, "Bar opacity updated.")
        self.add_theme_scale(sec, "Bar corner radius", "Round corners on the bar cards", "bar waybar rounding corner radius", "bar.radius", 0, 24, 1, "{:.0f}px", int, "Bar corners updated.")
        self.add_theme_scale(sec, "Bar margin from screen edge", "Free space around the top bar", "bar waybar margin spacing edge", "bar.margin", 0, 24, 1, "{:.0f}px", int, "Bar margin updated.")
        self.add_theme_scale(sec, "Space between bar items", "Gap between the bar cards", "bar waybar gap spacing", "bar.gap", 0, 16, 1, "{:.0f}px", int, "Bar spacing updated.")
        self.add_theme_scale(sec, "Bar text size", "Font size of the bar text", "bar waybar font text size", "bar.font_size", 10, 20, 1, "{:.0f}px", int, "Bar text size updated.")
        self.add_theme_scale(sec, "Bar border width", "Border around the bar cards", "bar waybar border outline", "bar.border", 0, 3, 1, "{:.0f}px", int, "Bar border updated.")
        self.add_button(
            sec, "Show / hide the bar", "Toggle the top bar without stopping it", "bar waybar hide show toggle",
            "Toggle bar", lambda: (pv.spawn(["pkill", "-SIGUSR1", "-x", "waybar"]), self.toast("Top bar toggled.")),
        )
        self.add_button(
            sec, "Restart the top bar", "Reload the bar after a style change", "bar waybar restart reload",
            "Restart bar", lambda: (pv.spawn(["pkill", "-x", "waybar"]), pv.spawn(["waybar"]), self.toast("Waybar restarted.")),
        )

    def build_launcher(self) -> None:
        sec = "launcher"
        self.add_theme_scale(sec, "Launcher width", "Width of the launcher card. Reopen it to see the change", "launcher width size", "launcher.width", 600, 1200, 10, "{:.0f}px", int, "Launcher width updated. Reopen the launcher to see it.")
        self.add_theme_scale(sec, "Launcher height", "Height of the launcher card. Reopen it to see the change", "launcher height size", "launcher.height", 400, 800, 10, "{:.0f}px", int, "Launcher height updated. Reopen the launcher to see it.")
        self.add_theme_scale(sec, "Launcher sidebar width", "Width of the left info sidebar. Reopen it to see the change", "launcher sidebar width info", "launcher.sidebar", 180, 360, 10, "{:.0f}px", int, "Launcher sidebar updated. Reopen the launcher to see it.")
        self.add_theme_scale(sec, "Launcher opacity", "How much of the wallpaper shows through the launcher", "launcher opacity transparency glass", "launcher.opacity", 0.5, 1.0, 0.02, "{:.2f}", float, "Launcher opacity updated.")
        self.add_theme_scale(sec, "Launcher corner radius", "Round corners of the launcher and lock screen card", "launcher rounding corner radius", "launcher.radius", 0, 30, 1, "{:.0f}px", int, "Launcher corners updated.")
        self.add_theme_scale(sec, "Notifications width", "Width of the notification center panel", "notifications swaync width size panel", "notify.width", 280, 560, 10, "{:.0f}px", int, "Notification width updated.")
        self.add_theme_scale(sec, "Notifications opacity", "How much of the wallpaper shows through notifications", "notifications swaync opacity transparency", "notify.opacity", 0.4, 1.0, 0.02, "{:.2f}", float, "Notification opacity updated.")
        self.add_theme_scale(sec, "Notifications corner radius", "Round corners of notification cards", "notifications swaync rounding radius", "notify.radius", 0, 24, 1, "{:.0f}px", int, "Notification corners updated.")
        self.add_button(
            sec, "Open the launcher", "Open the launcher now to check the size", "launcher open test",
            "Open launcher", lambda: pv.spawn([str(pv.SCRIPTS / "launcher.sh")]),
        )

    def build_terminal(self) -> None:
        sec = "terminal"
        self.add_theme_scale(sec, "Terminal font size", "Font size inside kitty", "terminal kitty font size text", "terminal.font_size", 8, 20, 0.5, "{:.1f}pt", float, "Terminal font size updated.")
        self.add_theme_scale(sec, "Terminal opacity", "How much of the wallpaper shows through kitty", "terminal kitty opacity transparency glass", "terminal.opacity", 0.3, 1.0, 0.02, "{:.2f}", float, "Terminal opacity updated.")
        self.add_theme_scale(sec, "Terminal blur", "Blur behind the terminal window", "terminal kitty blur frosted", "terminal.blur", 0, 64, 2, "{:.0f}", int, "Terminal blur updated.")
        self.add_theme_scale(sec, "Terminal padding", "Space between the text and the window edge", "terminal kitty padding margin", "terminal.padding", 0, 40, 1, "{:.0f}px", int, "Terminal padding updated.")
        self.add_button(
            sec, "Reload open terminals", "Apply the style to open kitty windows", "terminal kitty reload apply",
            "Reload kitty", lambda: (pv.reload_kitty(), self.toast("Terminal reloaded.")),
        )

    def build_windows(self) -> None:
        sec = "windows"
        self.add_dropdown(
            sec, "Tiling layout", "Dwindle splits the focused window; Master keeps one big window",
            "layout tiling dwindle master windows",
            [("Dwindle (default)", "dwindle"), ("Master + stack", "master")],
            lambda: self.s.get("layout") or "dwindle",
            lambda v: (self.s.__setitem__("layout", v), self.queue_apply()),
        )
        self.add_switch(
            sec, "Dwindle: preserve split", "Keep the split direction when a window closes",
            "dwindle preserve split tiling",
            lambda: self._sbool("dwindle_preserve_split", True),
            lambda v: (self.s.__setitem__("dwindle_preserve_split", v), self.queue_apply()),
        )
        self.add_switch(
            sec, "Dwindle: smart split", "Pick the split direction from the monitor shape",
            "dwindle smart split tiling",
            lambda: self._sbool("dwindle_smart_split", False),
            lambda v: (self.s.__setitem__("dwindle_smart_split", v), self.queue_apply()),
        )
        self.add_dropdown(
            sec, "Master: new window position", "Where a new window opens in the master layout",
            "master new status layout",
            [("At master", "master"), ("At the bottom of the stack", "inherit")],
            lambda: self.s.get("master_new_status") or "master",
            lambda v: (self.s.__setitem__("master_new_status", v), self.queue_apply()),
        )
        self.add_switch(
            sec, "Focus new windows", "Give focus to a window when an app opens",
            "focus activate window launch misc",
            lambda: self._sbool("focus_on_activate", True),
            lambda v: (self.s.__setitem__("focus_on_activate", v), self.queue_apply()),
        )
        self.add_switch(
            sec, "Dim inactive windows", "Make unfocused windows darker",
            "dim inactive focus window decoration",
            lambda: self._sbool("dim_inactive", False),
            lambda v: (self.s.__setitem__("dim_inactive", v), self.queue_apply()),
        )

        def dim_get():
            value = self.s.get("dim_strength")
            return float(value) if isinstance(value, (int, float)) else 0.5

        def dim_set(value):
            self.s["dim_strength"] = round(float(value), 2)
            self.queue_apply()

        self.add_scale(
            sec, "Dim strength", "How dark unfocused windows get", "dim strength darkness inactive",
            0.1, 0.9, 0.05, dim_get, dim_set, "{:.2f}", float,
        )

    def build_display(self) -> None:
        sec = "display"
        monitors = pv.hyprctl_json("monitors")
        if not monitors:
            self.add_info(sec, "Monitors", "Hyprland is not running, so monitors cannot be read now.", "monitor display screen")
            return

        def norm_mode(mode: str) -> str:
            base, _, rate = str(mode).partition("@")
            rate = rate.rstrip("Hz")
            try:
                return f"{base}@{int(round(float(rate)))}"
            except ValueError:
                return base

        for mon in monitors:
            name = mon.get("name", "?")
            desc = mon.get("description", "")
            saved = next((m for m in self.s["monitors"] if m.get("name") == name), None)
            if saved is None:
                saved = {
                    "name": name,
                    "mode": "preferred",
                    "position": f"{int(mon.get('x', 0))}x{int(mon.get('y', 0))}",
                    "scale": numstr(mon.get("scale", 1)) or "1",
                    "transform": int(mon.get("transform", 0) or 0),
                    "disabled": bool(mon.get("disabled", False)),
                }
                self.s["monitors"].append(saved)

            def set_if(key, value, m=saved):
                m[key] = value
                self.queue_apply()

            self.add_switch(
                sec, f"{name}: enabled", desc or "Turn this display on or off",
                f"monitor display enable disable screen {name}",
                lambda m=saved: not bool(m.get("disabled", False)),
                lambda v, m=saved, f=set_if: f("disabled", not v),
            )

            current = norm_mode(f"{mon.get('width', 0)}x{mon.get('height', 0)}@{mon.get('refreshRate', 60)}")
            modes = mon.get("availableModes") or []
            opts = [("Preferred", "preferred")]
            seen = set()
            for mode in modes:
                nm = norm_mode(mode)
                if nm not in seen and nm.split("@")[0]:
                    seen.add(nm)
                    opts.append((nm.replace("@", " @ ") + " Hz", nm))
            if current not in seen and mon.get("width"):
                opts.insert(1, (current.replace("@", " @ ") + " Hz (current)", current))
                seen.add(current)
            self.add_dropdown(
                sec, f"{name}: resolution", "Resolution and refresh rate",
                f"monitor resolution refresh rate mode hz {name}", opts,
                lambda m=saved: norm_mode(m.get("mode", "preferred")) if str(m.get("mode", "")).startswith("preferred") is False else "preferred",
                lambda v, m=saved, f=set_if: f("mode", v),
            )

            self.add_dropdown(
                sec, f"{name}: scale", "UI size. 125% or 150% is easy on HiDPI screens",
                f"monitor scale scaling zoom hidpi size {name}",
                [("Auto", "auto"), ("100%", "1"), ("125%", "1.25"), ("150%", "1.5"), ("175%", "1.75"), ("200%", "2")],
                lambda m=saved: ("auto" if str(m.get("scale", "auto")) == "auto" else numstr(m.get("scale", 1))),
                lambda v, m=saved, f=set_if: f("scale", "auto" if v == "auto" else float(v)),
            )

            self.add_dropdown(
                sec, f"{name}: rotation", "Rotate the display",
                f"monitor rotate rotation orientation transform {name}",
                [("0° (normal)", 0), ("90°", 1), ("180°", 2), ("270°", 3)],
                lambda m=saved: str(int(m.get("transform", 0) or 0)),
                lambda v, m=saved, f=set_if: f("transform", int(v)),
            )

            def parse_position(m=saved, default=(0, 0)):
                try:
                    x, y = str(m.get("position", "")).split("x")
                    return int(x), int(y)
                except ValueError:
                    return default

            def set_x(v, m=saved):
                _x, y = parse_position(m)
                m["position"] = f"{int(v)}x{y}"
                self.queue_apply()

            def set_y(v, m=saved):
                x, _y = parse_position(m)
                m["position"] = f"{x}x{int(v)}"
                self.queue_apply()

            self.add_scale(
                sec, f"{name}: horizontal position (X)", "Where the display starts from the left, in pixels",
                f"monitor position monitor layout x {name}", -4000, 8000, 10,
                lambda m=saved: parse_position(m)[0], set_x, "{:.0f}px", float,
            )
            self.add_scale(
                sec, f"{name}: vertical position (Y)", "Where the display starts from the top, in pixels",
                f"monitor position monitor layout y {name}", -4000, 8000, 10,
                lambda m=saved: parse_position(m)[1], set_y, "{:.0f}px", float,
            )

            self.add_button(
                sec, f"{name}: reset", "Go back to automatic mode, scale and position",
                f"monitor reset auto default {name}",
                "Reset display",
                lambda n=name: self.reset_monitor(n),
            )

        self.add_button(
            sec, "All displays: auto layout", "Let Hyprland pick modes and place monitors side by side",
            "monitor auto layout reset all displays",
            "Auto layout",
            lambda: self.auto_layout_monitors(),
        )

    def reset_monitor(self, name: str) -> None:
        self.s["monitors"] = [m for m in self.s["monitors"] if m.get("name") != name]
        pv.save_settings(self.s)
        pv.write_user_lua(self.s, self.bindings)
        lua = f'hl.monitor({{ output = "{name}", mode = "preferred", position = "auto", scale = "auto" }})'
        pv.hyprctl_eval(lua)
        pv.reload_hypr()
        self.toast(f"{name} reset to automatic.")

    def auto_layout_monitors(self) -> None:
        self.s["monitors"] = []
        pv.save_settings(self.s)
        pv.write_user_lua(self.s, self.bindings)
        pv.reload_hypr()
        self.toast("All displays use automatic layout now. Reopen Settings to see the new values.")

    def build_input(self) -> None:
        sec = "input"
        inp = self.s["input"]

        def get(key, default=None):
            return inp.get(key, default)

        def put(key, value):
            inp[key] = value
            self.queue_apply()

        self.add_entry(
            sec, "Keyboard layout", "For example: us, de, fr, gb, or us,de for two layouts",
            "keyboard layout language keymap xkb", lambda: get("kb_layout", "us"), lambda v: put("kb_layout", v), "us",
        )
        self.add_scale(
            sec, "Key repeat rate", "How many times a held key repeats per second", "keyboard repeat rate speed typing",
            10, 100, 5, lambda: get("repeat_rate", 40), lambda v: put("repeat_rate", int(v)), "{:.0f}/s",
        )
        self.add_scale(
            sec, "Key repeat delay", "Wait before a held key starts to repeat", "keyboard repeat delay hold typing",
            100, 1000, 50, lambda: get("repeat_delay", 300), lambda v: put("repeat_delay", int(v)), "{:.0f}ms",
        )
        self.add_scale(
            sec, "Mouse speed", "0 = normal. Negative is slower, positive is faster", "mouse speed sensitivity pointer cursor",
            -1.0, 1.0, 0.05, lambda: get("sensitivity", 0), lambda v: put("sensitivity", round(float(v), 2)), "{:.2f}", float,
        )
        self.add_dropdown(
            sec, "Mouse acceleration", "Adaptive changes speed with mouse movement, Flat does not",
            "mouse accel acceleration pointer speed",
            [("Default", ""), ("Adaptive", "adaptive"), ("Flat (off)", "flat")],
            lambda: get("accel_profile", ""), lambda v: put("accel_profile", v),
        )
        self.add_dropdown(
            sec, "Follow mouse", "How focus follows the mouse pointer",
            "mouse focus follow hover window",
            [("Off", 0), ("Normal", 1), ("Loose", 2), ("Follow window", 3)],
            lambda: int(get("follow_mouse", 1)), lambda v: put("follow_mouse", int(v)),
        )
        self.add_switch(
            sec, "Touchpad: natural scrolling", "Move content in the direction your fingers move",
            "touchpad scroll natural invert mouse wheel",
            lambda: bool(get("natural_scroll", True)), lambda v: put("natural_scroll", v),
        )
        self.add_switch(
            sec, "Touchpad: tap to click", "Tap once to click", "touchpad tap click clickpad",
            lambda: bool(get("tap-to-click", True)), lambda v: put("tap-to-click", v),
        )
        self.add_switch(
            sec, "Touchpad: ignore while typing", "Ignore finger touches while you type",
            "touchpad typing disable palm",
            lambda: bool(get("disable_while_typing", True)), lambda v: put("disable_while_typing", v),
        )
        self.add_entry(
            sec, "Keyboard variant", "Layout variant, for example nodeadkeys or intl",
            "keyboard variant layout xkb", lambda: get("kb_variant", ""), lambda v: put("kb_variant", v), "none",
        )
        self.add_entry(
            sec, "Keyboard options", "XKB options, for example caps:escape or compose:ralt",
            "keyboard options xkb caps escape compose", lambda: get("kb_options", ""), lambda v: put("kb_options", v), "none",
        )
        self.add_switch(
            sec, "Numlock on at login", "Turn Num Lock on when the session starts", "numlock keyboard login",
            lambda: bool(get("numlock_by_default", False)), lambda v: put("numlock_by_default", v),
        )
        self.add_scale(
            sec, "Scroll speed", "Mouse wheel and touchpad scroll multiplier", "scroll speed mouse wheel touchpad",
            0.1, 2.0, 0.05, lambda: float(get("scroll_factor", 1.0) or 1.0),
            lambda v: put("scroll_factor", round(float(v), 2)), "{:.2f}x", float,
        )
        self.add_dropdown(
            sec, "Touchpad scroll method", "How two-finger scrolling works", "touchpad scroll method two finger edge",
            [("Two fingers", "two_finger"), ("Edge", "edge"), ("Hold button + move", "on_button_down"), ("None", "none")],
            lambda: get("scroll_method", "two_finger"), lambda v: put("scroll_method", v),
        )
        self.add_switch(
            sec, "Touchpad: tap and drag", "Tap and hold to drag items", "touchpad tap drag",
            lambda: bool(get("tap-and-drag", True)), lambda v: put("tap-and-drag", v),
        )
        self.add_switch(
            sec, "Mouse: left handed", "Swap the left and right mouse buttons", "mouse left handed buttons swap",
            lambda: bool(get("left_handed", False)), lambda v: put("left_handed", v),
        )

    def build_keybinds(self) -> None:
        sec = "keybinds"
        defaults = {a[0]: a[4] for a in pv.BIND_ACTIONS}
        for action, label, _kind, _value, default_keys in pv.BIND_ACTIONS:
            current = self.bindings.get(action, default_keys)
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            key_label = Gtk.Label(label=current)
            key_label.add_css_class("setting-value")
            key_label.set_size_request(150, -1)
            key_label.set_xalign(1)
            box.append(key_label)

            def change(_w, a=action, lbl=label, kl=key_label):
                def done(combo, a=a, kl=kl):
                    self.bindings[a] = combo
                    pv.save_binds(self.bindings)
                    pv.write_user_lua(self.s, self.bindings)
                    pv.reload_hypr()
                    kl.set_text(combo)
                    self.toast(f"{lbl}: {combo}")

                KeyCapture(self, lbl, done).present()

            change_btn = Gtk.Button(label="Change")
            change_btn.add_css_class("pv-button")
            change_btn.connect("clicked", change)
            box.append(change_btn)

            reset_btn = Gtk.Button(label="Reset")
            reset_btn.add_css_class("pv-button")
            reset_btn.set_visible(action in self.bindings)

            def reset(_w, a=action, d=default_keys, kl=key_label, rb=reset_btn):
                self.bindings.pop(a, None)
                pv.save_binds(self.bindings)
                pv.write_user_lua(self.s, self.bindings)
                pv.reload_hypr()
                kl.set_text(d)
                rb.set_visible(False)
                self.toast("Key binding reset to default.")

            reset_btn.connect("clicked", reset)
            box.append(reset_btn)

            self.add_row(
                sec, label, f"Default: {default_keys}. Click Change, then press the new keys.",
                f"keybind shortcut keys hotkey {action} {label}", box,
            )

    def build_dock(self) -> None:
        sec = "dock"

        def save_dock():
            write_dock_env(self.dock_env)
            pv.restart_dock()

        def autohide_set(v):
            self.dock_env["DOCK_AUTOHIDE"] = "1" if v else "0"
            save_dock()
            self.toast("Dock auto-hide " + ("on. Move the mouse to the bottom edge to show it." if v else "off."))

        def icon_set(v):
            self.dock_env["DOCK_ICON"] = str(int(v))
            save_dock()

        self.add_switch(
            sec, "Auto-hide the dock", "The dock hides and appears when the mouse touches the bottom edge",
            "dock autohide hide show bottom bar",
            lambda: self.dock_env.get("DOCK_AUTOHIDE", "0") == "1", autohide_set,
        )
        self.add_scale(
            sec, "Dock icon size", "Size of the app icons on the dock", "dock icon size big small",
            32, 64, 2, lambda: float(self.dock_env.get("DOCK_ICON", "44")), icon_set, "{:.0f}px",
        )
        self.add_theme_scale(sec, "Dock opacity", "How much of the wallpaper shows through the dock", "dock opacity transparency glass", "dock.opacity", 0.2, 1.0, 0.02, "{:.2f}", float, "Dock opacity updated.")
        self.add_theme_scale(sec, "Dock corner radius", "Round corners of the dock card", "dock rounding corner radius", "dock.radius", 0, 32, 1, "{:.0f}px", int, "Dock corners updated.")
        self.add_theme_scale(sec, "Dock bottom margin", "Free space between the dock and the bottom edge", "dock margin gap edge", "dock.margin", 0, 30, 1, "{:.0f}px", int, "Dock margin updated.")

        self.add_info(
            sec, "Pin apps from the launcher",
            "Press SUPER + SPACE, then right-click an app > Pin to dock", "pin dock pinned launcher right click",
        )

        pins = pv.load_pins()
        if not pins:
            self.add_info(sec, "Pinned apps", "No pinned apps yet.", "pinned apps dock")
        for pin in pins:
            btn = Gtk.Button(label="Unpin")
            btn.add_css_class("pv-danger")

            def unpin(_w, p=pin, b=btn):
                remaining = [x for x in pv.load_pins() if x != p]
                pv.save_pins(remaining)
                pv.restart_dock()
                b.set_label("Unpinned")
                b.set_sensitive(False)
                self.toast(f"{p} removed from the dock.")

            btn.connect("clicked", unpin)
            self.add_row(sec, pin, "Pinned on the dock", f"pinned {pin}", btn)

        self.add_button(
            sec, "Test the launcher", "Open the launcher now to check it", "launcher open test rofi",
            "Open launcher", lambda: pv.spawn([str(pv.SCRIPTS / "launcher.sh")]),
        )
        self.add_button(
            sec, "Show / hide the dock", "Toggle the dock now", "dock hide show toggle",
            "Toggle dock", lambda: pv.spawn([str(pv.SCRIPTS / "dock.sh"), "toggle"]),
        )
        self.add_button(
            sec, "Restart the dock", "Use this after you edit the dock style by hand", "dock restart reload",
            "Restart dock", lambda: (pv.restart_dock(), self.toast("Dock restarted.")),
        )

    def build_about(self) -> None:
        sec = "about"
        ver = pv.run(["hyprctl", "version"], timeout=5)
        hypr_ver = ver.stdout.splitlines()[0] if ver is not None and ver.returncode == 0 and ver.stdout else "not running"
        repo = pv.repo_dir()
        self.add_info(sec, "System", pv.os_name(), "system os linux version about")
        self.add_info(sec, "Hyprland", hypr_ver, "hyprland version about")
        self.add_info(sec, "Theme", str(self.theme_data.get("name", "Pixelated Heaven")), "theme name about")
        self.add_info(sec, "Shell", f"{self.theme_data.get('shell', 'pixaven')} shell", "shell about")
        self.add_info(sec, "Dotfiles", str(repo) if repo else "not found", "dotfiles repo path about")
        self.add_info(sec, "Settings saved in", str(pv.STATE_DIR), "settings config path about")

        self.add_button(
            sec, "Reload Hyprland", "Apply the config and user.lua again", "reload hyprland apply config restart",
            "Reload Hyprland", lambda: (pv.reload_hypr(), self.toast("Hyprland reloaded.")),
        )
        self.add_button(
            sec, "Restart Waybar", "Use this if the top bar looks wrong", "waybar restart bar top",
            "Restart Waybar", lambda: (pv.spawn(["pkill", "-x", "waybar"]), pv.spawn(["waybar"]), self.toast("Waybar restarted.")),
        )
        self.add_button(
            sec, "Recompile the theme", "Run theme/apply.mjs to rebuild all generated color files",
            "theme compile apply colors regenerate",
            "Recompile theme", lambda: (lambda ok, msg: self.toast("Theme compiled." if ok else f"Failed: {msg[:70]}"))(*pv.compile_theme()),
        )
        self.add_button(
            sec, "Remove my overrides", "Delete user.lua, settings.json and keybinds.json and go back to the repo defaults",
            "reset overrides defaults user.lua clear",
            "Reset all overrides", self.reset_overrides, css="pv-danger",
        )

    def reset_overrides(self) -> None:
        for path in (pv.SETTINGS_FILE, pv.BINDS_FILE):
            try:
                path.unlink()
            except OSError:
                pass
        try:
            pv.USER_LUA.write_text("-- Your personal overrides (reset from the pixaven Settings app).\n")
        except OSError:
            pass
        pv.reload_hypr()
        self.s = pv.load_settings()
        self.bindings = pv.load_binds()
        self.toast("All overrides removed. Reopen Settings to see the defaults.")

    # ------------------------------------------------------------ filter

    def apply_filter(self) -> None:
        if self._filling:
            return
        query = self.search.get_text().strip().lower()
        words = query.split()
        for section, rows in self.section_rows.items():
            visible_count = 0
            for entry in rows:
                if query:
                    match = all(w in entry["keywords"] for w in words)
                else:
                    match = section == self.section
                entry["widget"].set_visible(match)
                if match:
                    visible_count += 1
            head, card = self.section_widgets[section]
            head.set_visible(visible_count > 0)
            card.set_visible(visible_count > 0)


class SettingsApp(Gtk.Application):
    def __init__(self) -> None:
        super().__init__(application_id="land.pixaven.Settings", flags=Gio.ApplicationFlags.NON_UNIQUE)

    def do_activate(self) -> None:
        load_css()
        win = SettingsWindow(self)
        win.present()


def main() -> int:
    return SettingsApp().run([sys.argv[0]])


if __name__ == "__main__":
    raise SystemExit(main())
