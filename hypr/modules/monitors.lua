-- Displays. Docs: https://wiki.hypr.land/configuring/core/monitors/
--
-- The rule below is enough for most people: pick the best mode, put monitors
-- in auto order, scale automatically. To pin a monitor, add a rule before it:
--
--   hl.monitor({ output = "DP-1", mode = "2560x1440@165", position = "0x0", scale = 1 })
--   hl.monitor({ output = "HDMI-A-1", mode = "preferred", position = "auto", scale = 1 })
--
-- Find your output names with `hyprctl monitors`.

hl.monitor({
    output = "",
    mode = "preferred",
    position = "auto",
    scale = "auto",
})
