# Pixelated Heaven · pixaven lock screen.
# This file is GENERATED from hypr/hyprlock.conf.tpl + theme/theme.json.
# Edit the .tpl file, then run `node theme/apply.mjs`.
# Docs: https://wiki.hypr.land/Hypr-Ecosystem/hyprlock/

background {
    monitor =
    path = ~/.config/hypr/wallpapers/pixaven.jpg
    blur_passes = 3
    blur_size = 6
    noise = 0.02
    brightness = 0.62
    contrast = 1.0
    vibrancy = 0.2
}

# brand
label {
    monitor =
    text = PIXELATED HEAVEN
    font_family = Inter SemiBold
    font_size = 14
    color = {{rgba:text:0.72}}
    position = 0, 238
    halign = center
    valign = center
}

# clock
label {
    monitor =
    text = cmd[update:1000] echo "$(date +'%H:%M')"
    font_family = Inter Bold
    font_size = 112
    color = {{#text}}
    shadow_passes = 3
    shadow_size = 10
    shadow_color = {{rgba:crust:0.45}}
    position = 0, 100
    halign = center
    valign = center
}

# date
label {
    monitor =
    text = cmd[update:60000] echo "$(date +'%A, %d %B')"
    font_family = Inter
    font_size = 19
    color = {{rgba:text:0.85}}
    position = 0, 8
    halign = center
    valign = center
}

# password prompt: frosted rounded card
input-field {
    monitor =
    size = 340, 54
    outline_thickness = 2
    dots_size = 0.24
    dots_spacing = 0.55
    dots_center = true
    dots_rounding = -1
    outer_color = {{rgba:text:0.28}}
    inner_color = {{rgba:base:0.72}}
    font_color = {{#text}}
    font_family = Inter
    fade_on_empty = false
    rounding = {{num:launcher.radius}}
    check_color = {{#accent}}
    fail_color = {{#red}}
    fail_text = <i>Wrong password</i>
    capslock_color = {{#yellow}}
    placeholder_text = <span foreground="##{{hexa:text:0.55}}">Enter password</span>
    shadow_passes = 3
    shadow_size = 12
    shadow_color = {{rgba:crust:0.4}}
    position = 0, -86
    halign = center
    valign = center
}

# hint
label {
    monitor =
    text = pixaven shell  ·  SUPER + L locks  ·  SUPER + SPACE opens the launcher
    font_family = Inter
    font_size = 12
    color = {{rgba:text:0.5}}
    position = 0, -180
    halign = center
    valign = center
}
