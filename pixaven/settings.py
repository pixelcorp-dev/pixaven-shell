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

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as pv  # noqa: E402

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

SECTIONS = [
    ("appearance", "Appearance", "Colors, spacing, corners and effects"),
    ("display", "Display", "Monitors: resolution, scale, rotation and position"),
    ("input", "Input", "Keyboard, mouse and touchpad"),
    ("keybinds", "Keybinds", "Change the keys for common actions"),
    ("dock", "Dock", "The bottom dock and pinned apps"),
    ("about", "About", "System info and quick actions"),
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
        self.add_css_class("settings")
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
        self.section = "appearance"
        self.rows: list[dict] = []
        self.section_widgets: dict[str, tuple[Gtk.Widget, Gtk.Widget]] = {}
        self.section_rows: dict[str, list[dict]] = {key: [] for key, _t, _d in SECTIONS}
        self._apply_source = 0
        self._status_source = 0
        self._filling = False

        keys = Gtk.EventControllerKey()
        keys.connect("key-pressed", self.on_key)
        self.add_controller(keys)

        self.build_ui()
        self.build_rows()
        self.apply_filter()
        self.search.grab_focus()

    # ---------------------------------------------------------------- UI

    def build_ui(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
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
        self.toast(note or "Theme compiled and applied. Reopen Settings to see its new colors.")

    # ------------------------------------------------------ all sections

    def build_rows(self) -> None:
        self._filling = True
        try:
            self.build_appearance()
            self.build_display()
            self.build_input()
            self.build_keybinds()
            self.build_dock()
            self.build_about()
        finally:
            self._filling = False

    def build_appearance(self) -> None:
        sec = "appearance"
        palette = self.theme_data.get("palette", {})
        hypr = self.theme_data.get("hypr", {})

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

        self.add_switch(
            sec, "Window shadows", "Soft shadow around windows", "shadow depth window",
            lambda: bool(self.s.get("shadow_enabled", True)), lambda v: self.s.__setitem__("shadow_enabled", v),
        )

        def regen_wallpaper():
            ok, msg = pv.regenerate_wallpaper()
            if ok:
                pv.spawn(["pkill", "-x", "hyprpaper"])
                pv.spawn(["hyprpaper"])
                self.toast("Wallpaper redrawn from the theme colors.")
            else:
                self.toast(f"Wallpaper failed: {msg[:70]}")

        self.add_button(
            sec, "Wallpaper", "Redraw the default wallpaper from the current accent color", "wallpaper background image redraw regenerate",
            "Redraw wallpaper", regen_wallpaper,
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
            sec, "Keyboard layout", "For example: us, de, fr, gb, or us,de to switch with SUPER + Space later",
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

        self.add_info(
            sec, "Pin apps from the launcher",
            "Press SUPER + R, then right-click an app > Pin to dock", "pin dock pinned launcher right click",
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
