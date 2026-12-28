/* Pixelated Heaven · pixaven dock (nwg-dock-hyprland, GTK 3 CSS).
   Frosted glass bar at the bottom of the screen. Colors come from
   nwg-dock-hyprland/colors.css (generated from theme/theme.json).
   Pinned apps: ~/.cache/nwg-dock-pinned (the launcher adds lines there when
   you right-click an app > Pin to dock). */

@import url("colors.css");

window {
    background: transparent;
    padding: 6px 10px {{num:dock.margin}}px 10px;
}

/* the frosted bar behind the icons */
#box {
    background-color: alpha(@pv_mantle, {{num:dock.opacity}});
    border: 1px solid @pv_border;
    border-radius: {{num:dock.radius}}px;
    padding: 6px 10px;
    box-shadow: 0 8px 24px alpha(@pv_crust, 0.45);
    transition: background-color 200ms ease;
}

#box:hover {
    background-color: alpha(@pv_mantle, 0.74);
}

button {
    background: transparent;
    background-image: none;
    border: none;
    border-radius: 14px;
    padding: 7px;
    margin: 0 2px;
    min-width: 0;
    min-height: 0;
    box-shadow: none;
    text-shadow: none;
    -gtk-icon-shadow: none;
    transition: background-color 160ms ease, box-shadow 160ms ease;
}

button:hover {
    background-color: alpha(@pv_text, 0.10);
}

button:active {
    background-color: alpha(@pv_text, 0.18);
}

/* focused window */
#active {
    background-color: alpha(@pv_text, 0.14);
    box-shadow: inset 0 -3px 0 @pv_accent;
}

#active:hover {
    background-color: alpha(@pv_text, 0.20);
}

/* launcher button (left side) */
#launcher {
    background-color: alpha(@pv_accent, 0.20);
    border-radius: 16px;
    margin-right: 6px;
    padding: 9px;
}

#launcher:hover {
    background-color: alpha(@pv_accent, 0.36);
}

#launcher:active {
    background-color: alpha(@pv_accent, 0.50);
}

/* right-click menu */
menu, .menu, .context-menu {
    background-color: @pv_base;
    border: 1px solid @pv_border;
    border-radius: 12px;
    padding: 6px;
    color: @pv_text;
}

menuitem {
    border-radius: 8px;
    padding: 6px 10px;
    color: @pv_text;
}

menuitem:hover {
    background-color: alpha(@pv_text, 0.12);
}

tooltip {
    background-color: @pv_base;
    border: 1px solid @pv_border;
    border-radius: 8px;
    color: @pv_text;
}

tooltip label {
    color: @pv_text;
    padding: 4px 8px;
}
