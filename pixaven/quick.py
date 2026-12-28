#!/usr/bin/env python3
"""pixaven quick settings (Pixelated Heaven).

A small drop-down card under the top bar, opened by clicking a status module:

    quick.py network     Wi-Fi: on/off, list of networks, connect, settings
    quick.py bluetooth   Bluetooth: on/off, scan, pair/connect devices
    quick.py battery     battery level, power draw, power profile
    quick.py audio       volume, mute, output devices
    quick.py power       power menu (lock, logout, suspend, reboot, shutdown)

The page opens with `hypr/scripts/quick.sh <page>`. Clicking the same bar
button again (or pressing Esc, or clicking outside) closes it.
"""

from __future__ import annotations

import re
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as pv  # noqa: E402

# gtk4-layer-shell must be loaded before libwayland-client (loaded by `gi`).
for _lib in ("libgtk4-layer-shell.so.0", "libgtk4-layer-shell.so"):
    try:
        from ctypes import CDLL

        CDLL(_lib, mode=2)
        break
    except OSError:
        continue

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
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

PAGES = {
    "network": ("Wi-Fi", "network-wireless-symbolic"),
    "bluetooth": ("Bluetooth", "bluetooth-active-symbolic"),
    "battery": ("Battery", "battery-good-symbolic"),
    "audio": ("Sound", "audio-volume-high-symbolic"),
    "power": ("Power", "system-shutdown-symbolic"),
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


def text_label(text: str, css: str = "", xalign: float = 0.0) -> Gtk.Label:
    label = Gtk.Label(label=text, xalign=xalign)
    if css:
        label.add_css_class(css)
    return label


def icon_widget(name: str, size: int = 18) -> Gtk.Widget:
    display = Gdk.Display.get_default()
    if display is not None and name:
        try:
            theme = Gtk.IconTheme.get_for_display(display)
            if theme.has_icon(name):
                image = Gtk.Image.new_from_icon_name(name)
                image.set_pixel_size(size)
                return image
        except GLib.Error:
            pass
    fallback = Gtk.Label(label="•")
    fallback.set_size_request(size, size)
    return fallback


def nm_split(line: str) -> list[str]:
    """Split one nmcli -t line on unescaped ':' characters."""
    out, cur, i = [], "", 0
    while i < len(line):
        ch = line[i]
        if ch == "\\" and i + 1 < len(line):
            cur += line[i + 1]
            i += 2
            continue
        if ch == ":":
            out.append(cur)
            cur = ""
        else:
            cur += ch
        i += 1
    out.append(cur)
    return out


def human_bytes(num: float) -> str:
    for unit in ("B", "KiB", "MiB", "GiB"):
        if abs(num) < 1024:
            return f"{num:.1f} {unit}"
        num /= 1024
    return f"{num:.1f} TiB"


class QuickWindow(Gtk.Window):
    def __init__(self, app: Gtk.Application, page: str):
        super().__init__(application=app, title="pixaven-quick")
        self.page = page if page in PAGES else "power"
        self._closing = False
        self._was_active = False
        self._focus_source = 0
        self._pending: tuple[str, str, bool] | None = None  # ssid, device, secured
        self._password_entry: Gtk.PasswordEntry | None = None
        self._audio_updating = False
        self._confirm: dict[str, int] = {}

        self.set_decorated(False)
        self.set_resizable(False)
        self.add_css_class("quick-window")
        self.set_default_size(390, -1)

        if LayerShell is not None:
            LayerShell.init_for_window(self)
            LayerShell.set_namespace(self, "pixaven-quick")
            LayerShell.set_layer(self, LayerShell.Layer.OVERLAY)
            LayerShell.set_anchor(self, LayerShell.Edge.TOP, True)
            LayerShell.set_anchor(self, LayerShell.Edge.RIGHT, True)
            # ON_DEMAND gives the keyboard only when the user clicks in the card.
            # This lets the compositor move focus to another window on click,
            # so the card closes when the user clicks elsewhere.
            LayerShell.set_keyboard_mode(self, LayerShell.KeyboardMode.ON_DEMAND)
            theme = pv.read_theme()
            bar = theme.get("bar", {}) if isinstance(theme, dict) else {}
            top = int(bar.get("height", 38)) + 2 * int(bar.get("margin", 10)) + 4
            LayerShell.set_margin(self, LayerShell.Edge.TOP, top)
            LayerShell.set_margin(self, LayerShell.Edge.RIGHT, 12)
            try:
                LayerShell.set_exclusive_zone(self, -1)
            except (AttributeError, GLib.Error):
                pass

        self.connect("close-request", self.on_close)
        self.connect("notify::is-active", self.on_active_changed)
        self.build()

        keys = Gtk.EventControllerKey()
        keys.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        keys.connect("key-pressed", self.on_key)
        self.add_controller(keys)

    # ------------------------------------------------------------- layout

    def build(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        root.add_css_class("quick")
        self.set_child(root)

        title, icon_name = PAGES[self.page]
        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        header.add_css_class("quick-head")
        header.append(icon_widget(icon_name, 18))
        title_label = text_label(title, "quick-title")
        title_label.set_hexpand(True)
        header.append(title_label)

        refresh = Gtk.Button(label="↻")
        refresh.add_css_class("quick-icon-btn")
        refresh.set_tooltip_text("Refresh")
        refresh.connect("clicked", lambda *_: self.render())
        header.append(refresh)

        close = Gtk.Button(label="✕")
        close.add_css_class("quick-icon-btn")
        close.set_tooltip_text("Close (Esc)")
        close.connect("clicked", lambda *_: self.quit_app())
        header.append(close)
        root.append(header)

        sep = Gtk.Box()
        sep.add_css_class("quick-sep")
        root.append(sep)

        self.content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.content.add_css_class("quick-body")
        root.append(self.content)

        self.render()

    def clear_content(self) -> None:
        while (child := self.content.get_first_child()) is not None:
            self.content.remove(child)

    def render(self) -> None:
        if self._closing:
            return
        self.clear_content()
        builder = {
            "network": self.build_network,
            "bluetooth": self.build_bluetooth,
            "battery": self.build_battery,
            "audio": self.build_audio,
            "power": self.build_power,
        }[self.page]
        try:
            builder()
        except Exception as err:  # keep the card usable on any error
            self.content.append(text_label(f"Could not read this page: {err}", "quick-sub"))

    # ----------------------------------------------------------- helpers

    def spawn(self, cmd: list[str]) -> None:
        pv.spawn(cmd)

    def bg(self, cmd: list[str], after=None, timeout: int = 20) -> None:
        def work():
            res = pv.run(cmd, timeout=timeout)

            def done():
                if after is not None:
                    after(res)
                else:
                    self.render()
                return False

            GLib.idle_add(done)

        threading.Thread(target=work, daemon=True).start()

    def section(self, title: str) -> None:
        self.content.append(text_label(title.upper(), "quick-section"))

    def toggle_row(self, title: str, subtitle: str, active: bool, icon_name: str, on_change) -> None:
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        row.add_css_class("quick-card-row")
        row.append(icon_widget(icon_name, 20))
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        texts.set_hexpand(True)
        texts.append(text_label(title, "quick-row-title"))
        if subtitle:
            texts.append(text_label(subtitle, "quick-row-sub"))
        row.append(texts)
        switch = Gtk.Switch()
        switch.set_active(active)
        switch.set_valign(Gtk.Align.CENTER)
        switch.connect("notify::active", lambda sw, _p: on_change(bool(sw.get_active())))
        row.append(switch)
        self.content.append(row)

    def list_row(self, title: str, subtitle: str, active: bool, button_text: str, on_click, icon_name: str = "", parent=None) -> None:
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        row.add_css_class("quick-row")
        if active:
            row.add_css_class("active")
        if icon_name:
            row.append(icon_widget(icon_name, 17))
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        texts.set_hexpand(True)
        name = text_label(title, "quick-row-title")
        name.set_ellipsize(Pango.EllipsizeMode.END)
        texts.append(name)
        if subtitle:
            texts.append(text_label(subtitle, "quick-row-sub"))
        row.append(texts)
        if button_text:
            btn = Gtk.Button(label=button_text)
            btn.add_css_class("quick-btn")
            btn.set_valign(Gtk.Align.CENTER)
            btn.connect("clicked", lambda *_: on_click())
            row.append(btn)
        target = parent if parent is not None else self.content
        target.append(row)

    def footer_button(self, text: str, on_click, icon_name: str = "") -> None:
        btn = Gtk.Button(label=text)
        btn.add_css_class("quick-foot-btn")
        if icon_name:
            btn.set_icon_name(icon_name)
        btn.connect("clicked", lambda *_: on_click())
        self.content.append(btn)

    # ------------------------------------------------------------- network

    def build_network(self) -> None:
        radio = pv.run(["nmcli", "radio", "wifi"], timeout=4)
        if radio is None or radio.returncode != 0:
            self.content.append(text_label("NetworkManager is not available.", "quick-sub"))
            self.footer_button("Open network settings", lambda: self.spawn(["nm-connection-editor"]))
            return
        wifi_on = radio.stdout.strip().lower().startswith("enabled")

        dev_res = pv.run(["nmcli", "-t", "-f", "DEVICE,TYPE,STATE,CONNECTION", "device", "status"], timeout=5)
        dev, connected = "", ""
        if dev_res is not None:
            for line in dev_res.stdout.splitlines():
                parts = nm_split(line)
                if len(parts) >= 4 and parts[1] == "wifi":
                    dev = parts[0]
                    if parts[2] == "connected":
                        connected = parts[3]
                    break

        self.toggle_row(
            "Wi-Fi",
            "Connected to " + connected if wifi_on and connected else ("On" if wifi_on else "Off"),
            wifi_on,
            "network-wireless-symbolic",
            lambda on: self.bg(["nmcli", "radio", "wifi", "on" if on else "off"], timeout=8),
        )

        networks: list[tuple[str, int, str, bool]] = []
        seen: dict[str, int] = {}
        listing = pv.run(["nmcli", "-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "device", "wifi", "list"], timeout=8)
        if listing is not None:
            for line in listing.stdout.splitlines():
                parts = nm_split(line)
                if len(parts) < 4:
                    continue
                in_use, ssid, signal, security = parts[0].strip() == "*", parts[1], parts[2], parts[3]
                if not ssid:
                    continue
                try:
                    sig = int(signal)
                except ValueError:
                    sig = 0
                if ssid in seen:
                    if sig > seen[ssid]:
                        networks = [n for n in networks if n[0] != ssid]
                    else:
                        continue
                seen[ssid] = sig
                networks.append((ssid, sig, security, in_use))
        networks.sort(key=lambda n: (not n[3], -n[1]))

        self.section("Nearby networks")
        if not networks:
            self.content.append(text_label("No networks found. Click ↻ to scan again.", "quick-sub"))
        # Wrap the list in a scroll window so long lists fit on screen.
        net_scroll = Gtk.ScrolledWindow()
        net_scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        net_scroll.set_max_content_height(260)
        net_scroll.set_propagate_natural_height(True)
        net_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        net_scroll.set_child(net_box)
        self.content.append(net_scroll)
        for ssid, sig, security, in_use in networks[:12]:
            secured = security not in ("", "--", None)

            def click(ssid=ssid, secured=secured, in_use=in_use, dev=dev):
                if in_use:
                    if dev:
                        self.bg(["nmcli", "device", "disconnect", dev], timeout=12)
                elif secured:
                    self._pending = (ssid, dev, True)
                    self.render()
                else:
                    self.connect_wifi(ssid, "", dev)

            sub = f"{sig}%  ·  {security}" if secured else f"{sig}%  ·  open"
            self.list_row(
                ssid,
                sub,
                in_use,
                "Disconnect" if in_use else "Connect",
                click,
                "network-wireless-signal-excellent-symbolic" if sig >= 70 else "network-wireless-signal-ok-symbolic",
                parent=net_box,
            )

        # If a password entry is pending, show it below the list.
        if self._pending is not None and wifi_on:
            ssid, dev, _secured = self._pending
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            box.add_css_class("quick-card")
            box.append(text_label(f"Password for {ssid}", "quick-row-title"))
            entry = Gtk.PasswordEntry()
            entry.set_show_peek_icon(True)
            entry.add_css_class("quick-entry")
            entry.connect("activate", lambda *_: self.confirm_wifi())
            self._password_entry = entry
            box.append(entry)
            buttons = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            cancel = Gtk.Button(label="Cancel")
            cancel.add_css_class("quick-btn")
            cancel.connect("clicked", lambda *_: self.cancel_wifi())
            buttons.append(cancel)
            ok_btn = Gtk.Button(label="Connect")
            ok_btn.add_css_class("quick-btn")
            ok_btn.add_css_class("primary")
            ok_btn.connect("clicked", lambda *_: self.confirm_wifi())
            ok_btn.set_hexpand(True)
            buttons.append(ok_btn)
            box.append(buttons)
            self.content.append(box)
            entry.grab_focus()
        elif self._pending is not None and not wifi_on:
            # Show a brief message that we can't get password without wifi on,
            # but keep the pending state so the user can turn wifi on later.
            self.content.append(text_label("Turn on Wi-Fi to enter password.", "quick-sub"))
        else:
            self._password_entry = None

        self.footer_button("Network settings", lambda: self.spawn(["nm-connection-editor"]), "preferences-system-network-symbolic")

    def confirm_wifi(self) -> None:
        if self._pending is None:
            return
        ssid, dev, _ = self._pending
        password = self._password_entry.get_text() if self._password_entry is not None else ""
        self._pending = None
        self._password_entry = None
        self.connect_wifi(ssid, password, dev)

    def cancel_wifi(self) -> None:
        self._pending = None
        self._password_entry = None
        self.render()

    def connect_wifi(self, ssid: str, password: str, dev: str) -> None:
        cmd = ["nmcli", "device", "wifi", "connect", ssid]
        if password:
            cmd += ["password", password]
        if dev:
            cmd += ["ifname", dev]

        def done(res):
            if res is None or res.returncode != 0:
                msg = (res.stderr or res.stdout).strip() if res is not None else "nmcli was not found"
                pv.notify("pixaven Wi-Fi", msg.splitlines()[-1] if msg else "Could not connect")
            else:
                pv.notify("pixaven Wi-Fi", f"Connected to {ssid}")
            self.render()

        self.clear_content()
        self.content.append(text_label(f"Connecting to {ssid}…", "quick-sub"))
        self.bg(cmd, after=done, timeout=25)

    # ----------------------------------------------------------- bluetooth

    def build_bluetooth(self) -> None:
        info = pv.run(["bluetoothctl", "show"], timeout=5)
        if info is None or info.returncode != 0:
            self.content.append(text_label("Bluetooth is not available.", "quick-sub"))
            self.footer_button("Bluetooth settings", lambda: self.open_bluetooth_settings(), "preferences-system-bluetooth-symbolic")
            return
        powered = re.search(r"Powered:\s*yes", info.stdout) is not None

        def toggle(on: bool):
            self.bg(["bluetoothctl", "power", "on" if on else "off"], timeout=6)

        self.toggle_row("Bluetooth", "On" if powered else "Off", powered, "bluetooth-active-symbolic", toggle)
        if not powered:
            self.content.append(text_label("Turn on Bluetooth to see devices.", "quick-sub"))
            self.footer_button("Bluetooth settings", self.open_bluetooth_settings, "preferences-system-bluetooth-symbolic")
            return

        devs = pv.run(["bluetoothctl", "devices"], timeout=5)
        devices: list[tuple[str, str]] = []
        if devs is not None:
            for line in devs.stdout.splitlines():
                parts = line.split(" ", 2)
                if len(parts) == 3 and parts[0] == "Device":
                    devices.append((parts[1], parts[2]))

        rows = []
        for mac, name in devices[:10]:
            detail = pv.run(["bluetoothctl", "info", mac], timeout=4)
            connected = paired = False
            if detail is not None:
                connected = re.search(r"Connected:\s*yes", detail.stdout) is not None
                paired = re.search(r"Paired:\s*yes", detail.stdout) is not None
            if paired or connected:
                rows.append((mac, name, connected))
        rows.sort(key=lambda r: not r[2])

        self.section("Devices")
        if not rows:
            self.content.append(text_label("No paired devices yet. Click Scan, then pair in Bluetooth settings.", "quick-sub"))
        for mac, name, connected in rows:
            if connected:
                action, label = ["bluetoothctl", "disconnect", mac], "Disconnect"
            else:
                action, label = ["bluetoothctl", "connect", mac], "Connect"

            def click(action=action, name=name):
                def done(res):
                    ok = res is not None and res.returncode == 0
                    pv.notify("pixaven Bluetooth", f"{name}: {'done' if ok else 'failed'}")
                    self.render()

                self.bg(action, after=done, timeout=15)

            self.list_row(name, mac, connected, label, click, "bluetooth-symbolic")

        buttons = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        scan = Gtk.Button(label="Scan for devices")
        scan.add_css_class("quick-foot-btn")
        scan.set_hexpand(True)
        scan.connect("clicked", lambda *_: self.scan_bluetooth(scan))
        buttons.append(scan)
        self.content.append(buttons)
        self.footer_button("Bluetooth settings", self.open_bluetooth_settings, "preferences-system-bluetooth-symbolic")

    def scan_bluetooth(self, button: Gtk.Button) -> None:
        button.set_label("Scanning…")
        button.set_sensitive(False)
        self.bg(["bluetoothctl", "--timeout", "8", "scan", "on"], timeout=12)

    def open_bluetooth_settings(self) -> None:
        import shutil

        if shutil.which("blueman-manager"):
            self.spawn(["blueman-manager"])
        elif shutil.which("gnome-control-center"):
            self.spawn(["gnome-control-center", "bluetooth"])
        else:
            pv.notify("pixaven Bluetooth", "Install blueman to manage pairing.")

    # ------------------------------------------------------------- battery

    def build_battery(self) -> None:
        bat_dir = None
        # sysfs gives the battery values on most laptops
        try:
            for entry in sorted(Path("/sys/class/power_supply").glob("BAT*")):
                bat_dir = entry
                break
        except OSError:
            bat_dir = None

        def read(name: str, default: str = "") -> str:
            if bat_dir is None:
                return default
            try:
                return (bat_dir / name).read_text().strip()
            except OSError:
                return default

        cap = read("capacity", "0")
        try:
            cap_num = float(cap or 0)
        except ValueError:
            cap_num = 0.0
        status = read("status", "Unknown")
        now = read("power_now")
        if not now:
            cur, volt = read("current_now"), read("voltage_now")
            if cur and volt:
                try:
                    now = str(int(cur) * int(volt))
                except ValueError:
                    now = ""
        watts = ""
        if now:
            try:
                raw = abs(int(now))
                # power_now is usually in micro-watts; fall back to milli or nano
                # watts when the value is clearly in another unit.
                if raw >= 1_000_000_000:
                    watts = f"{raw / 1_000_000_000:.2f} W"
                elif raw >= 1_000_000:
                    watts = f"{raw / 1_000_000:.2f} W"
                elif raw >= 1_000:
                    watts = f"{raw / 1_000:.2f} W"
                else:
                    watts = f"{raw:.2f} W"
            except ValueError:
                watts = ""

        big = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        big.add_css_class("quick-card-row")
        big.append(icon_widget("battery-good-symbolic" if cap_num > 30 else "battery-low-symbolic", 28))
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        texts.set_hexpand(True)
        texts.append(text_label(f"{cap}%", "quick-big"))
        texts.append(text_label(status, "quick-row-sub"))
        big.append(texts)
        self.content.append(big)

        bar = Gtk.ProgressBar()
        bar.set_fraction(max(0.0, min(1.0, cap_num / 100.0)))
        bar.add_css_class("quick-battery-bar")
        self.content.append(bar)

        self.section("Details")
        if watts:
            self.info_row("Power draw", watts)
        # expected time from sysfs (some laptops do not report it)
        secs = read("time_to_empty_now" if status.lower() == "discharging" else "time_to_full_now")
        if secs and secs.isdigit() and int(secs) > 0:
            mins = int(secs) // 60
            self.info_row("Time left" if status.lower() == "discharging" else "Time to full", f"{mins // 60}h {mins % 60}m")
        full, design = read("energy_full"), read("energy_full_design")
        if full and design and design.isdigit() and int(design) > 0:
            self.info_row("Battery health", f"{int(int(full) / int(design) * 100)}%")
        if now and now.isdigit():
            raw = abs(int(now))
            if raw >= 1_000_000_000:
                self.info_row("Charge power", f"{raw / 1_000_000_000:.2f} W")
            elif raw >= 1_000_000:
                self.info_row("Charge power", f"{raw / 1_000_000:.2f} W")
            elif raw >= 1_000:
                self.info_row("Charge power", f"{raw / 1_000:.2f} W")
            else:
                self.info_row("Charge power", f"{raw:.2f} W")

        prof = pv.run(["powerprofilesctl", "get"], timeout=4)
        if prof is not None and prof.returncode == 0:
            current = prof.stdout.strip()
            self.section("Power mode")
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            row.add_css_class("quick-profiles")
            for name in ("power-saver", "balanced", "performance"):
                btn = Gtk.Button(label=name.replace("-", " ").title())
                btn.add_css_class("quick-btn")
                if name == current:
                    btn.add_css_class("primary")
                btn.set_hexpand(True)
                btn.connect("clicked", lambda _b, n=name: self.bg(["powerprofilesctl", "set", n], timeout=6))
                row.append(btn)
            self.content.append(row)

        self.footer_button("Power settings", lambda: self.spawn([str(pv.SCRIPTS / "settings.sh")]), "preferences-system-symbolic")

    def info_row(self, key: str, value: str) -> None:
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        row.add_css_class("quick-info")
        k = text_label(key, "quick-row-sub")
        k.set_hexpand(True)
        row.append(k)
        row.append(text_label(value, "quick-row-title", 1.0))
        self.content.append(row)

    # --------------------------------------------------------------- audio

    def build_audio(self) -> None:
        res = pv.run(["wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@"], timeout=4)
        volume, muted, available = 0.5, False, res is not None and res.returncode == 0
        if available:
            m = re.search(r"Volume:\s*([0-9.]+)", res.stdout)
            if m:
                volume = max(0.0, min(1.5, float(m.group(1))))
            muted = "MUTED" in res.stdout

        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        row.add_css_class("quick-card-row")
        row.append(icon_widget("audio-volume-muted-symbolic" if muted else "audio-volume-high-symbolic", 20))
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        texts.set_hexpand(True)
        texts.append(text_label("Output volume", "quick-row-title"))
        texts.append(text_label("Muted" if muted else "PipeWire / WirePlumber", "quick-row-sub"))
        row.append(texts)
        mute_btn = Gtk.Button(label="Unmute" if muted else "Mute")
        mute_btn.add_css_class("quick-btn")
        mute_btn.connect("clicked", lambda *_: self.bg(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "toggle"], timeout=4))
        row.append(mute_btn)
        self.content.append(row)

        scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        scale.set_value(round(volume * 100))
        scale.set_draw_value(True)
        scale.add_css_class("quick-slider")
        self._audio_updating = True

        def on_change(slider):
            if self._audio_updating:
                return
            val = int(slider.get_value())
            pv.run(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", f"{val}%"], timeout=4)

        scale.connect("value-changed", on_change)
        self._audio_updating = False
        self.content.append(scale)

        status = pv.run(["wpctl", "status"], timeout=4)
        sinks: list[tuple[str, str, bool]] = []
        if status is not None:
            in_sinks = False
            for line in status.stdout.splitlines():
                if line.strip().startswith("Sinks:"):
                    in_sinks = True
                    continue
                if in_sinks and line.strip().endswith(":") and not re.search(r"\d+\.", line):
                    in_sinks = False
                    continue
                if not in_sinks:
                    continue
                m = re.search(r"([* ])\s+(\d+)\.\s+(.*)", line)
                if m:
                    sinks.append((m.group(2), m.group(3).strip(), m.group(1) == "*"))
            if in_sinks:
                pass

        if sinks:
            self.section("Output devices")
            for sid, name, is_default in sinks[:6]:
                self.list_row(
                    name,
                    "Default output" if is_default else f"ID {sid}",
                    is_default,
                    "" if is_default else "Use",
                    lambda i=sid: self.bg(["wpctl", "set-default", i], timeout=4),
                    "audio-speakers-symbolic",
                )

        self.footer_button("Sound settings", lambda: self.spawn(["pavucontrol"]), "audio-card-symbolic")

    # --------------------------------------------------------------- power

    def build_power(self) -> None:
        tiles = [
            ("lock", "Lock", "system-lock-screen-symbolic"),
            ("logout", "Log out", "system-log-out-symbolic"),
            ("suspend", "Suspend", "system-suspend-symbolic"),
            ("reboot", "Reboot", "system-reboot-symbolic"),
            ("shutdown", "Shut down", "system-shutdown-symbolic"),
            ("settings", "Settings", "preferences-system-symbolic"),
        ]
        grid = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True, row_homogeneous=True)
        grid.add_css_class("quick-power-grid")
        for i, (action, label, icon_name) in enumerate(tiles):
            btn = Gtk.Button()
            btn.add_css_class("quick-tile")
            if action in ("reboot", "shutdown", "logout", "suspend"):
                btn.add_css_class("warn")
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            box.set_halign(Gtk.Align.CENTER)
            box.append(icon_widget(icon_name, 22))
            title_label = text_label(label, "quick-tile-label", 0.5)
            box.append(title_label)
            btn.set_child(box)
            btn.connect("clicked", self.on_power_clicked, action, title_label, label)
            grid.attach(btn, i % 3, i // 3, 1, 1)
        self.content.append(grid)

    def on_power_clicked(self, _btn, action: str, label_widget: Gtk.Label, label: str) -> None:
        if action == "settings":
            self.spawn([str(pv.SCRIPTS / "settings.sh")])
            self.quit_app()
            return
        if action == "lock":
            self.spawn(["loginctl", "lock-session"])
            self.quit_app()
            return
        if action in ("reboot", "shutdown", "suspend", "logout"):
            if label_widget.get_label() != "Confirm?":
                label_widget.set_label("Confirm?")
                if action in self._confirm:
                    GLib.source_remove(self._confirm[action])
                self._confirm[action] = GLib.timeout_add_seconds(3, lambda: self.reset_confirm(action, label_widget, label))
                return
            if action in self._confirm:
                GLib.source_remove(self._confirm.pop(action))
        if action == "logout":
            pv.run(["hyprctl", "dispatch", "hl.dsp.exit()"], timeout=5)
        elif action == "suspend":
            self.spawn(["systemctl", "suspend"])
        elif action == "reboot":
            self.spawn(["systemctl", "reboot"])
        elif action == "shutdown":
            self.spawn(["systemctl", "poweroff"])
        self.quit_app()

    def reset_confirm(self, action: str, label_widget: Gtk.Label, label: str) -> bool:
        self._confirm.pop(action, None)
        label_widget.set_label(label)
        return False

    # -------------------------------------------------------------- closing

    def on_key(self, _controller, keyval, _keycode, _state) -> bool:
        if Gdk.keyval_name(keyval) == "Escape":
            self.quit_app()
            return True
        return False

    def quit_app(self) -> None:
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


class QuickApp(Gtk.Application):
    def __init__(self, page: str) -> None:
        super().__init__(application_id="land.pixaven.Quick", flags=Gio.ApplicationFlags.NON_UNIQUE)
        self.page = page

    def do_activate(self) -> None:
        load_css()
        win = QuickWindow(self, self.page)
        win.present()


def main() -> int:
    page = sys.argv[1] if len(sys.argv) > 1 else "power"
    return QuickApp(page).run([sys.argv[0]])


if __name__ == "__main__":
    raise SystemExit(main())
