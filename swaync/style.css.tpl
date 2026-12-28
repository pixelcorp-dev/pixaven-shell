/* Pixelated Heaven · SwayNC (notifications + control center): soft frosted
   cards with rounded corners. Colors come from colors.css (generated from
   theme/theme.json).
   Docs: https://github.com/ErikReider/SwayNotificationCenter */

@import "colors.css";

* {
    font-family: "Inter", "JetBrainsMono Nerd Font", "Symbols Nerd Font", sans-serif;
    font-size: 13px;
    font-weight: 500;
    outline: none;
}

/* ---------------------------------------------------- control center */

.control-center {
    background: alpha(@base, {{num:notify.opacity}});
    border: 1px solid alpha(@text, 0.12);
    border-radius: {{num:notify.radius}}px;
    padding: 14px;
    color: @text;
}

.control-center-list {
    background: transparent;
}

.control-center-list-placeholder {
    color: @subtext;
    padding: 12px;
    font-size: 13px;
}

.widget-title {
    margin: 2px 2px 10px 2px;
}

.widget-title > label {
    font-size: 18px;
    font-weight: 700;
    color: @text;
}

.widget-title > button {
    background: alpha(@text, 0.08);
    border: 1px solid alpha(@text, 0.12);
    border-radius: 10px;
    color: @subtext;
    padding: 5px 12px;
    font-weight: 600;
    text-shadow: none;
}

.widget-title > button:hover {
    background: @red;
    border-color: @red;
    color: @crust;
}

/* do not disturb */
.widget-dnd {
    margin: 4px 2px 8px 2px;
    color: @subtext;
}

.widget-dnd > switch {
    border-radius: 999px;
    background: @surface1;
    border: 1px solid alpha(@text, 0.12);
    box-shadow: none;
}

.widget-dnd > switch:checked {
    background: @accent;
}

.widget-dnd > switch slider {
    background: @text;
    border-radius: 999px;
    min-width: 16px;
    min-height: 16px;
}

/* media player */
.widget-mpris {
    margin: 6px 2px;
}

.widget-mpris .widget-mpris-player {
    background: alpha(@text, 0.06);
    border: 1px solid alpha(@text, 0.10);
    border-radius: 14px;
    padding: 10px;
    margin: 4px 0;
}

.widget-mpris-title {
    font-weight: 600;
    font-size: 14px;
    color: @text;
}

.widget-mpris-subtitle {
    font-size: 12px;
    color: @subtext;
}

.widget-mpris button {
    background: transparent;
    border: none;
    color: @text;
    box-shadow: none;
    text-shadow: none;
}

.widget-mpris button:hover {
    color: @accent;
}

/* volume slider */
.widget-volume {
    background: alpha(@text, 0.06);
    border: 1px solid alpha(@text, 0.10);
    border-radius: 14px;
    padding: 10px 12px;
    margin: 6px 2px;
    color: @text;
}

.widget-volume trough {
    background: alpha(@text, 0.12);
    border-radius: 999px;
    min-height: 6px;
}

.widget-volume trough highlight {
    background: @accent;
    border-radius: 999px;
}

.widget-volume slider {
    background: @text;
    border-radius: 999px;
    min-width: 14px;
    min-height: 14px;
}

/* quick buttons */
.widget-buttons-grid {
    padding: 6px 2px;
    margin: 6px 0 0 0;
    spacing: 6px;
}

.widget-buttons-grid > flowbox > flowboxchild > button {
    background: alpha(@text, 0.08);
    border: 1px solid alpha(@text, 0.10);
    border-radius: 12px;
    color: @text;
    padding: 9px 12px;
    font-weight: 500;
    text-shadow: none;
}

.widget-buttons-grid > flowbox > flowboxchild > button:hover {
    background: alpha(@accent, 0.30);
    border-color: alpha(@accent, 0.60);
}

/* ---------------------------------------------------- notifications */

.notification-row {
    outline: none;
    margin: 5px 8px;
    padding: 0;
}

.notification-row:focus,
.notification-row:hover {
    background: transparent;
}

.notification {
    background: alpha(@base, {{num:notify.opacity}});
    border: 1px solid alpha(@text, 0.12);
    border-radius: {{num:notify.radius}}px;
    padding: 0;
    margin: 0;
}

.notification-content {
    padding: 12px 14px;
    spacing: 10px;
    color: @text;
}

.notification-default-action {
    background: transparent;
    border-radius: 14px;
    padding: 0;
    margin: 0;
}

.notification-default-action:hover {
    background: alpha(@text, 0.06);
}

.notification-action {
    background: alpha(@text, 0.08);
    color: @text;
    border: 1px solid alpha(@text, 0.10);
    border-radius: 10px;
    margin: 4px;
    padding: 5px 10px;
    font-weight: 500;
}

.notification-action:hover {
    background: alpha(@accent, 0.30);
    border-color: alpha(@accent, 0.60);
}

.close-button {
    background: alpha(@text, 0.08);
    color: @subtext;
    border: 1px solid alpha(@text, 0.10);
    border-radius: 999px;
    margin: 6px;
    padding: 2px 6px;
    min-width: 20px;
    min-height: 20px;
    box-shadow: none;
    text-shadow: none;
}

.close-button:hover {
    background: @red;
    border-color: @red;
    color: @crust;
}

.summary {
    font-weight: 600;
    color: @text;
    font-size: 14px;
}

.time {
    color: @overlay;
    font-size: 11px;
    margin-right: 4px;
}

.body {
    color: @subtext;
    font-size: 12.5px;
}

.app-name {
    color: @overlay;
}

.body-image {
    border-radius: 10px;
    margin-top: 6px;
}

/* urgency */
.notification.low {
    border-color: alpha(@sky, 0.45);
}

.notification.critical {
    border-color: alpha(@red, 0.75);
}

/* layer that holds popup toasts */
.floating-notifications.background .notification-row .notification-background {
    background: transparent;
    padding: 0;
}
