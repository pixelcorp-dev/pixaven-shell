-- Autostart. Docs: https://wiki.hypr.land/configuring/core/autostart/
--
-- hyprland.start runs once when Hyprland starts. hl.exec_cmd() spawns the
-- program asynchronously (no "&" needed). If a program is already started by
-- systemd/uwsm on your system, remove its line here to avoid two copies.

hl.on("hyprland.start", function()
    -- wallpaper
    hl.exec_cmd("hyprpaper")

    -- top bar
    hl.exec_cmd("waybar")

    -- dock with the launcher button (starts with your pinned apps)
    hl.exec_cmd("$HOME/.config/hypr/scripts/dock.sh start")

    -- notifications + control center
    hl.exec_cmd("swaync")

    -- idle daemon (dims, locks, suspends)
    hl.exec_cmd("hypridle")

    -- clipboard history (needs wl-clipboard + cliphist)
    hl.exec_cmd("wl-paste --type text --watch cliphist store")
    hl.exec_cmd("wl-paste --type image --watch cliphist store")

    -- polkit agent: uses the first one installed (GNOME, KDE or hyprpolkitagent)
    hl.exec_cmd("$HOME/.config/hypr/scripts/polkit.sh")
end)

-- Optional: run something when the session ends.
-- hl.on("hyprland.shutdown", function()
--     hl.exec_cmd("pkill -x swaync")
-- end)
