-- Pixelated Heaven · look and feel: gaps, rounded borders, frosted blur,
-- soft shadows, smooth animations and input. Every color and size comes from
-- modules/palette.lua, which is generated from theme/theme.json.
-- Docs: https://wiki.hypr.land/configuring/core/config-options/

local P = require("modules.palette")
local ui = P.ui
local blur = ui.blur
local shadow = ui.shadow

hl.config({
    general = {
        gaps_in = ui.gaps_in,
        gaps_out = ui.gaps_out,
        border_size = ui.border_size,
        col = {
            -- one flat accent color, no gradient
            active_border = { colors = { P.rgb("accent") }, angle = 45 },
            inactive_border = P.rgba("surface2", 0.75),
        },
        resize_on_border = true,
        allow_tearing = false,
        layout = "dwindle",
        float_gaps = 0,
    },

    decoration = {
        rounding = ui.rounding,
        rounding_power = ui.rounding_power,
        active_opacity = ui.active_opacity,
        inactive_opacity = ui.inactive_opacity,
        dim_inactive = false,
        dim_special = 0.3, -- dim the desktop behind a special workspace

        shadow = {
            enabled = true,
            range = shadow.range,
            render_power = shadow.render_power,
            offset = { shadow.offset_x or 0, shadow.offset_y },
            color = P.argb("crust", shadow.alpha),
            color_inactive = P.argb("crust", shadow.alpha_inactive),
        },

        blur = {
            enabled = blur.enabled,
            -- 0.57 blur variants: kawase (default), acrylic, aurora, drops,
            -- fluid_jar, frost, haze, heat_shimmer, prism, ripple, water.
            variant = blur.variant,
            size = blur.size,
            passes = blur.passes,
            vibrancy = blur.vibrancy,
            vibrancy_darkness = blur.vibrancy_darkness,
            noise = blur.noise,
            contrast = blur.contrast,
            brightness = blur.brightness,
            new_optimizations = true,
            xray = false,
            popups = blur.popups,
        },

        motion_blur = {
            enabled = false,
            samples = 5,
        },
    },

    animations = {
        enabled = true,
    },

    dwindle = {
        preserve_split = true,
        smart_split = false,
    },

    master = {
        new_status = "master",
    },

    misc = {
        font_family = P.font,
        force_default_wallpaper = 0,
        disable_hyprland_logo = true,
        disable_splash_rendering = true,
        focus_on_activate = true,
        vfr = true, -- only redraw when something changes (saves battery)
    },

    input = {
        kb_layout = "us",
        follow_mouse = 1,
        sensitivity = 0, -- -1.0 .. 1.0, 0 = no change
        repeat_rate = 40,
        repeat_delay = 300,
        touchpad = {
            natural_scroll = true,
            disable_while_typing = true,
        },
    },

    cursor = {
        enable_hyprcursor = true,
        inactive_timeout = 3,
    },

    ecosystem = {
        enforce_permissions = false,
    },
})

-- ------------------------------------------------------------------ curves
-- Smooth "ease out" curves feel natural and calm.
hl.curve("pixavenSmooth", { type = "bezier", points = { { 0.16, 1 }, { 0.3, 1 } } })
hl.curve("pixavenGentle", { type = "bezier", points = { { 0.25, 0.1 }, { 0.25, 1 } } })
hl.curve("almostLinear", { type = "bezier", points = { { 0.5, 0.5 }, { 0.75, 1 } } })
hl.curve("linear", { type = "bezier", points = { { 0, 0 }, { 1, 1 } } })

-- -------------------------------------------------------------- animations
-- speed is in deciseconds (10 = one second for the full curve).
-- Tip: set animations enabled = false in Settings > Performance to save power.
hl.animation({ leaf = "global", enabled = true, speed = 8, bezier = "default" })

hl.animation({ leaf = "border", enabled = true, speed = 4.2, bezier = "pixavenSmooth" })
hl.animation({ leaf = "borderangle", enabled = false, speed = 24, bezier = "linear", style = "once" })

-- windows: soft slide + pop
hl.animation({ leaf = "windows", enabled = true, speed = 4.2, bezier = "pixavenSmooth" })
hl.animation({ leaf = "windowsIn", enabled = true, speed = 4.2, bezier = "pixavenSmooth", style = "popin 92%" })
hl.animation({ leaf = "windowsOut", enabled = true, speed = 2.4, bezier = "pixavenGentle", style = "popin 96%" })
hl.animation({ leaf = "windowsMove", enabled = true, speed = 3.6, bezier = "pixavenSmooth" })

-- fades
hl.animation({ leaf = "fadeIn", enabled = true, speed = 2.2, bezier = "almostLinear" })
hl.animation({ leaf = "fadeOut", enabled = true, speed = 1.8, bezier = "almostLinear" })
hl.animation({ leaf = "fade", enabled = true, speed = 3.2, bezier = "pixavenSmooth" })
hl.animation({ leaf = "fadeSwitch", enabled = true, speed = 2.6, bezier = "almostLinear" })
hl.animation({ leaf = "fadeShadow", enabled = true, speed = 2.6, bezier = "almostLinear" })
hl.animation({ leaf = "fadeDim", enabled = true, speed = 3.2, bezier = "almostLinear" })
hl.animation({ leaf = "fadePopupsIn", enabled = true, speed = 2.0, bezier = "almostLinear" })
hl.animation({ leaf = "fadePopupsOut", enabled = true, speed = 1.6, bezier = "almostLinear" })

-- layers: waybar, dock, launcher, notifications
hl.animation({ leaf = "layers", enabled = true, speed = 3.6, bezier = "pixavenSmooth", style = "popin 97%" })
hl.animation({ leaf = "layersIn", enabled = true, speed = 3.6, bezier = "pixavenSmooth", style = "popin 97%" })
hl.animation({ leaf = "layersOut", enabled = true, speed = 2.0, bezier = "pixavenGentle", style = "fade" })
hl.animation({ leaf = "fadeLayersIn", enabled = true, speed = 2.2, bezier = "almostLinear" })
hl.animation({ leaf = "fadeLayersOut", enabled = true, speed = 1.8, bezier = "almostLinear" })

-- workspaces: gentle slide + fade
hl.animation({ leaf = "workspaces", enabled = true, speed = 4.2, bezier = "pixavenSmooth", style = "slidefade 14%" })
hl.animation({ leaf = "specialWorkspace", enabled = true, speed = 4.2, bezier = "pixavenSmooth", style = "slidefadevert 12%" })

hl.animation({ leaf = "zoomFactor", enabled = true, speed = 6, bezier = "pixavenSmooth" })

-- ---------------------------------------------------------------- gestures
-- Three-finger swipe on a touchpad switches workspaces.
hl.gesture({
    fingers = 3,
    direction = "horizontal",
    action = "workspace",
})
