-- Window, layer and workspace rules.
-- Docs: https://wiki.hypr.land/configuring/core/rules/

local P = require("modules.palette")
local ui = P.ui

-- ------------------------------------------------------------ layer rules
-- Frosted glass: blur what is behind our surfaces. ignore_alpha keeps fully
-- transparent pixels clear, so only the visible card gets the blur.

hl.layer_rule({
    name = "blur-waybar",
    match = { namespace = "^waybar$" },
    blur = true,
    ignore_alpha = 0.3,
    blur_popups = true,
})

hl.layer_rule({
    name = "blur-dock",
    match = { namespace = "^nwg-dock$" },
    blur = true,
    ignore_alpha = 0.3,
    blur_popups = true,
})

hl.layer_rule({
    name = "blur-launcher",
    match = { namespace = "^(pixaven-launcher|rofi)$" },
    blur = true,
    ignore_alpha = 0.15,
    blur_popups = true,
})

hl.layer_rule({
    name = "blur-settings",
    match = { namespace = "^pixaven-settings$" },
    blur = true,
    ignore_alpha = 0.2,
})

hl.layer_rule({
    name = "blur-swaync-center",
    match = { namespace = "^swaync$" },
    blur = true,
    ignore_alpha = 0.15,
    blur_popups = true,
})

hl.layer_rule({
    name = "blur-swaync-toast",
    match = { namespace = "^swaync-notification-window$" },
    blur = true,
    ignore_alpha = 0.15,
})

-- ----------------------------------------------------------- window rules
-- Fix dragging issues with XWayland windows (from the Hyprland example).
hl.window_rule({
    name = "fix-xwayland-drags",
    match = {
        class = "^$",
        title = "^$",
        xwayland = true,
        float = true,
        fullscreen = false,
        pin = false,
    },
    no_focus = true,
})

-- Floating utility windows, centered.
local floatApps = {
    { "float-pavucontrol", "^(pavucontrol|org\\.pulseaudio\\.pavucontrol)$", "880 600" },
    { "float-nm-editor", "^(nm-connection-editor)$", "900 640" },
    { "float-blueman", "^(blueman-manager)$", "900 620" },
    { "float-calculator", "^(org\\.gnome\\.Calculator|gnome-calculator|kcalc|qalculate-gtk)$", "440 580" },
    { "float-file-roller", "^(org\\.gnome\\.FileRoller)$", "900 600" },
    { "float-pixaven-settings", "^(pixaven-settings|land\\.pixaven\\.Settings)$", "1040 700" },
}
for _, app in ipairs(floatApps) do
    hl.window_rule({
        name = app[1],
        match = { class = app[2] },
        float = true,
        size = app[3],
        center = true,
    })
end

-- File pickers ("Open File", "Save File", ...) open centered and floating.
hl.window_rule({
    name = "float-open-save-dialogs",
    match = { title = "^(Open|Save|Select|Choose) (File|Folder|Directory|File to Upload)" },
    float = true,
    size = "980 640",
    center = true,
})

-- The floating terminal (SUPER + SHIFT + RETURN) gets a soft rounded frame.
hl.window_rule({
    name = "kitty-float-rounding",
    match = { class = "^kitty-float$" },
    rounding = ui.rounding + 2,
})

-- Hyprland-run appears near the bottom-left corner like a small bar.
hl.window_rule({
    name = "move-hyprland-run",
    match = { class = "hyprland-run" },
    move = "20 monitor_h-120",
    float = true,
})

-- -------------------------------------------------------- workspace rules
-- "Smart gaps": no gaps and no borders when a workspace has only one window.
hl.workspace_rule({ workspace = "w[tv1]", gaps_out = 0, gaps_in = 0 })
hl.workspace_rule({ workspace = "f[1]", gaps_out = 0, gaps_in = 0 })

hl.window_rule({
    name = "no-gaps-wtv1",
    match = { float = false, workspace = "w[tv1]" },
    border_size = 0,
    rounding = 0,
})

hl.window_rule({
    name = "no-gaps-f1",
    match = { float = false, workspace = "f[1]" },
    border_size = 0,
    rounding = 0,
})
