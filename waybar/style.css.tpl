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

#workspaces,
#window,
#clock,
#cpu,
#memory,
#network,
#bluetooth,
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
#pulseaudio {
    padding: 0 10px;
    color: @subtext;
    font-size: 13px;
    min-width: 22px;
}

/* big pill for wifi + bluetooth + battery with sub-pills inside */
#group\/wlan {
    background: alpha(@base, {{num:bar.opacity}});
    border: {{num:bar.border}}px solid alpha(@text, 0.12);
    border-radius: {{num:bar.radius}}px;
    box-shadow: 0 6px 16px alpha(@crust, 0.35);
    margin: {{num:bar.gap}}px 4px;
    padding: 0 2px;
    color: @text;
}

#group\/wlan #network,
#group\/wlan #bluetooth,
#group\/wlan #battery {
    background: transparent;
    border: none;
    box-shadow: none;
    margin: 0 2px;
    padding: 0 8px;
    color: @subtext;
    font-size: 13px;
    min-width: 18px;
    border-radius: {{num:bar.radius}}px;
}

#group\/wlan #network:hover,
#group\/wlan #bluetooth:hover,
#group\/wlan #battery:hover {
    color: @text;
    background: alpha(@text, 0.14);
}

#cpu:hover,
#memory:hover,
#network:hover,
#bluetooth:hover,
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
    padding: 0;
    margin: {{num:bar.gap}}px 2px;
    min-width: 15px;
    font-size: 11px;
    border-radius: 999px;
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
    padding: 0;
    min-width: 30px;
    color: @accent2;
    font-size: 15px;
}

#custom-power:hover {
    color: @crust;
    background: @accent2;
}
