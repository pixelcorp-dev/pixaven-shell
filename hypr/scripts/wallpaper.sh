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
build_list() {
    # Default bundled wallpaper
    if [ -n "$REPO_DIR" ] && [ -f "$REPO_DIR/hypr/wallpapers/pixaven.jpg" ]; then
        printf 'Default (bundled)\t%s\n' "$REPO_DIR/hypr/wallpapers/pixaven.jpg"
    fi
    # User wallpapers
    for f in "$WALLPAPER_DIR"/*; do
        [ -f "$f" ] || continue
        case "${f##*.}" in
            jpg|jpeg|png|webp|JPG|JPEG|PNG|WEBP) ;;
            *) continue ;;
        esac
        printf '%s\t%s\n' "$(basename "$f")" "$f"
    done
    # Option to upload a new one
    printf 'Upload new wallpaper...\t__UPLOAD__\n'
}

# Apply a wallpaper file.
apply_wallpaper() {
    local path="$1"
    # Expand ~ if present
    path="${path/#\~/$HOME_DIR}"

    if [ ! -f "$path" ]; then
        notify-send "Wallpaper" "File not found: $path"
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

    notify-send "Wallpaper changed" "$(basename "$path")"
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
        notify-send "Wallpaper" "No file picker found (install zenity or kdialog)."
        return 1
    fi

    [ -z "$file" ] && return 0

    # Copy to wallpaper dir
    local dest="$WALLPAPER_DIR/$(basename "$file")"
    cp -f "$file" "$dest"
    apply_wallpaper "$dest"
}

# Main
choice=$(build_list | rofi -dmenu -p "Wallpaper" -i 2>/dev/null || true)

[ -z "$choice" ] && exit 0

# Extract the path after the tab
wallpaper_path=$(printf '%s' "$choice" | cut -f2)

if [ "$wallpaper_path" = "__UPLOAD__" ]; then
    upload_wallpaper
else
    apply_wallpaper "$wallpaper_path"
fi