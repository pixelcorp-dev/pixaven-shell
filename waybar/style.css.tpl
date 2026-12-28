/* Pixelated Heaven · Waybar styles: soft frosted-glass islands.
   Colors come from colors.css (generated from theme/theme.json).
   Text uses Inter; Nerd Font glyphs fall back to JetBrainsMono Nerd Font. */

@import "colors.css";

* {
    font-family: "Inter", "JetBrainsMono Nerd Font", "Symbols Nerd Font", sans-serif;
    font-size: {{num:bar.font_size}}px;
    font-weight: 500;
    min-height: 0;
    border: none;
    border-radius: 0;
    box-shadow: none;
    text-shadow: none;
}

window#waybar {
    background: transparent;
    color: @text;
}

window#waybar.hidden {
    opacity: 0.2;
}

tooltip {
    background: @base;
    border: 1px solid alpha(@text, 0.14);
    border-radius: 10px;
    box-shadow: 0 6px 18px alpha(@crust, 0.4);
}

tooltip label {
    color: @text;
    padding: 6px 10px;
    font-size: 13px;
}

/* --------------------------------------------------------- glass islands */

#custom-launcher,
#workspaces,
#window,
#clock,
#cpu,
#memory,
#network,
#pulseaudio,
#battery,
#custom-power {
    background: alpha(@base, {{num:bar.opacity}});
    border: {{num:bar.border}}px solid alpha(@text, 0.12);
    border-radius: {{num:bar.radius}}px;
    box-shadow: 0 6px 16px alpha(@crust, 0.35);
    margin: {{num:bar.gap}}px 4px;
    padding: 0 6px;
    color: @text;
    transition: background 160ms ease, border-color 160ms ease;
}

/* launcher button */
#custom-launcher {
    padding: 0 11px;
    font-size: 15px;
    color: @accent;
}

#custom-launcher:hover {
    background: alpha(@accent, 0.28);
    border-color: alpha(@accent, 0.6);
}

/* workspaces */
#workspaces {
    padding: 0 4px;
}

#workspaces button {
    padding: 0 9px;
    margin: 3px 1px;
    border: 1px solid transparent;
    border-radius: 8px;
    color: @subtext;
    background: transparent;
    font-weight: 500;
    font-size: 13px;
    transition: all 150ms ease;
}

#workspaces button.occupied {
    color: @text;
}

#workspaces button.active {
    color: @crust;
    background: @text;
    font-weight: 700;
}

#workspaces button.urgent {
    color: @crust;
    background: @red;
}

#workspaces button:hover {
    color: @text;
    background: alpha(@text, 0.14);
}

/* window title */
#window {
    padding: 0 12px;
    color: @subtext;
    font-size: 13.5px;
}

#window.empty {
    padding: 0;
    margin: 6px 0;
    background: transparent;
    border: none;
    box-shadow: none;
}

/* clock */
#clock {
    padding: 0 14px;
    font-weight: 600;
    color: @text;
}

/* status */
#cpu,
#memory,
#network,
#pulseaudio,
#battery {
    padding: 0 10px;
    color: @subtext;
    font-size: 13px;
}

#cpu:hover,
#memory:hover,
#network:hover,
#pulseaudio:hover,
#battery:hover {
    color: @text;
    background: alpha(@surface1, 0.85);
}

#battery.charging {
    color: @green;
}

#battery.warning {
    color: @yellow;
}

#battery.critical:not(.charging) {
    color: @red;
}

#pulseaudio.muted {
    color: @overlay;
}

#network.disconnected {
    color: @red;
}

/* window control dots: minimize, maximize, close (active window) */
#custom-win-min,
#custom-win-max,
#custom-win-close {
    background: transparent;
    border: none;
    box-shadow: none;
    padding: 0 3px;
    margin: 0;
    font-size: 14px;
    min-height: 0;
}

#custom-win-min {
    color: @yellow;
}

#custom-win-max {
    color: @green;
}

#custom-win-close {
    color: @red;
}

#custom-win-min:hover,
#custom-win-max:hover,
#custom-win-close:hover {
    color: @text;
    background: transparent;
}

/* power button */
#custom-power {
    padding: 0 11px;
    color: @accent2;
    font-size: 15px;
}

#custom-power:hover {
    color: @crust;
    background: @accent2;
}
