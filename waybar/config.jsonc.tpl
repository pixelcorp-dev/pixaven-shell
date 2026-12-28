// Pixelated Heaven · Waybar. One transparent bar; every module is a square pixel block.
// Docs: https://github.com/Alexays/Waybar/wiki
// The preview reads "height" and the three module lists from this file.
{
    "layer": "top",
    "position": "top",
    "height": {{num:bar.height}},
    "spacing": {{num:bar.gap}},
    "margin-top": {{num:bar.margin}},
    "margin-bottom": 0,
    "margin-left": {{num:bar.margin}},
    "margin-right": {{num:bar.margin}},

    "modules-left": ["hyprland/workspaces", "hyprland/window"],
    "modules-center": ["clock"],
    "modules-right": ["cpu", "memory", "group/wlan", "pulseaudio", "custom/win-min", "custom/win-max", "custom/win-close", "custom/power"],

    "hyprland/workspaces": {
        "format": "{name}",
        "on-click": "activate",
        "all-outputs": true,
        "active-only": false,
        "persistent-workspaces": { "*": 5 },
        "sort-by": "number"
    },

    "hyprland/window": {
        "format": "{}",
        "max-length": 44,
        "separate-outputs": false,
        "tooltip": false
    },

    "clock": {
        "format": "{:%H:%M}",
        "format-alt": "{:%a %d %b  %H:%M}",
        "tooltip-format": "<tt><small>{calendar}</small></tt>",
        "calendar": {
            "mode": "month",
            "on-scroll": 1,
            "format": {
                "months": "<span color='#9aa8c7'><b>{}</b></span>",
                "today": "<span color='#7aa2f7'><b>{}</b></span>"
            }
        }
    },

    "cpu": {
        "interval": 3,
        "format": "  {usage}%",
        "tooltip": false
    },

    "memory": {
        "interval": 5,
        "format": "  {percentage}%",
        "tooltip": false
    },

    "network": {
        "interval": 5,
        "format-wifi": "  {essid}",
        "format-ethernet": "󰈀  {ifname}",
        "format-disconnected": "  offline",
        "tooltip-format-wifi": "{ipaddr} · {signalStrength}%",
        "tooltip-format-ethernet": "{ipaddr}",
        "tooltip-format-disconnected": "No network",
        "tooltip-format": "Click to open Wi-Fi settings",
        "on-click": "~/.config/hypr/scripts/quick.sh network"
    },

    "bluetooth": {
        "format": "",
        "format-connected": "󰂱  {device_alias}",
        "format-connected-battery": "󰂱  {device_alias}  {device_battery_percentage}%",
        "format-disabled": "󰂲  off",
        "format-off": "󰂲  off",
        "format-on": "󰂯  on",
        "format-no-controller": "󰂲  none",
        "tooltip-format-connected": "{device_enumerate}",
        "tooltip-format": "Click to open Bluetooth settings",
        "on-click": "~/.config/hypr/scripts/quick.sh bluetooth"
    },

    "pulseaudio": {
        "format": "{icon}  {volume}%",
        "format-muted": "  muted",
        "format-icons": { "default": ["", "", ""] },
        "tooltip-format": "{desc}",
        "on-click": "~/.config/hypr/scripts/quick.sh audio",
        "on-click-right": "wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle",
        "scroll-step": 5
    },

    "battery": {
        "interval": 30,
        "format": "{icon}  {capacity}%",
        "format-icons": {
            "charging": "",
            "default": ["", "", "", "", ""]
        },
        "states": { "warning": 25, "critical": 10 },
        "tooltip-format": "{timeTo} · {power:.1f} W · click for details",
        "on-click": "~/.config/hypr/scripts/quick.sh battery"
    },

    "group/wlan": {
        "orientation": "horizontal",
        "modules": ["network", "bluetooth", "battery"]
    },

    "custom/win-min": {
        "format": "●",
        "tooltip-format": "Minimize the active window · SUPER + H",
        "on-click": "~/.config/hypr/scripts/window.sh minimize"
    },

    "custom/win-max": {
        "format": "●",
        "tooltip-format": "Maximize / restore the active window · SUPER + M",
        "on-click": "~/.config/hypr/scripts/window.sh maximize"
    },

    "custom/win-close": {
        "format": "●",
        "tooltip-format": "Close the active window · SUPER + Q",
        "on-click": "~/.config/hypr/scripts/window.sh close"
    },

    "custom/power": {
        "format": "⏻",
        "tooltip-format": "Power menu · SUPER + SHIFT + E",
        "on-click": "~/.config/hypr/scripts/quick.sh power"
    }
}
