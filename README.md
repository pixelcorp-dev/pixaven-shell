![PIXAVEN — Pixelated Heaven banner](logos/pixaven-banner.png)

# Pixelated Heaven · pixaven shell

A calm, **frosted-glass Hyprland desktop** for normal people. Built for
**Hyprland 0.57+** with the **Lua config** and packaged as a Stow dotfiles repo.
It is made for Arch Linux, CachyOS and other Arch-based systems, and it is
designed so that a Windows user who just moved to Linux can install it with
**one command** and start working.

No neon. No cyberpunk. One accent color, soft rounded cards, real icons,
a dock that behaves like a taskbar, a Settings app with search, and a login
screen that works right after install.

![Desktop preview](docs/preview-desktop.png)

![Launcher preview](docs/preview-launcher.png)

![Lock screen preview](docs/preview-lock.png)

---

## Quick install (Arch, CachyOS, EndeavourOS, Manjaro, Garuda)

```bash
git clone <this repo> ~/dotfiles
cd ~/dotfiles
bash install.sh
```

> **Using fish?** CachyOS and many Arch users use fish. fish cannot run this
> installer. Type **`bash install.sh`** (the installer also stops and tells you
> this if it sees fish as the parent shell).

The installer asks for your password once (sudo), then it:

1. removes packages that would conflict (for example `hyprland-git`, `rofi-wayland`),
2. installs every package it needs from the official Arch/CachyOS repos:
   Hyprland, Waybar, SwayNC, nwg-dock-hyprland, kitty, rofi, SDDM, Python GTK 4
   + layer shell, PipeWire, NetworkManager, fonts, icons, Firefox, Thunar,
   starship, fastfetch, nodejs, stow,
3. sets up an AUR helper (`paru`, or `yay`) if an AUR package is ever needed,
4. enables **SDDM** (and disables other display managers), audio and network,
5. installs the **pixaven SDDM login theme** and makes it the login screen,
6. builds the theme colors (the default wallpaper is a bundled real photo),
7. installs the **Inter** font (UI) next to JetBrainsMono Nerd Font (icons),
8. links the dotfiles into `~/.config` with Stow, one package per folder (old
   configs move to `~/.config/.pixaven-backup-<date>`),
9. adds the **starship** prompt to bash and fish,
10. asks you to **reboot**.

After the reboot you land on the SDDM login screen, log in, and Hyprland
starts with the full desktop. No terminal setup is needed.

Options: `bash install.sh --no-reboot`, `bash install.sh --skip-packages`,
`bash install.sh --dry-run`.

### Update an installed system

```bash
cd ~/dotfiles
bash update.sh
```

`update.sh` gets the newest files (if the folder is a git clone), checks that
all required packages are installed, and overwrites the installed config with
the new repo files. It also rebuilds the theme and reloads the running
desktop. Files from outside pixaven are moved to a backup as before.

If a package is missing, the update stops and tells you which one. Run
`bash install.sh` first, then `bash update.sh`.

Options: `bash update.sh --no-pull` (use the local repo files, skip git),
`bash update.sh --dry-run`. Do not run it in fish: type `bash update.sh`.

---

## What you get

| Piece | What it does |
| --- | --- |
| **Hyprland 0.57+ (Lua)** | `hypr/hyprland.lua` + small modules in `hypr/modules/` |
| **pixaven launcher** | `SUPER + SPACE`. Left sidebar (OS logo + name, user, host, theme, clock, date, uptime, palette), search bar above **one** app column, **real app icons**, **right-click an app to pin it on the dock**. Press the key again, press Esc or click another window to close it |
| **Dock** | nwg-dock-hyprland, frosted glass, **nine-dot app drawer button** on the left, pinned and running apps, right-click menu (pin/unpin, new window, close, float, fullscreen) |
| **pixaven Settings** | `SUPER + I` or the **Settings** entry in the app menu. Search bar + categories, everything applies immediately |
| **Top bar** | Waybar with glass islands: workspaces, window title, clock, CPU, RAM, Wi-Fi, Bluetooth, volume, battery, **three window dots (minimize, maximize, close)**, power. Click Wi-Fi, Bluetooth, volume, battery or power to open a **drop-down quick settings card** under the bar (Noctalia-style): connect Wi-Fi networks, pair/connect Bluetooth devices, battery details and power modes, volume slider and output devices, power menu |
| **Notifications** | SwayNC, frosted cards; `swaync-client -t` opens the control center |
| **Terminal** | kitty with frosted blur, rounded cursor with a short trail, ligatures, Nerd Font glyphs, **starship** prompt (fish and bash) |
| **Lock / idle** | hyprlock (frosted glass, big clock) and hypridle (dim, screen off, lock, suspend) |
| **Login screen** | SDDM with the pixaven QML theme: real photo wallpaper, clock, editable username, password box, session picker (Hyprland preselected) |
| **Files / screenshots** | Thunar with archive support, `grim` + `slurp` screenshots to `~/Pictures/Screenshots` with a toast |
| **Logo + banner** | Pixel-art mark (terminal window, moon, stars, hills) drawn from one pixel grid: `logos/pixaven-logo.svg/.png`, `logos/pixaven-banner.svg/.png`. It is the launcher sidebar logo, the preview brand mark, the SDDM card banner, and the **fastfetch logo**. The dock app drawer uses the nine-dot icon `logos/app-drawer.svg` (installed as `pixaven-apps`) |
| **Live preview** | `node preview/server.mjs` → a browser render of the desktop, launcher and lock screen that reloads when you edit the theme |

---

## Keybinds (defaults)

| Keys | Action |
| --- | --- |
| `SUPER + Return` | Terminal (kitty) |
| `SUPER + Shift + Return` | Floating terminal |
| `SUPER + Space` | pixaven launcher (press again to close) |
| `SUPER + I` | pixaven Settings |
| `SUPER + W` | Open the wallpaper switcher (pick or upload a wallpaper) |
| `SUPER + E` | File manager |
| `SUPER + Q` | Close window |
| `SUPER + H` / `SUPER + Shift + H` | Minimize the window to the dock / restore it |
| `SUPER + M` | Maximize / restore (Windows style) |
| `SUPER + F` | Fullscreen |
| `SUPER + V` | Float / tile |
| `SUPER + C` | Center a floating window |
| `SUPER + 1..5` | Workspace 1..5 (`+ Shift` moves the window there) |
| `SUPER + arrows` | Focus (`+ Shift` move, `+ Ctrl` resize, `+ Alt` swap) |
| `SUPER + Tab` | Previous workspace |
| `SUPER + grave` | Scratchpad workspace |
| `SUPER + Shift + D` | Show / hide the dock |
| `SUPER + L` | Lock the screen |
| `SUPER + Shift + E` | Power menu (same card as the bar power button) |
| `SUPER + Shift + S` / `Print` | Screenshot region / full screen |
| `SUPER + Shift + R` | Reload Hyprland config |
| Media keys | Volume, mic mute, brightness, play / next / previous |

Change keys in `hypr/modules/keybinds.lua`, or use **Settings → Keybinds**
(click *Change* and press the new keys). Settings binds are saved in
`~/.config/hypr/modules/user.lua` and win over the defaults.

---

## The launcher: icons, search, sidebar, pinning

- **One list** of apps. The old two-column grid is gone.
- **Search bar on top** of the list; type to filter (name, comment, keywords, command).
- **Real app icons** come from your icon theme (Papirus is installed) through the
  `.desktop` files. A `.desktop` file can also use an absolute path as `Icon=`.
- **Left sidebar**: OS logo (`archlinux-logo` or a clean glyph), OS name, shell,
  user, host, theme, clock, date, uptime and the palette colors.
- **Right-click an app**: *Open* or *Pin to dock* / *Unpin from dock*.
  Pins go to `~/.cache/nwg-dock-pinned`, the file the dock reads; the dock
  restarts by itself. You can also right-click a dock icon to pin/unpin.
- Keyboard: type, `↑`/`↓` move, `Enter` open, `Esc` close.
- `SUPER + Space` again, `Esc`, or clicking another window closes the launcher.

If Python GTK 4 is missing, `launcher.sh` falls back to a rofi theme with the
same sidebar layout (`rofi/launcher.rasi.tpl`, live values from
`hypr/scripts/launcher.sh`). Rofi cannot do right-click pinning; install the
packages from `install.sh` to get the real launcher.

---

## Settings (`SUPER + I`)

A normal, searchable settings window. Categories on the left, search bar on top,
changes apply instantly and are saved for the next login.

- **System** (live dashboard, refreshed every 2 s): CPU model, load and
  temperature; GPU model, load, temperature and VRAM; RAM and swap; disk
  usage; battery level, charging state and power draw; uptime, kernel, host
  and Hyprland version. Quick buttons: lock screen, power menu, launcher.
- **Appearance**: accent color (6 presets), every palette color as a custom
  hex value, gaps, corner radius, border width, active/inactive opacity,
  animations on/off, full blur controls (enabled, style, size, passes,
  vibrancy, noise, contrast, brightness, popups), shadow controls (enabled,
  size, offset, opacity), reload wallpaper.
- **Top bar**: height, opacity, corner radius, margin from the screen edge,
  spacing, text size, border width, show/hide and restart Waybar.
- **Dock**: auto-hide, icon size, opacity, corner radius, bottom margin,
  pinned apps list with unpin buttons, show/hide, test launcher, restart dock.
- **Launcher & notifications**: launcher width, height, sidebar width,
  opacity and corner radius; notification width, opacity and corner radius.
- **Terminal**: font size, opacity, blur and padding for kitty, reload
  terminals.
- **Display**: for each monitor: on/off, resolution + refresh rate, scale
  (auto, 100–200%), rotation, X/Y position, reset one monitor, auto layout.
  This replaces HyprMod-style tools.
- **Input**: keyboard layout, variant, options, numlock at login, repeat rate,
  repeat delay, mouse speed, mouse acceleration (adaptive/flat), follow-mouse
  mode, scroll speed, touchpad natural scroll, tap-to-click, tap-and-drag,
  scroll method, ignore while typing, left-handed mouse.
- **Windows**: tiling layout (dwindle / master), preserve split, smart split,
  master new-window position, focus new windows, dim inactive windows and dim
  strength.
- **Keybinds**: change or reset the keys for 22 common actions (press the new
  combo in a small capture dialog).
- **About**: OS, Hyprland version, theme, dotfiles path, reload Hyprland,
  restart Waybar, recompile theme, reset all overrides.

Settings writes `~/.config/hypr/modules/user.lua` (loaded last by
`hyprland.lua`), `~/.config/pixaven/settings.json`, `keybinds.json` and
`dock.env`. Theme changes (colors, blur, shadows, bar, dock, launcher,
notifications, terminal) edit `theme/theme.json` and run `node theme/apply.mjs`,
then reload Hyprland, Waybar, the dock, SwayNC and kitty. Runtime commands use
the Hyprland 0.57 Lua form (`hyprctl eval` / `hyprctl dispatch 'hl.dsp...'`);
the old `hyprctl keyword` does not work with Lua configs.

---

## Minimize, maximize, close (like Windows)

Three colored dots on the right side of the top bar control the active
window: **yellow** minimizes, **green** maximizes or restores, and **red**
closes it. They call `hypr/scripts/window.sh`, so they work for every app,
including tiled windows without a title bar.

Hyprland has no built-in minimize. pixaven uses the official Hyprland wiki
pattern: the window is tagged and moved to a hidden special workspace
(`special:minimized`); the dock keeps the app icon, and `SUPER + Shift + H`
brings the window back (`hypr/scripts/window.sh`). `SUPER + M` toggles
**maximized** (not fullscreen) and `SUPER + F` is real fullscreen.

GTK apps (Thunar, Firefox, GNOME apps) draw their own title-bar buttons
(minimize, maximize, close) and they work with these actions.

---

## Terminal: kitty with frosted blur and fluid motion

`kitty/kitty.conf` includes `kitty/theme.conf` (generated):

- `background_opacity 0.86` + `background_blur 28` (plus `dynamic_background_opacity`),
- block cursor that blinks, with a short smooth trail (`cursor_trail 3`,
  `cursor_trail_decay 0.1 0.4`),
- JetBrainsMono Nerd Font with ligatures, rounded powerline tabs,
- copy/paste, new tab, font size shortcuts, remote-control socket for
  "open in kitty" from file managers,
- starship prompt from `starship/starship.toml` (fish and bash).

Change font size, padding, opacity and blur in `theme/theme.json` → `terminal`
and run `node theme/apply.mjs`.

---

## The theme system

`theme/theme.json` is the single source of truth (color mode, palette, gaps,
rounding and corner curve, blur, bar, dock, terminal, launcher sizes, font).
Dark mode is the default. Settings > Appearance > Mode switches the whole
palette and the GTK apps between dark and light. Run:

```bash
node theme/apply.mjs      # compile colors + sizes into every app's files
```

The default wallpaper is a bundled real photograph (CC0): sunrise over Aoraki /
Mount Cook, New Zealand, by Daderot on Wikimedia Commons. See
`hypr/wallpapers/CREDITS.md`. The wallpaper is not generated from the palette.

Generated files (do not edit by hand): `hypr/modules/palette.lua`,
`hypr/hyprlock.conf`, `waybar/colors.css`, `waybar/style.css`,
`waybar/config.jsonc`, `swaync/colors.css`, `swaync/style.css`,
`swaync/config.json`, `nwg-dock-hyprland/colors.css`,
`nwg-dock-hyprland/style.css`, `kitty/theme.conf`, `rofi/colors.rasi`,
`pixaven/theme.css`, `sddm/theme/theme.conf`. Edit the matching `.tpl` files.

## Live preview (browser)

Hyprland cannot run inside this cloud workspace, so the repo includes a
dependency-free preview server:

```bash
node preview/server.mjs        # http://localhost:3000
```

It reads `theme/theme.json`, `waybar/config.jsonc` and
`hypr/wallpapers/pixaven.jpg`, renders the desktop (Waybar, desktop windows,
dock, toasts), the launcher (sidebar + sidebar facts + toolbar, real app icons
from Simple Icons in `preview/public/icons.js`, context menu demo) and the lock
screen in a 1280x720 stage, and reloads by itself when you edit the theme or
any config (SSE `/events`, plus polling).

---

## Repo layout

```
hypr/                 Hyprland 0.57 Lua config + scripts
  hyprland.lua        entry point (requires modules/*)
  modules/            palette (generated), env, monitors, look, keybinds, rules, autostart, user
  scripts/            launcher.sh, quick.sh, settings.sh, dock.sh, window.sh, screenshot.sh, powermenu.sh, polkit.sh
  hyprlock.conf.tpl   template -> hyprlock.conf
  hypridle.conf, hyprpaper.conf, wallpapers/pixaven.jpg (+ CREDITS.md)
waybar/               config.jsonc, style.css, colors.css (generated)
swaync/               config.json, style.css, colors.css (generated)
nwg-dock-hyprland/    style.css, colors.css (generated)   [Stow package for ~/.config/nwg-dock-hyprland]
pixaven/              lib.py, launcher.py, settings.py, theme.css.tpl/.css   [~/.config/pixaven]
kitty/                kitty.conf, theme.conf (generated)
rofi/                 config.rasi, theme.rasi, launcher.rasi.tpl, colors.rasi (generated)
sddm/theme/           Main.qml, theme.conf(.tpl), metadata.desktop, background.jpg, banner.svg
starship/             starship.toml        [~/.config/starship.toml]
fish/                 config.fish          [~/.config/fish/config.fish]
gtk-3.0/ gtk-4.0/     settings.ini (dark mode default for GTK apps)
fastfetch/            config.jsonc (pixaven ASCII logo + info modules) [~/.config/fastfetch/config.jsonc]
logos/                pixaven-logo.svg/.png, pixaven-banner.svg/.png, pixaven-mono.svg
applications/         pixaven-settings.desktop, pixaven-launcher.desktop
fonts/                Inter (OFL)
theme/                theme.json, apply.mjs
preview/              server.mjs + public/ (live preview, not stowed)
install.sh            one-command installer
update.sh             apply new changes to an installed system
```

`bash update.sh` needs the repo for the same reason: it re-links the files,
rebuilds the theme and refreshes the SDDM login theme.

Stow packages: `hypr waybar kitty rofi swaync nwg-dock-hyprland pixaven
starship fish fastfetch gtk-3.0 gtk-4.0`. Each package is stowed into its own folder under
`~/.config` (`starship.toml` goes directly into `~/.config`).

## Logo, banner and fastfetch

`theme/logo.mjs` draws the logo once on a 46×29 pixel grid and exports:

- `logos/pixaven-logo.svg` (colored from `theme/theme.json`) and `.png`,
- `logos/pixaven-banner.svg/.png` (logo + **PIXAVEN — PIXELATED HEAVEN** wordmark),
- `logos/pixaven-mono.svg` (`currentColor` version for CSS),
- the half-block ASCII art used by `fastfetch/config.jsonc` (`ff` or
  `fastfetch`; fish runs it once on a login shell).

`node theme/apply.mjs` regenerates the colored SVGs (also `pixaven/logo.svg`,
`pixaven/banner.svg`, `preview/public/logo.svg`, `sddm/theme/banner.svg`).
`bash install.sh` puts the logo in `~/.local/share/icons/hicolor/scalable/apps/pixaven.svg`
(app menu) and `logos/app-drawer.svg` as `pixaven-apps.svg` (nine-dot dock button).
`fastfetch/config.jsonc` is generated by `node theme/apply.mjs`. The half-block art
uses one grid column per character, so it keeps the true 46×29 aspect ratio.

## Notes and limits

- Built and checked in a cloud VM without Wayland, systemd, SDDM, GTK 4 or
  Hyprland. Lua modules pass a Lua harness with a mock `hl` (132 calls), all
  bash scripts pass `bash -n`, Python files pass `py_compile`, JS passes
  `node --check`, TOML/JSON parse, the theme compiler ran, and the live preview
  was rendered in a browser with no console errors.
- Not run here: real Hyprland session, nwg-dock-hyprland, the GTK launcher and
  Settings windows, SDDM QML theme, starship prompt, `install.sh` package
  step. If something on your machine looks different, tell me and I will fix it.
- Minimize is the Hyprland special-workspace pattern (no true taskbar API).
- Rofi fallback cannot pin apps with right-click; the GTK launcher can.
- The repo folder (for example `~/dotfiles`) must stay in place: Settings uses
  it to recompile colors and reload the wallpaper.
