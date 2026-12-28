-- Pixelated Heaven · keybinds. Docs: https://wiki.hypr.land/configuring/core/binds/
-- You can change keys here, or open Settings > Keybinds (SUPER + I) and
-- press a new key combination for an action.
--
-- Lua callbacks run on the compositor thread. Never sleep or wait inside a
-- bind: use hl.dsp.exec_cmd() (or hl.dispatch(hl.dsp.exec_cmd())) for commands.

local mainMod = "SUPER"
local home = os.getenv("HOME") or ""
local scripts = home .. "/.config/hypr/scripts/"

-- ---------------------------------------------------------------- programs
local terminal = "kitty"
local fileManager = "xdg-open " .. home

local function script(name, args)
    local cmd = scripts .. name
    if args and args ~= "" then
        cmd = cmd .. " " .. args
    end
    return cmd
end

local function run(cmd, rules)
    return hl.dsp.exec_cmd(cmd, rules)
end

-- ------------------------------------------------------------------ apps
hl.bind(mainMod .. " + RETURN", run(terminal))
hl.bind(
    mainMod .. " + SHIFT + RETURN",
    run("kitty --class kitty-float", { float = true, size = "1040 660", center = true })
)
hl.bind(mainMod .. " + E", run(fileManager))
hl.bind(mainMod .. " + SPACE", run(script("launcher.sh"))) -- pixaven launcher
hl.bind(mainMod .. " + I", run(script("settings.sh"))) -- pixaven Settings
hl.bind(mainMod .. " + SHIFT + D", run(script("dock.sh", "toggle")))
hl.bind(mainMod .. " + SHIFT + E", run(script("powermenu.sh")))
hl.bind(mainMod .. " + W", run(script("wallpaper.sh"))) -- wallpaper switcher
hl.bind(mainMod .. " + L", run("loginctl lock-session"))
hl.bind(mainMod .. " + SHIFT + R", hl.dsp.reload_config())

-- ------------------------------------------------------------ windows
hl.bind(mainMod .. " + Q", hl.dsp.window.close())
hl.bind(mainMod .. " + H", run(script("window.sh", "minimize"))) -- to the dock
hl.bind(mainMod .. " + SHIFT + H", run(script("window.sh", "restore"))) -- back again
hl.bind(mainMod .. " + V", hl.dsp.window.float({ action = "toggle" }))
hl.bind("ALT + SPACE", run(script("floatsmall.sh"))) -- float + shrink the active window
hl.bind(mainMod .. " + P", hl.dsp.window.pseudo())
hl.bind(mainMod .. " + J", hl.dsp.layout("togglesplit")) -- dwindle only
hl.bind(mainMod .. " + F", hl.dsp.window.fullscreen({ mode = "fullscreen" }))
hl.bind(mainMod .. " + M", hl.dsp.window.fullscreen({ mode = "maximized" })) -- maximize / restore
hl.bind(mainMod .. " + C", hl.dsp.window.center())
hl.bind(mainMod .. " + SHIFT + P", hl.dsp.window.pin({ action = "toggle" }))
hl.bind(mainMod .. " + G", hl.dsp.group.toggle())

-- ------------------------------------------------- focus / move / swap
for key, dir in pairs({ left = "left", right = "right", up = "up", down = "down" }) do
    hl.bind(mainMod .. " + " .. key, hl.dsp.focus({ direction = dir }))
    hl.bind(mainMod .. " + SHIFT + " .. key, hl.dsp.window.move({ direction = dir }))
    hl.bind(mainMod .. " + ALT + " .. key, hl.dsp.window.swap({ direction = dir }))
end

-- resize the active window with SUPER + CTRL + arrow (40 px per press)
for key, delta in pairs({
    left = { x = -40, y = 0 },
    right = { x = 40, y = 0 },
    up = { x = 0, y = -40 },
    down = { x = 0, y = 40 },
}) do
    hl.bind(
        mainMod .. " + CTRL + " .. key,
        hl.dsp.window.resize({ x = delta.x, y = delta.y, relative = true })
    )
end

-- ------------------------------------------------------------ workspaces
-- SUPER + 1..5 switches workspace, SUPER + SHIFT + 1..5 moves the window.
for i = 1, 5 do
    hl.bind(mainMod .. " + " .. i, hl.dsp.focus({ workspace = i }))
    hl.bind(mainMod .. " + SHIFT + " .. i, hl.dsp.window.move({ workspace = i }))
end

-- mouse wheel on the desktop cycles open workspaces
hl.bind(mainMod .. " + mouse_down", hl.dsp.focus({ workspace = "e+1" }))
hl.bind(mainMod .. " + mouse_up", hl.dsp.focus({ workspace = "e-1" }))
hl.bind(mainMod .. " + TAB", hl.dsp.focus({ workspace = "previous" }))

-- Move the active window to the previous/next workspace:
-- Ctrl + Shift + Super + Left/Right
hl.bind("CTRL + SHIFT + " .. mainMod .. " + left", hl.dsp.window.move({ workspace = "e-1" }))
hl.bind("CTRL + SHIFT + " .. mainMod .. " + right", hl.dsp.window.move({ workspace = "e+1" }))

-- scratchpad: a special workspace that slides over the current one
hl.bind(mainMod .. " + grave", hl.dsp.workspace.toggle_special("scratch"))
hl.bind(mainMod .. " + SHIFT + grave", hl.dsp.window.move({ workspace = "special:scratch" }))

-- ---------------------------------------------------------------- mouse
hl.bind(mainMod .. " + mouse:272", hl.dsp.window.drag(), { mouse = true })
hl.bind(mainMod .. " + mouse:273", hl.dsp.window.resize(), { mouse = true })

-- ---------------------------------------------------------- screenshots
hl.bind("Print", run(script("screenshot.sh", "full")))
hl.bind(mainMod .. " + SHIFT + S", run(script("screenshot.sh", "region")))

-- ------------------------------------------------------------ media keys
hl.bind(
    "XF86AudioRaiseVolume",
    run("wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+"),
    { locked = true, repeating = true }
)
hl.bind(
    "XF86AudioLowerVolume",
    run("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-"),
    { locked = true, repeating = true }
)
hl.bind(
    "XF86AudioMute",
    run("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle"),
    { locked = true, repeating = true }
)
hl.bind(
    "XF86AudioMicMute",
    run("wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle"),
    { locked = true, repeating = true }
)
hl.bind(
    "XF86MonBrightnessUp",
    run("brightnessctl -e4 -n2 set 5%+"),
    { locked = true, repeating = true }
)
hl.bind(
    "XF86MonBrightnessDown",
    run("brightnessctl -e4 -n2 set 5%-"),
    { locked = true, repeating = true }
)

-- playerctl: next / previous / play-pause
hl.bind("XF86AudioNext", run("playerctl next"), { locked = true })
hl.bind("XF86AudioPrev", run("playerctl previous"), { locked = true })
hl.bind("XF86AudioPlay", run("playerctl play-pause"), { locked = true })
hl.bind("XF86AudioPause", run("playerctl play-pause"), { locked = true })
hl.bind(
    "XF86AudioStop",
    run("playerctl stop"),
    { locked = true }
)
hl.bind(
    "XF86PowerOff",
    run(script("powermenu.sh")),
    { locked = true }
)
hl.bind(
    "XF86Sleep",
    run(script("powermenu.sh")),
    { locked = true }
)
