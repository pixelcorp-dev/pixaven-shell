#!/usr/bin/env bash
# ╔═══════════════════════════════════════════════════════════════════════╗
# ║  Pixelated Heaven · pixaven shell · installer                         ║
# ║                                                                       ║
# ║  One command installs everything for a normal, friendly Hyprland      ║
# ║  desktop on Arch Linux, CachyOS and other Arch-based systems:         ║
# ║    packages, AUR helper, fonts, theme, starship, dock, SDDM login,    ║
# ║    and the pixaven Settings app.                                      ║
# ║                                                                       ║
# ║  Run it with bash, NOT in fish:        bash install.sh                ║
# ║  Other options:                        bash install.sh --no-reboot    ║
# ║                                        bash install.sh --skip-packages
# ╚═══════════════════════════════════════════════════════════════════════╝

set -euo pipefail

# --------------------------------------------------------------------- setup
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DRY=0
SKIP_PACKAGES=0
NO_REBOOT=0
for arg in "$@"; do
    case "$arg" in
        --skip-packages) SKIP_PACKAGES=1 ;;
        --no-reboot) NO_REBOOT=1 ;;
        --dry-run) DRY=1 ;;
        -h|--help)
            sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//'
            exit 0
            ;;
        *) echo "Unknown option: $arg (try --help)" >&2; exit 2 ;;
    esac
done

c_reset=$'\033[0m'; c_b=$'\033[1m'; c_g=$'\033[32m'; c_y=$'\033[33m'; c_r=$'\033[31m'; c_c=$'\033[36m'; c_d=$'\033[2m'
say()  { printf '%s\n' "$*"; }
step() { printf '\n%s▸ %s%s\n' "$c_b$c_c" "$*" "$c_reset"; }
ok()   { printf '  %s✔%s %s\n' "$c_g" "$c_reset" "$*"; }
warn() { printf '  %s!%s %s\n' "$c_y" "$c_reset" "$*"; }
die()  { printf '\n%s✖ %s%s\n' "$c_r" "$*" "$c_reset" >&2; exit 1; }

run() {
    if [ "$DRY" = 1 ]; then
        printf '  %s[dry-run]%s %s\n' "$c_d" "$c_reset" "$*"
    else
        "$@"
    fi
}

# ------------------------------------------------------- 1. fish and user checks
# CachyOS and many Arch users use fish. fish cannot run this bash script, so
# stop with a clear message and the exact command to type.
parent_comm="$(ps -o comm= -p "${PPID:-0}" 2>/dev/null | tr -d ' ' || true)"
case "$parent_comm" in
    fish)
        say ""
        say "${c_y}You are in the fish shell.${c_reset}"
        say "This installer is written for bash. Do not run it in fish."
        say ""
        say "Type this command instead:"
        say ""
        say "    ${c_b}bash install.sh${c_reset}"
        say ""
        exit 1
        ;;
esac
if [ -n "${FISH_VERSION:-}" ]; then
    say "${c_y}fish was detected (FISH_VERSION). Run the installer with: bash install.sh${c_reset}"
    exit 1
fi

[ "$(id -u)" = "0" ] && die "Do not run this installer as root. Run it as your normal user: bash install.sh"

if [ ! -f /etc/os-release ]; then
    die "/etc/os-release not found. This installer supports Arch-based Linux only."
fi
# shellcheck disable=SC1091
. /etc/os-release
case " ${ID:-} ${ID_LIKE:-} " in
    *" arch "*|*" cachyos "*|*" endeavouros "*|*" manjaro "*|*" garuda "*|*" artix "*)
        ok "Detected ${PRETTY_NAME:-Arch Linux}"
        ;;
    *)
        die "This installer supports Arch, CachyOS and other Arch-based systems. Found: ${PRETTY_NAME:-unknown}"
        ;;
esac

if [ ! -f "$REPO/theme/theme.json" ]; then
    die "Run install.sh from inside the Pixelated Heaven repo folder."
fi

command -v pacman >/dev/null 2>&1 || die "pacman was not found."

# ------------------------------------------------------------- 2. sudo access
step "Asking for your password (needed for packages, SDDM and the login theme)"
say "  ${c_d}Your password is not shown and is not saved.${c_reset}"
if [ "$DRY" = 0 ]; then
    sudo -v || die "sudo failed. Nothing was changed."
    # keep sudo alive while the installer runs
    ( while true; do sleep 50; sudo -n true 2>/dev/null || exit; done ) &
    SUDO_KEEPALIVE=$!
    trap 'kill "$SUDO_KEEPALIVE" 2>/dev/null || true' EXIT
fi
SUDO="sudo"

# --------------------------------------------------------------- 3. packages
# Everything a normal user needs. All of these are in the official repos
# (extra / core / multilib) on Arch and CachyOS, so no AUR build is needed.
REPO_PACKAGES=(
    # desktop
    hyprland hyprpaper hypridle hyprlock hyprpolkitagent
    xdg-desktop-portal-hyprland xdg-desktop-portal-gtk
    qt5-wayland qt6-wayland
    # shell tools
    waybar swaync nwg-dock-hyprland kitty rofi
    wl-clipboard cliphist grim slurp libnotify brightnessctl
    playerctl fastfetch starship fish
    # audio + network
    pipewire pipewire-pulse wireplumber network-manager-applet
    # fonts + icons
    ttf-jetbrains-mono-nerd papirus-icon-theme noto-fonts-emoji
    # apps a normal user expects
    firefox thunar thunar-archive-plugin file-roller
    # login screen
    sddm qt6-declarative qt6-svg qt6-5compat
    # pixaven Settings + launcher (Python GTK 4 + layer shell)
    python python-gobject gtk4 gtk4-layer-shell
    # tools for the theme compiler and file linking
    nodejs stow
)
# Packages that are built from the AUR (installed with paru/yay). Empty today:
# everything above is in the official repos. Add names here if you need AUR.
AUR_PACKAGES=()
# Old or conflicting packages that block a clean install.
CONFLICTS=(
    hyprland-git hyprland-nvidia hyprland-nvidia-git
    rofi-wayland rofi-lbonn-wayland
    waybar-git swaync-git hyprpaper-git hypridle-git hyprlock-git
    sddm-git nwg-dock-hyprland-git wl-clipboard-git starship-git
)

install_packages() {
    step "Installing packages"

    # 3a. remove conflicting packages (for example hyprland-git)
    local present=()
    for pkg in "${CONFLICTS[@]}"; do
        if pacman -Q "$pkg" >/dev/null 2>&1; then
            present+=("$pkg")
        fi
    done
    if [ "${#present[@]}" -gt 0 ]; then
        warn "Removing conflicting packages: ${present[*]}"
        run $SUDO pacman -Rns --noconfirm "${present[@]}" || warn "Some conflicts could not be removed. Check the output above."
    fi

    # 3b. official repositories (one transaction, --needed skips installed ones)
    say "  ${c_d}${REPO_PACKAGES[*]}${c_reset}"
    if ! run $SUDO pacman -S --needed --noconfirm "${REPO_PACKAGES[@]}"; then
        die "pacman failed. Fix the message above (network? full disk? keyring?) and run: bash install.sh"
    fi
    ok "Official packages installed"

    # 3c. AUR helper (paru, else yay; build paru from source if needed)
    local helper=""
    if command -v paru >/dev/null 2>&1; then helper="paru"
    elif command -v yay >/dev/null 2>&1; then helper="yay"
    fi
    if [ -z "$helper" ] && [ "${#AUR_PACKAGES[@]}" -gt 0 ]; then
        step "Installing the paru AUR helper"
        if ! command -v git >/dev/null 2>&1 || ! command -v makepkg >/dev/null 2>&1; then
            run $SUDO pacman -S --needed --noconfirm git base-devel
        fi
        local tmp
        tmp="$(mktemp -d)"
        if git clone https://aur.archlinux.org/paru.git "$tmp/paru" 2>/dev/null; then
            ( cd "$tmp/paru" && makepkg -si --noconfirm )
            helper="paru"
        else
            warn "Could not download paru (no AUR access). Skipping AUR packages."
        fi
        rm -rf "$tmp"
    fi
    if [ "${#AUR_PACKAGES[@]}" -gt 0 ]; then
        if [ -n "$helper" ]; then
            say "  Installing from AUR with $helper: ${AUR_PACKAGES[*]}"
            run "$helper" -S --needed --noconfirm "${AUR_PACKAGES[@]}" || warn "An AUR package failed to build. The desktop still works without it."
        else
            warn "No AUR helper found. AUR packages were skipped: ${AUR_PACKAGES[*]}"
        fi
    fi
}

if [ "$SKIP_PACKAGES" = 1 ]; then
    warn "Skipping package installation (--skip-packages)."
else
    install_packages
fi

# ------------------------------------------------------ 4. audio, network, login
step "Turning on the login screen (SDDM), audio and network"
# other display managers would fight with SDDM
for dm in gdm gdm3 ly lightdm lxdm greetd; do
    if systemctl list-unit-files "${dm}.service" >/dev/null 2>&1 && systemctl is-enabled "${dm}.service" >/dev/null 2>&1; then
        warn "Disabling ${dm}.service (SDDM replaces it)"
        run $SUDO systemctl disable "${dm}.service" || true
    fi
done
run $SUDO systemctl enable sddm.service || warn "Could not enable sddm.service"
run $SUDO systemctl set-default graphical.target || true
ok "SDDM will start at the next boot and log you into Hyprland"

if command -v systemctl >/dev/null 2>&1; then
    run systemctl --user enable --now pipewire.service pipewire-pulse.service wireplumber.service >/dev/null 2>&1 || true
    if pacman -Q networkmanager >/dev/null 2>&1; then
        run $SUDO systemctl enable --now NetworkManager.service >/dev/null 2>&1 || true
    fi
    if pacman -Q bluetooth >/dev/null 2>&1 && [ -d /sys/class/bluetooth ]; then
        run $SUDO systemctl enable --now bluetooth.service >/dev/null 2>&1 || true
    fi
fi
ok "Audio, network and Bluetooth (if present) are on"

# ----------------------------------------------------------- 5. SDDM login theme
step "Installing the frosted-glass SDDM login theme"
SDDM_THEMES="/usr/share/sddm/themes"
join_sddm() {
    $SUDO mkdir -p "$SDDM_THEMES/pixaven"
    for f in Main.qml metadata.desktop theme.conf background.jpg banner.svg; do
        [ -f "$REPO/sddm/theme/$f" ] && $SUDO cp -f "$REPO/sddm/theme/$f" "$SDDM_THEMES/pixaven/$f"
    done
}
if [ "$DRY" = 1 ]; then
    say "  [dry-run] install sddm/theme -> $SDDM_THEMES/pixaven"
    say "  [dry-run] write /etc/sddm.conf.d/10-pixaven.conf"
else
    join_sddm || die "Could not copy the SDDM theme to $SDDM_THEMES/pixaven"
    $SUDO mkdir -p /etc/sddm.conf.d
    $SUDO tee /etc/sddm.conf.d/10-pixaven.conf >/dev/null <<'EOF'
# Written by the Pixelated Heaven installer.
[Theme]
Current=pixaven

[General]
Numlock=on
EOF
fi
ok "SDDM theme 'pixaven' is the login screen"

# ------------------------------------------------------------ 7. configure power button
# By default, systemd-logind powers off the PC when the power button is pressed.
# We create a drop-in to ignore the power button so Hyprland can handle it.
$SUDO mkdir -p /etc/systemd/logind.conf.d
$SUDO tee /etc/systemd/logind.conf.d/10-pixaven-power.conf >/dev/null <<'EOF'
# Written by the Pixelated Heaven installer.
[Login]
HandlePowerKey=ignore
EOF
ok "Power button configured to be handled by the compositor"

# ------------------------------------------------------------ 6. build the theme
step "Building the theme colors"
# The wallpaper is a bundled real photograph (CC0, see hypr/wallpapers/CREDITS.md).
if [ -f "$REPO/sddm/theme/background.jpg" ]; then
    run $SUDO cp -f "$REPO/sddm/theme/background.jpg" "$SDDM_THEMES/pixaven/background.jpg" || true
fi
if command -v node >/dev/null 2>&1; then
    run node "$REPO/theme/apply.mjs"
    # theme.conf may be new after the compile: copy it again
    $SUDO cp -f "$REPO/sddm/theme/theme.conf" "$SDDM_THEMES/pixaven/theme.conf" 2>/dev/null || true
    ok "Theme files generated from theme/theme.json"
else
    warn "node was not found, using the files already generated in the repo"
fi

# ---------------------------------------------------------------- 7. fonts
step "Installing the Inter font (UI) next to JetBrainsMono Nerd Font (icons)"
FONT_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/fonts/pixaven"
if [ -d "$REPO/fonts" ] && ls "$REPO"/fonts/*.ttf >/dev/null 2>&1; then
    run mkdir -p "$FONT_DIR"
    run cp -f "$REPO"/fonts/*.ttf "$FONT_DIR"/
    command -v fc-cache >/dev/null 2>&1 && run fc-cache -f "$FONT_DIR" >/dev/null 2>&1 || true
    # SDDM runs as its own user and cannot read ~/.local/share/fonts, so also
    # install Inter system-wide for the login screen.
    run $SUDO mkdir -p /usr/local/share/fonts/pixaven
    for f in "$REPO"/fonts/*.ttf; do
        run $SUDO cp -f "$f" /usr/local/share/fonts/pixaven/
    done
    command -v fc-cache >/dev/null 2>&1 && run $SUDO fc-cache -f /usr/local/share/fonts/pixaven >/dev/null 2>&1 || true
    ok "Fonts copied to $FONT_DIR (and /usr/local/share/fonts/pixaven for SDDM)"
fi

# ------------------------------------------------------------ 8. link dotfiles
step "Linking the dotfiles into ~/.config (GNU Stow)"
CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
COPY_TARGET="$HOME/.local/share/applications"
PACKAGES=(hypr waybar kitty rofi swaync nwg-dock-hyprland pixaven starship fish fastfetch gtk-3.0 gtk-4.0)
STAMP="$(date +%Y%m%d-%H%M%S)"

BACKUP="$CFG/.pixaven-backup-$STAMP"
backup_path() {  # keep the path relative to ~/.config inside the backup folder
    local rel="${1#"$CFG"/}" dst="$BACKUP/${1#"$CFG"/}" n=2
    # Never move a file that lives in this repo (for example through a folder link).
    case "$(readlink -f "$1" 2>/dev/null || true)" in
        "$REPO"/*) return 0 ;;
    esac
    while [ -e "$dst" ] || [ -L "$dst" ]; do
        dst="$BACKUP/${1#"$CFG"/}-$n"
        n=$((n + 1))
    done
    mkdir -p "$(dirname "$dst")"
    mv "$1" "$dst"
    warn "Moved ~/.config/$rel to ~/.config/.pixaven-backup-$STAMP/${dst#"$BACKUP"/}"
}
stow_target() {  # folder under ~/.config that receives the files of one package
    case "$1" in
        starship) printf '%s\n' "$CFG" ;;        # ~/.config/starship.toml
        *)        printf '%s\n' "$CFG/$1" ;;
    esac
}
own_link_in() {  # true when the folder already holds links into this repo
    local l
    while IFS= read -r -d '' l; do
        case "$(readlink -f "$l" 2>/dev/null || true)" in
            "$REPO"/*) return 0 ;;
        esac
    done < <(find "$1" -maxdepth 4 -type l -print0 2>/dev/null)
    return 1
}

if [ "$DRY" = 1 ]; then
    say "  [dry-run] stow --dir=$REPO --target=$CFG/<package> <package>  for: ${PACKAGES[*]}"
else
    mkdir -p "$CFG" "$COPY_TARGET"
    command -v stow >/dev/null 2>&1 \
        || die "stow is not installed. Run: sudo pacman -S stow   then: bash install.sh --skip-packages"

    # 1. Old folders or links that are not ours: move them out of the way.
    for pkg in "${PACKAGES[@]}"; do
        tdir="$(stow_target "$pkg")"
        [ "$tdir" = "$CFG" ] && continue
        if [ -L "$tdir" ]; then
            # A link that points into this repo is ours (a rerun). Any other link is old.
            case "$(readlink -f "$tdir" 2>/dev/null || true)" in
                "$REPO"/*) ;;
                *) backup_path "$tdir" ;;
            esac
        elif [ -d "$tdir" ] && ! own_link_in "$tdir"; then
            backup_path "$tdir"
        fi
    done

    # 2. Single files (starship.toml, kitty.conf, ...) that are not links into this repo.
    for pkg in "${PACKAGES[@]}"; do
        tdir="$(stow_target "$pkg")"
        mkdir -p "$tdir"
        while IFS= read -r -d '' f; do
            rel="${f#"$REPO/$pkg"/}"
            target="$tdir/$rel"
            want="$(readlink -f "$tdir")/$rel"
            # Already a link into this repo (directly or through a linked folder): keep it.
            case "$(readlink -f "$target" 2>/dev/null || true)" in
                "$REPO"/*) continue ;;
            esac
            if [ ! -L "$target" ] && [ ! -e "$target" ]; then
                continue
            fi
            # A file behind a folder link that is not ours belongs to another place: leave it.
            if [ "$(readlink -f "$(dirname "$target")" 2>/dev/null || true)" != "$(dirname "$want")" ]; then
                continue
            fi
            backup_path "$target"
        done < <(find "$REPO/$pkg" -type f -print0)
    done

    # 3. One stow call per package: the package contents go into ~/.config/<pkg>/
    #    (starship.toml goes directly into ~/.config). Stow merges folders, so
    #    packages with equal file names (style.css, config.jsonc) never collide.
    for pkg in "${PACKAGES[@]}"; do
        tdir="$(stow_target "$pkg")"
        if ! stow_out="$(stow --dir="$REPO" --target="$tdir" --restow "$pkg" 2>&1)"; then
            printf '%s\n' "$stow_out" | sed 's/^/    /'
            die "stow could not link package '$pkg' (paths above). Move those files out of ~/.config and run: bash install.sh --skip-packages"
        fi
    done
    ok "Linked: ${PACKAGES[*]}"
    chmod +x "$REPO"/hypr/scripts/*.sh "$REPO"/pixaven/launcher.py "$REPO"/pixaven/settings.py "$REPO"/pixaven/quick.py 2>/dev/null || true
    # remember where the repo lives (Settings needs it to recompile colors)
    printf '%s\n' "$REPO" >"$CFG/pixaven/repo"
    # pixaven logo as an icon (dock launcher button, app menu)
    ICON_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor/scalable/apps"
    mkdir -p "$ICON_DIR"
    if [ -f "$REPO/logos/pixaven-logo.svg" ]; then
        cp -f "$REPO/logos/pixaven-logo.svg" "$ICON_DIR/pixaven.svg"
        command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -q -t "${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor" >/dev/null 2>&1 || true
        ok "pixaven icon installed ($ICON_DIR/pixaven.svg)"
    fi
    if [ -f "$REPO/logos/app-drawer.svg" ]; then
        cp -f "$REPO/logos/app-drawer.svg" "$ICON_DIR/pixaven-apps.svg"
        command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -q -t "${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor" >/dev/null 2>&1 || true
        ok "nine-dot dock launcher icon installed ($ICON_DIR/pixaven-apps.svg)"
    fi
    # app menu entries: Settings and Launcher
    for desk in "$REPO"/applications/*.desktop; do
        [ -f "$desk" ] || continue
        cp -f "$desk" "$COPY_TARGET/"
    done
    command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$COPY_TARGET" >/dev/null 2>&1 || true
    ok "App menu entries installed (Settings, pixaven Launcher)"
fi

# ------------------------------------------------------ 9. starship for bash
step "Adding the starship prompt to bash"
BASHRC="$HOME/.bashrc"
if [ "$DRY" = 0 ]; then
    touch "$BASHRC"
    if ! grep -q "# >>> pixaven starship >>>" "$BASHRC"; then
        cat >>"$BASHRC" <<'EOF'

# >>> pixaven starship >>>
if command -v starship >/dev/null 2>&1; then
    eval "$(starship init bash)"
fi
# <<< pixaven starship <<<
EOF
        ok "~/.bashrc now starts starship"
    else
        ok "~/.bashrc already starts starship"
    fi
fi

# ----------------------------------------------------------- 10. final message
say ""
say "${c_b}${c_g}Pixelated Heaven is installed.${c_reset}"
say ""
say "  ${c_b}Super + Space${c_reset}   launcher (search, real icons, right-click to pin)"
say "  ${c_b}Super + I${c_reset}       Settings (theme, monitors, input, keybinds, dock)"
say "  ${c_b}Super + Return${c_reset}  terminal        ${c_d}(kitty, with blur + starship)${c_reset}"
say "  ${c_b}Super + E${c_reset}       file manager    ${c_d}(Thunar)${c_reset}"
say "  ${c_b}Super + H${c_reset}       minimize window to the dock"
say "  ${c_b}Super + Shift + H${c_reset} restore it      ${c_b}Super + M${c_reset} maximize / restore"
say "  ${c_b}Super + L${c_reset}       lock screen     ${c_b}Super + Shift + E${c_reset} power menu"
say ""
say "  First login: pick ${c_b}Hyprland${c_reset} at the SDDM login screen."
say "  $(basename "$REPO") stays where it is (for example ~/dotfiles). Do not delete it."
say ""

if [ "$NO_REBOOT" = 1 ] || [ "$DRY" = 1 ]; then
    say "Reboot when you are ready:  ${c_b}sudo reboot${c_reset}"
    exit 0
fi

printf '%s' "Reboot now to start the pixaven desktop? [y/N] "
if [ -t 0 ]; then
    read -r answer || answer="n"
else
    answer="n"
fi
case "$answer" in
    y|Y|yes|YES)
        say "Rebooting…"
        $SUDO reboot
        ;;
    *)
        say "Okay. Reboot when you are ready:  ${c_b}sudo reboot${c_reset}"
        ;;
esac
