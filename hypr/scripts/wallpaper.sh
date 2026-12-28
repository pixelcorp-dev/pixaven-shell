#!/usr/bin/env bash
# Wallpaper switcher for pixaven shell.
# Opened with SUPER + W.
# Lets you pick a wallpaper from the bundled one, your saved ones,
# or upload a new image.

set -euo pipefail

HOME_DIR="${HOME:-/home/$(whoami)}"
WALLPAPER_DIR="$HOME_DIR/.config/hypr/wallpapers"
HYPRPAPER_CONF="$HOME_DIR/.config/hypr/hyprpaper.conf"
REPO_DIR="${REPO_DIR:-$(cat "$HOME_DIR/.config/pixaven/repo" 2>/dev/null || echo "")}"

mkdir -p "$WALLPAPER_DIR"

# Build a list of available wallpapers for the menu.
# Format: one display name per line. Paths are resolved separately.
build_list() {
    # Default bundled wallpaper
    if [ -n "$REPO_DIR" ] && [ -f "$REPO_DIR/hypr/wallpapers/pixaven.jpg" ]; then
        printf 'Default (bundled)\n'
    fi
    # User wallpapers
    for f in "$WALLPAPER_DIR"/*; do
        [ -f "$f" ] || continue
        case "${f##*.}" in
            jpg|jpeg|png|webp|JPG|JPEG|PNG|WEBP) ;;
            *) continue ;;
        esac
        printf '%s\n' "$(basename "$f")"
    done
    # Option to upload a new one
    printf 'Upload new wallpaper...\n'
}

# Resolve a display name to a file path.
resolve_path() {
    local name="$1"
    if [ "$name" = "Default (bundled)" ]; then
        if [ -n "$REPO_DIR" ] && [ -f "$REPO_DIR/hypr/wallpapers/pixaven.jpg" ]; then
            printf '%s\n' "$REPO_DIR/hypr/wallpapers/pixaven.jpg"
        fi
        return
    fi
    if [ "$name" = "Upload new wallpaper..." ]; then
        printf '__UPLOAD__\n'
        return
    fi
    # User wallpaper by filename
    if [ -f "$WALLPAPER_DIR/$name" ]; then
        printf '%s\n' "$WALLPAPER_DIR/$name"
    fi
}

# Apply a wallpaper file.
apply_wallpaper() {
    local path="$1"
    # Expand ~ if present
    path="${path/#\~/$HOME_DIR}"

    if [ ! -f "$path" ]; then
        notify-send "Wallpaper" "File not found: $path" 2>/dev/null || true
        return 1
    fi

    # Kill existing hyprpaper
    pkill -x hyprpaper 2>/dev/null || true
    sleep 0.3

    # Write config with absolute path (hyprpaper may not expand ~)
    printf 'preload = %s\nwallpaper = , %s\n\nsplash = false\nipc = true\n' "$path" "$path" > "$HYPRPAPER_CONF"

    # Restart hyprpaper
    nohup hyprpaper >/dev/null 2>&1 &
    sleep 0.5

    notify-send "Wallpaper changed" "$(basename "$path")" 2>/dev/null || true
}

# Upload a new wallpaper using a file picker.
upload_wallpaper() {
    local file
    if command -v zenity >/dev/null 2>&1; then
        file=$(zenity --file-selection --title="Choose a wallpaper" \
            --file-filter="Images | *.jpg *.jpeg *.png *.webp" \
            --file-filter="All files | *" 2>/dev/null || true)
    elif command -v kdialog >/dev/null 2>&1; then
        file=$(kdialog --getopenfilename "$HOME_DIR" "Image Files (*.jpg *.jpeg *.png *.webp)" 2>/dev/null || true)
    else
        notify-send "Wallpaper" "No file picker found (install zenity or kdialog)." 2>/dev/null || true
        return 1
    fi

    [ -z "$file" ] && return 0

    # Copy to wallpaper dir
    local dest="$WALLPAPER_DIR/$(basename "$file")"
    cp -f "$file" "$dest"
    apply_wallpaper "$dest"
}

# Main
choice=$(build_list | rofi -dmenu -p "Wallpaper" -i -theme-str 'window { width: 360px; } mainbox { children: [ inputbar, listview ]; }' 2>/dev/null || true)

[ -z "$choice" ] && exit 0

wallpaper_path=$(resolve_path "$choice")

if [ -z "$wallpaper_path" ]; then
    exit 0
fi

if [ "$wallpaper_path" = "__UPLOAD__" ]; then
    upload_wallpaper
else
    apply_wallpaper "$wallpaper_path"
fi