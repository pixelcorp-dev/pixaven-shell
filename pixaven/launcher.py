#!/usr/bin/env python3
"""pixaven launcher (Pixelated Heaven).

Left sidebar : OS logo + OS name, shell, user, host, theme, clock, date,
               uptime and the theme colors.
Right column : search bar above ONE list of apps with their real icons.

Click an app to open it. Right-click an app to pin it to the dock or unpin it
(pins are written to ~/.cache/nwg-dock-pinned, the file nwg-dock-hyprland reads).

Keys: type to search, Up/Down to move, Enter to open, Esc to close.
"""

from __future__ import annotations

import datetime
import sys
from ctypes import CDLL
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as pv  # noqa: E402

# gtk4-layer-shell must be loaded before libwayland-client (which GTK loads
# when `gi` is imported). Without this, the launcher becomes a normal window
# in the dock instead of a Wayland layer-shell overlay.
for _lib in ("libgtk4-layer-shell.so.0", "libgtk4-layer-shell.so"):
    try:
        CDLL(_lib, mode=2)  # RTLD_GLOBAL
        break
    except OSError:
        continue

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("Pango", "1.0")
from gi.repository import Gdk, Gio, GLib, Gtk, Pango  # noqa: E402

try:
    gi.require_version("Gtk4LayerShell", "1.0")
    from gi.repository import Gtk4LayerShell as LayerShell  # noqa: E402
except (ValueError, ImportError):
    LayerShell = None

if LayerShell is not None:
    try:
        if not LayerShell.is_supported():
            LayerShell = None
    except Exception:
        LayerShell = None

SWATCH_KEYS = ["accent", "accent2", "sky", "teal", "green", "yellow", "peach", "pink", "red", "text"]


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


def icon_paintable(name: str, size: int):
    """Return a paintable for an icon name or an absolute file path."""
    display = Gdk.Display.get_default()
    if display is None:
        return None
    try:
        if name and name.startswith("/") and Path(name).is_file():
            return Gdk.Texture.new_from_filename(name)
        theme = Gtk.IconTheme.get_for_display(display)
        if name:
            paintable = theme.lookup_icon(name, None, size, 1, Gtk.TextDirection.NONE, 0)
            if paintable is not None:
                return paintable
        return theme.lookup_icon("application-x-executable", None, size, 1, Gtk.TextDirection.NONE, 0)
    except GLib.Error:
        return None


def icon_image(name: str, size: int) -> Gtk.Widget:
    paintable = icon_paintable(name, size)
    if paintable is None:
        label = Gtk.Label(label="▢")
        label.set_size_request(size, size)
        return label
    image = Gtk.Image.new_from_paintable(paintable)
    image.set_pixel_size(size)
    return image


class LauncherWindow(Gtk.Window):
    def __init__(self, app: Gtk.Application):
        super().__init__(application=app, title="pixaven-launcher")
        self.set_decorated(False)
        self.set_resizable(False)
        self.add_css_class("launcher-window")
        self._closing = False
        self._was_active = False
        self._focus_source = 0
        self.theme = pv.read_theme()
        self.apps: list[dict] = []
        self.row_apps: dict[Gtk.ListBoxRow, dict] = {}
        self.rows: list[Gtk.ListBoxRow] = []

        # The card size is the same for the layer-shell overlay and the plain
        # window fallback. It comes from theme.json -> launcher so Settings can
        # change it.
        launch_theme = self.theme.get("launcher", {}) if isinstance(self.theme, dict) else {}
        self.width = int(launch_theme.get("width", 820))
        self.height = int(launch_theme.get("height", 560))
        self.sidebar_width = int(launch_theme.get("sidebar", 240))
        self.set_default_size(self.width, self.height)

        if LayerShell is not None:
            # No anchors: the Wayland layer-shell protocol centers the surface.
            LayerShell.init_for_window(self)
            LayerShell.set_namespace(self, "pixaven-launcher")
            LayerShell.set_layer(self, LayerShell.Layer.OVERLAY)
            # ON_DEMAND lets the compositor move focus to another window on click,
            # so the launcher closes when the user clicks elsewhere.
            LayerShell.set_keyboard_mode(self, LayerShell.KeyboardMode.ON_DEMAND)
            try:
                LayerShell.set_exclusive_zone(self, -1)  # ignore bar and dock
            except (AttributeError, GLib.Error):
                pass
        else:
            # launcher.sh falls back to rofi when layer shell is missing. This
            # path only runs when launcher.py is started by hand.
            self.set_title("pixaven-launcher")

        self.connect("close-request", self.on_close)
        self.connect("notify::is-active", self.on_active_changed)
        self.build()
        self.reload_apps()

        keys = Gtk.EventControllerKey()
        keys.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        keys.connect("key-pressed", self.on_key)
        self.add_controller(keys)

        GLib.timeout_add_seconds(1, self.tick)
        self.tick()

    # ------------------------------------------------------------- layout

    def build(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        root.add_css_class("launcher")
        self.set_child(root)

        root.append(self.build_sidebar())
        root.append(self.build_main())

    def build_sidebar(self) -> Gtk.Widget:
        side = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        side.add_css_class("sidebar")
        side.set_size_request(self.sidebar_width, -1)

        # pixaven logo (pixel-art terminal, moon and hills) + OS name
        logo = None
        logo_file = pv.STATE_DIR / "logo.svg"
        if logo_file.is_file():
            try:
                logo = Gtk.Image.new_from_file(str(logo_file))
                logo.set_pixel_size(72)
            except GLib.Error:
                logo = None
        if logo is None:
            fallback = None
            display = Gdk.Display.get_default()
            if display is not None:
                theme = Gtk.IconTheme.get_for_display(display)
                for name in ("pixaven", "archlinux-logo", "distributor-logo"):
                    if theme.has_icon(name):
                        fallback = icon_image(name, 56)
                        break
            logo = fallback if fallback is not None else Gtk.Label(label="✦")
            if fallback is None:
                logo.add_css_class("side-oslogo")
        logo.set_halign(Gtk.Align.CENTER)
        side.append(logo)

        os_label = Gtk.Label(label=pv.os_name())
        os_label.add_css_class("side-os")
        os_label.set_halign(Gtk.Align.CENTER)
        side.append(os_label)

        shell = Gtk.Label(label=f"{self.theme.get('shell', 'pixaven')} shell")
        shell.add_css_class("side-shell")
        shell.set_halign(Gtk.Align.CENTER)
        side.append(shell)

        side.append(self.separator())

        facts = Gtk.Grid(column_spacing=10, row_spacing=4)
        import getpass
        import socket

        try:
            user = getpass.getuser()
        except Exception:
            user = "user"
        rows = [
            ("user", user),
            ("host", socket.gethostname()),
            ("theme", self.theme.get("name", "Pixelated Heaven")),
            ("hypr", "0.57 · lua"),
        ]
        for i, (key, value) in enumerate(rows):
            k = Gtk.Label(label=key, xalign=0)
            k.add_css_class("side-key")
            v = Gtk.Label(label=value, xalign=0)
            v.add_css_class("side-val")
            v.set_ellipsize(Pango.EllipsizeMode.END)
            v.set_hexpand(True)
            facts.attach(k, 0, i, 1, 1)
            facts.attach(v, 1, i, 1, 1)
        side.append(facts)

        side.append(self.separator())

        self.clock_label = Gtk.Label(label="--:--")
        self.clock_label.add_css_class("side-clock")
        self.clock_label.set_halign(Gtk.Align.CENTER)
        side.append(self.clock_label)

        self.date_label = Gtk.Label(label="")
        self.date_label.add_css_class("side-date")
        self.date_label.set_halign(Gtk.Align.CENTER)
        side.append(self.date_label)

        self.uptime_label = Gtk.Label(label="")
        self.uptime_label.add_css_class("side-uptime")
        self.uptime_label.set_halign(Gtk.Align.CENTER)
        side.append(self.uptime_label)

        side.append(self.separator())

        swatches = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        swatches.set_halign(Gtk.Align.CENTER)
        palette = self.theme.get("palette", {})
        for key in SWATCH_KEYS:
            color = palette.get(key)
            if not color:
                continue
            dot = Gtk.Box()
            dot.add_css_class("swatch")
            dot.set_size_request(11, 11)
            dot.set_tooltip_text(key)
            css = Gtk.CssProvider()
            css.load_from_data(f".swatch {{ background-color: {color}; }}".encode())
            dot.get_style_context().add_provider(css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            swatches.append(dot)
        side.append(swatches)

        tip = Gtk.Label(label="Right-click an app to pin it on the dock")
        tip.add_css_class("footer-hint")
        tip.set_halign(Gtk.Align.CENTER)
        tip.set_wrap(True)
        tip.set_margin_top(12)
        side.append(tip)

        return side

    @staticmethod
    def separator() -> Gtk.Widget:
        sep = Gtk.Box()
        sep.add_css_class("side-sep")
        return sep

    def build_main(self) -> Gtk.Widget:
        main = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        main.add_css_class("main-col")
        main.set_size_request(max(320, self.width - self.sidebar_width - 20), max(240, self.height - 40))

        self.search = Gtk.SearchEntry()
        self.search.add_css_class("search-entry")
        self.search.set_placeholder_text("Search apps…")
        self.search.connect("search-changed", lambda *_: self.refilter())
        self.search.connect("activate", lambda *_: self.launch_selected())
        main.append(self.search)

        self.listbox = Gtk.ListBox()
        self.listbox.add_css_class("app-list")
        self.listbox.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.listbox.set_activate_on_single_click(True)
        self.listbox.connect("row-activated", self.on_row_activated)
        self.listbox.set_valign(Gtk.Align.START)

        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroller.set_vexpand(True)
        scroller.set_min_content_height(420)
        scroller.set_child(self.listbox)
        main.append(scroller)

        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        for text in ("↑↓ move", "↵ open", "esc close", "right-click pin"):
            hint = Gtk.Label(label=text)
            hint.add_css_class("footer-hint")
            footer.append(hint)
        self.count_label = Gtk.Label(label="")
        self.count_label.add_css_class("footer-count")
        self.count_label.set_hexpand(True)
        self.count_label.set_halign(Gtk.Align.END)
        footer.append(self.count_label)
        main.append(footer)

        return main

    # -------------------------------------------------------------- apps

    def reload_apps(self) -> None:
        self.apps = pv.desktop_entries()
        self.refilter()

    def refilter(self) -> None:
        query = self.search.get_text().strip().lower()
        pins = pv.load_pins()

        def score(app: dict) -> tuple[int, str]:
            return (0 if app["class_key"] in pins else 1, app["name"].lower())

        matches = []
        for app in sorted(self.apps, key=score):
            haystack = " ".join(
                [app["name"], app["comment"], app["keywords"], app["id"], app["exec"]]
            ).lower()
            if not query or all(word in haystack for word in query.split()):
                matches.append(app)

        child = self.listbox.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            self.listbox.remove(child)
            child = nxt

        self.rows = []
        self.row_apps = {}
        for app in matches:
            row = self.build_row(app, app["class_key"] in pins)
            self.row_apps[row] = app
            self.rows.append(row)
            self.listbox.append(row)

        if self.rows:
            self.listbox.select_row(self.rows[0])
        self.count_label.set_text(f"{len(matches)} of {len(self.apps)} apps")

    def build_row(self, app: dict, pinned: bool) -> Gtk.ListBoxRow:
        row = Gtk.ListBoxRow()
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        box.add_css_class("app-row")
        box.append(icon_image(app["icon"], 30))

        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        texts.set_hexpand(True)
        texts.set_valign(Gtk.Align.CENTER)
        name = Gtk.Label(label=app["name"], xalign=0)
        name.add_css_class("app-row-name")
        name.set_ellipsize(Pango.EllipsizeMode.END)
        texts.append(name)
        if app["comment"]:
            comment = Gtk.Label(label=app["comment"], xalign=0)
            comment.add_css_class("app-row-comment")
            comment.set_ellipsize(Pango.EllipsizeMode.END)
            texts.append(comment)
        box.append(texts)

        if pinned:
            pin = Gtk.Label(label="●")
            pin.add_css_class("app-pin")
            pin.set_valign(Gtk.Align.CENTER)
            pin.set_tooltip_text("Pinned on the dock")
            box.append(pin)

        row.set_child(box)

        click = Gtk.GestureClick()
        click.set_button(3)
        click.connect("pressed", self.on_right_click, row)
        row.add_controller(click)
        return row

    # ----------------------------------------------------------- actions

    def launch_app(self, app: dict) -> None:
        # Start the app before the window closes. closing quits the Gtk app, so
        # a delayed timeout here would never run.
        ok = pv.launch_entry(app)
        if not ok:
            pv.notify("pixaven", f"Could not start {app['name']}")
        self.quit_app()

    def launch_selected(self) -> None:
        row = self.listbox.get_selected_row()
        app = self.row_apps.get(row) if row is not None else None
        if app is not None:
            self.launch_app(app)
        elif self.rows:
            self.launch_app(self.row_apps[self.rows[0]])

    def on_row_activated(self, _listbox, row) -> None:
        app = self.row_apps.get(row)
        if app is not None:
            self.launch_app(app)

    def on_right_click(self, _gesture, _n_press, x, y, row) -> None:
        app = self.row_apps.get(row)
        if app is None:
            return
        pinned = app["class_key"] in pv.load_pins()

        pop = Gtk.Popover()
        pop.add_css_class("popover")
        pop.set_has_arrow(True)
        # Force dark styling on the popover even if the display-level
        # provider does not reach this surface: GTK4 popovers render their
        # background on a child "contents" node, so style it directly.
        _pop_css = b"""
        popover, popover > contents, popover contents {
            background: #13161f;
            background-color: #13161f;
            color: #f0f2f8;
            border: none;
            border-radius: 12px;
            padding: 0;
        }
        .popover-content {
            background: #13161f;
            background-color: #13161f;
            color: #f0f2f8;
            border: 1px solid rgba(240, 242, 248, 0.14);
            border-radius: 11px;
            padding: 6px;
        }
        popover button {
            background-color: transparent;
            color: #f0f2f8;
            padding: 7px 12px;
            border-radius: 8px;
            border: none;
            font-size: 13px;
            box-shadow: none;
        }
        popover button:hover {
            background-color: rgba(240, 242, 248, 0.12);
        }
        """
        _provider = Gtk.CssProvider()
        try:
            _provider.load_from_data(_pop_css)
            pop.get_style_context().add_provider(_provider, Gtk.STYLE_PROVIDER_PRIORITY_USER)
        except GLib.Error:
            pass
        menu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        menu.add_css_class("popover-content")

        open_btn = Gtk.Button(label="Open")
        open_btn.set_has_frame(False)
        open_btn.connect("clicked", lambda *_: (pop.popdown(), self.launch_app(app)))
        menu.append(open_btn)

        pin_label = "Unpin from dock" if pinned else "Pin to dock"
        pin_btn = Gtk.Button(label=pin_label)
        pin_btn.set_has_frame(False)

        def do_pin(*_args):
            pop.popdown()
            now = pv.toggle_pin(app["class_key"])
            pv.notify("pixaven dock", f"{app['name']} {'pinned' if now else 'unpinned'}")
            self.refilter()

        pin_btn.connect("clicked", do_pin)
        menu.append(pin_btn)

        pop.set_child(menu)
        pop.set_parent(row)
        rect = Gdk.Rectangle()
        rect.x, rect.y, rect.width, rect.height = int(x), int(y), 1, 1
        pop.set_pointing_to(rect)
        pop.popup()

    def on_key(self, _controller, keyval, _keycode, _state) -> bool:
        name = Gdk.keyval_name(keyval) or ""
        if name == "Escape":
            self.quit_app()
            return True
        if name in ("Return", "KP_Enter", "ISO_Enter"):
            self.launch_selected()
            return True
        if name in ("Down", "Up"):
            self.move_selection(1 if name == "Down" else -1)
            return True
        if name == "Page_Down":
            self.move_selection(8)
            return True
        if name == "Page_Up":
            self.move_selection(-8)
            return True
        return False

    def move_selection(self, delta: int) -> None:
        if not self.rows:
            return
        current = self.listbox.get_selected_row()
        index = self.rows.index(current) if current in self.rows else -1
        index = max(0, min(len(self.rows) - 1, index + delta))
        row = self.rows[index]
        self.listbox.select_row(row)
        row.grab_focus()
        self.search.grab_focus()
        self.search.set_position(-1)

    def tick(self) -> bool:
        now = datetime.datetime.now()
        self.clock_label.set_text(now.strftime("%H:%M"))
        self.date_label.set_text(now.strftime("%a, %d %b"))
        self.uptime_label.set_text(f"up {pv.uptime_text()}")
        return True

    def quit_app(self) -> None:
        """Close the launcher now and stop the process even if close is slow."""
        if self._closing:
            return
        self._closing = True
        self.close()
        GLib.timeout_add(150, self._force_quit)

    def _force_quit(self) -> bool:
        app = self.get_application()
        if app is not None:
            app.quit()
        return False

    def on_active_changed(self, *_args) -> None:
        if self.is_active():
            self._was_active = True
            if self._focus_source:
                GLib.source_remove(self._focus_source)
                self._focus_source = 0
            return
        if not self._was_active:
            return
        if self._focus_source:
            GLib.source_remove(self._focus_source)
        self._focus_source = GLib.timeout_add(120, self.close_if_inactive)

    def close_if_inactive(self) -> bool:
        self._focus_source = 0
        if not self.is_active():
            self.quit_app()
        return False

    def on_close(self, *_args) -> bool:
        app = self.get_application()
        if app is not None:
            app.quit()
        return False


class LauncherApp(Gtk.Application):
    def __init__(self) -> None:
        super().__init__(application_id="land.pixaven.Launcher", flags=Gio.ApplicationFlags.NON_UNIQUE)

    def do_activate(self) -> None:
        load_css()
        win = LauncherWindow(self)
        win.present()
        win.search.grab_focus()


def main() -> int:
    return LauncherApp().run([sys.argv[0]])


if __name__ == "__main__":
    raise SystemExit(main())
