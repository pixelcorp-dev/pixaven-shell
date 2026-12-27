-- Pixelated Heaven · pixaven shell · Hyprland 0.57+ (Lua config)
--
-- Entry point. Hyprland loads ~/.config/hypr/hyprland.lua and ignores the old
-- hyprland.conf. Everything is split into small modules that you can edit and
-- reload with `hyprctl reload` (Hyprland also reloads when you save a file).
--
--   modules/palette.lua   GENERATED from theme/theme.json (colors + sizes)
--   modules/env.lua       environment variables
--   modules/monitors.lua  displays
--   modules/look.lua      general, decoration, blur, animations, input
--   modules/keybinds.lua  every keybind
--   modules/rules.lua     window, layer and workspace rules
--   modules/autostart.lua programs that start with Hyprland
--
--   modules/user.lua      YOUR overrides, written by the pixaven Settings app
--                         (monitors, input, gaps, keybinds, ...). It is loaded
--                         last, so it wins over the defaults above.
--
-- Docs: https://wiki.hypr.land/configuring/
-- Keybind cheat sheet: see README.md.

local MODULES = {
    "env",
    "monitors",
    "look",
    "keybinds",
    "rules",
    "autostart",
    "user",
}

-- Hyprland keeps required Lua modules cached between reloads. Clear the cache
-- first, so `hyprctl reload` always runs your latest edits. If you add a new
-- module, add its name here too.
package.loaded["modules.palette"] = nil
for _, name in ipairs(MODULES) do
    package.loaded["modules." .. name] = nil
end

for _, name in ipairs(MODULES) do
    require("modules." .. name)
end

-- module "user" is in MODULES above, so it is cleared and loaded like the rest.
-- If it has an error, Hyprland prints it and keeps the defaults.
