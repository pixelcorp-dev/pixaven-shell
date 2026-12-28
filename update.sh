#!/usr/bin/env bash
# ╔═══════════════════════════════════════════════════════════════════════╗
# ║  Pixelated Heaven · pixaven shell · updater                           ║
# ║                                                                       ║
# ║  Applies new changes to an existing install:                          ║
# ║    1. gets the newest files (git fetch + reset, if this is a clone),  ║
# ║    2. checks that every required package is installed,                ║
# ║    3. overwrites the installed config with the new repo files,        ║
# ║    4. rebuilds the theme and reloads the running desktop.             ║
# ║                                                                       ║
# ║  Packages must already be installed. If they are missing, the update  ║
# ║  stops and tells you to run install.sh first.                         ║
# ║                                                                       ║
# ║  Run it with bash, NOT in fish:        bash update.sh                 ║
# ║  Other options:                        bash update.sh --no-pull       ║
# ║                                        bash update.sh --dry-run       ║
# ╚═══════════════════════════════════════════════════════════════════════╝

set -euo pipefail

# --------------------------------------------------------------------- setup
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DRY=0
PULL=1
for arg in "$@"; do
    case "$arg" in
        --no-pull) PULL=0 ;;
        --dry-run) DRY=1 ;;
        -h|--help)
            sed -n '2,18p' "$0" | sed 's/^# \{0,1\}//'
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

# ------------------------------------------------------- 1. shell and user checks
parent_comm="$(ps -o comm= -p "${PPID:-0}" 2>/dev/null | tr -d ' ' || true)"
case "$parent_comm" in
    fish)
        say ""
        say "${c_y}You are in the fish shell.${c_reset}"
        say "This script is written for bash. Do not run it in fish."
        say ""
        say "Type this command instead:"
        say ""
        say "    ${c_b}bash update.sh${c_reset}"
        say ""
        exit 1
        ;;
esac
if [ -n "${FISH_VERSION:-}" ]; then
    say "${c_y}fish was detected (FISH_VERSION). Run the updater with: bash update.sh${c_reset}"
    exit 1
fi

[ "$(id -u)" = "0" ] && die "Do not run this updater as root. Run it as your normal user: bash update.sh"

if [ ! -f "$REPO/theme/theme.json" ] || [ ! -f "$REPO/install.sh" ]; then
    die "Run update.sh from inside the Pixelated Heaven repo folder."
fi

# Keep a copy of files that Settings writes inside the repo, in case git
# reset overwrites them.
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="${XDG_CONFIG_HOME:-$HOME/.config}/.pixaven-backup-$STAMP"

# ------------------------------------------------------ 2. get the newest files
step "Getting the newest files"
if [ "$PULL" = 0 ]; then
    ok "Skipping git update (--no-pull). Using the files in $REPO"
elif [ ! -d "$REPO/.git" ] || ! command -v git >/dev/null 2>&1; then
    warn "This folder is not a git clone. Using the files in $REPO."
else
    if ! run git -C "$REPO" fetch --quiet origin; then
        warn "Could not reach the git remote. Using the files already in the repo."
    else
        upstream="$(git -C "$REPO" rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null || true)"
        if [ -z "$upstream" ]; then
            warn "The current branch has no upstream. Using the files already in the repo."
        else
            # Save the files Settings writes inside the repo before the reset:
            # personal overrides (user.lua), theme colors and the dark/light mode.
            for f in "hypr/modules/user.lua" "theme/theme.json" "gtk-3.0/settings.ini" "gtk-4.0/settings.ini"; do
                if [ -f "$REPO/$f" ] && [ ! -L "$REPO/$f" ]; then
                    if [ "$DRY" = 0 ]; then
                        mkdir -p "$BACKUP/$(dirname "$f")"
                        cp -f "$REPO/$f" "$BACKUP/$f"
                    fi
                fi
            done
            # Overwrite local changes in the repo with the newest version.
            run git -C "$REPO" reset --hard "$upstream"
            ok "Repo updated to $upstream (old Settings files are in $BACKUP, if any)"
        fi
    fi
fi

# ------------------------------------------------------ 3. check the packages
step "Checking that the required packages are installed"
command -v pacman >/dev/null 2>&1 || die "pacman was not found. This updater is for Arch-based Linux only."

# Read the package list from install.sh, so there is only one list to keep.
mapfile -t REPO_PACKAGES < <(
    awk '/^REPO_PACKAGES=\(/ { in_list = 1; next }
         in_list && /^\)/ { exit }
         in_list { sub(/#.*/, ""); for (i = 1; i <= NF; i++) print $i }' "$REPO/install.sh"
)
[ "${#REPO_PACKAGES[@]}" -gt 0 ] || die "Could not read the package list from install.sh."

missing=()
for pkg in "${REPO_PACKAGES[@]}"; do
    pacman -Q "$pkg" >/dev/null 2>&1 || missing+=("$pkg")
done

if [ "${#missing[@]}" -gt 0 ]; then
    say ""
    say "${c_r}Cannot update: some packages are not installed.${c_reset}"
    say "  Missing: ${missing[*]}"
    say ""
    say "Install the desktop first, then run the update again:"
    say ""
    say "    ${c_b}bash install.sh${c_reset}"
    say "    ${c_b}bash update.sh${c_reset}"
    say ""
    exit 1
fi
ok "All required packages are installed (${#REPO_PACKAGES[@]} packages)"

# --------------------------------------------------- 4. overwrite the installed files
step "Overwriting the installed config with the new files"
# install.sh moves old non-pixaven files to a backup, re-links every Stow
# package, rebuilds the theme, fonts, SDDM theme, icon and app menu entries.
INSTALL_ARGS=(--skip-packages --no-reboot)
[ "$DRY" = 1 ] && INSTALL_ARGS+=(--dry-run)
bash "$REPO/install.sh" "${INSTALL_ARGS[@]}"
ok "Installed files now match the repo"

# --------------------------------------------------- 5. reload the running desktop
if [ "$DRY" = 0 ] && [ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ] && command -v hyprctl >/dev/null 2>&1; then
    step "Reloading the running desktop"
    hyprctl reload >/dev/null 2>&1 || warn "hyprctl reload failed. Press Super + Shift + R."
    pkill -x waybar 2>/dev/null || true
    sleep 0.4
    nohup setsid waybar >/dev/null 2>&1 &
    if [ -x "$REPO/hypr/scripts/dock.sh" ]; then
        "$REPO/hypr/scripts/dock.sh" restart >/dev/null 2>&1 || true
    fi
    if command -v swaync-client >/dev/null 2>&1; then
        swaync-client -rs >/dev/null 2>&1 || true
    fi
    pkill -SIGUSR1 -x kitty 2>/dev/null || true
    pkill -f "python3 .*pixaven/quick\\.py" 2>/dev/null || true
    ok "Hyprland, top bar, dock, notifications and kitty reloaded"
else
    warn "No running Hyprland session found. Press Super + Shift + R after login to reload."
fi

say ""
say "${c_b}${c_g}Update complete.${c_reset}"
say ""
say "  The new files are installed. Re-login if something still looks old."
say ""
say "  IMPORTANT: the power button change needs a reboot to take effect."
say "  Press the power button after reboot to open the power menu."
say ""
