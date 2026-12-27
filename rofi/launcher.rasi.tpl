/* pixaven launcher theme template (Pixelated Heaven) · rofi fallback.
 *
 * hypr/scripts/launcher.sh fills the {{TOKENS}} with live values on every
 * launch and writes the result to $XDG_RUNTIME_DIR. Do not edit the generated
 * copy. The static fallback is rofi/theme.rasi.
 *
 * Layout: a left sidebar (OS logo + name, user, host, theme, clock, date,
 * uptime) and a right content column with the search bar above ONE list of
 * apps. Real app icons come from rofi's show-icons + your icon theme.
 * Colors come from colors.rasi (generated from theme/theme.json).
 */

@import "{{ROFI_DIR}}/colors.rasi"

* {
    font: "Inter 12";
    background-color: transparent;
    text-color: @fg;
    margin: 0;
    padding: 0;
    spacing: 0;
    border: 0;
    border-radius: 0;
}

window {
    width: 820px;
    location: center;
    anchor: center;
    transparency: "real";
    background-color: @bg-glass;
    border: 2px;
    border-color: @border-strong;
    border-radius: @radius;
    padding: 0;
}

mainbox {
    orientation: horizontal;
    spacing: 0;
    padding: 0;
    background-color: transparent;
    children: [ sidebar, content ];
}

/* ---------------------------------------------------------- left sidebar */

sidebar {
    orientation: vertical;
    width: 240px;
    background-color: @bg-panel;
    border: 0px 1px 0px 0px;
    border-color: @border-soft;
    padding: 20px 18px;
    spacing: 3px;
    children: [ "textbox-oslogo", "textbox-os", "textbox-shell", "textbox-gap1", "textbox-user", "textbox-host", "textbox-theme", "textbox-hypr", "textbox-gap2", "textbox-clock", "textbox-date", "textbox-uptime" ];
}

textbox-oslogo {
    expand: false;
    str: "{{OS_LOGO}}";
    font: "JetBrainsMono Nerd Font 52";
    text-color: @sky;
    horizontal-align: 0.5;
    padding: 4px 0px 2px 0px;
}

textbox-os {
    expand: false;
    str: "{{OS_NAME}}";
    font: "Inter SemiBold 15";
    text-color: @fg;
    horizontal-align: 0.5;
}

textbox-shell {
    expand: false;
    str: "{{SHELL}} shell";
    font: "Inter 12";
    text-color: @fg-dim;
    horizontal-align: 0.5;
    padding: 0px 0px 4px 0px;
}

textbox-gap1 {
    expand: false;
    str: " ";
    padding: 5px 0px;
}

textbox-gap2 {
    expand: false;
    str: " ";
    padding: 8px 0px;
}

textbox-user {
    expand: false;
    str: "user    {{USER}}";
    font: "Inter 12";
    text-color: @fg-dim;
    horizontal-align: 0.0;
}

textbox-host {
    expand: false;
    str: "host    {{HOST}}";
    font: "Inter 12";
    text-color: @fg-dim;
}

textbox-theme {
    expand: false;
    str: "theme   {{THEME}}";
    font: "Inter 12";
    text-color: @fg-dim;
}

textbox-hypr {
    expand: false;
    str: "hypr    0.57 · lua";
    font: "Inter 12";
    text-color: @fg-dim;
}

textbox-clock {
    expand: false;
    str: "{{CLOCK}}";
    font: "Inter Bold 36";
    text-color: @fg;
    horizontal-align: 0.5;
    padding: 2px 0px 0px 0px;
}

textbox-date {
    expand: false;
    str: "{{DATE}}";
    font: "Inter 12";
    text-color: @fg-dim;
    horizontal-align: 0.5;
}

textbox-uptime {
    expand: false;
    str: "up {{UPTIME}}";
    font: "Inter 11";
    text-color: @fg-dim;
    horizontal-align: 0.5;
}

/* ------------------------------------------- right: search bar + app list */

content {
    orientation: vertical;
    expand: true;
    padding: 16px 16px 14px 16px;
    spacing: 10px;
    background-color: transparent;
    children: [ inputbar, message, listview ];
}

inputbar {
    background-color: @bg-alt-glass;
    border: 1px;
    border-color: @border;
    border-radius: 12px;
    padding: 11px 14px;
    spacing: 10px;
    children: [ prompt, entry ];
}

prompt {
    expand: false;
    str: "❯";
    font: "Inter SemiBold 14";
    text-color: @accent;
    padding: 0px 4px 0px 0px;
}

entry {
    placeholder: "Search apps…";
    placeholder-color: @fg-dim;
    text-color: @fg;
    font: "Inter 14";
}

message {
    background-color: transparent;
    padding: 0px 2px 0px 2px;
}

listview {
    columns: 1;
    lines: 8;
    spacing: 4px;
    fixed-height: false;
    scrollbar: false;
    dynamic: true;
    background-color: transparent;
    padding: 0;
}

element {
    padding: 8px 10px;
    spacing: 12px;
    background-color: transparent;
    border-radius: 12px;
}

element normal.normal {
    background-color: transparent;
    text-color: @fg-dim;
}

element-icon {
    size: 28px;
    background-color: transparent;
}

element-text {
    text-color: @fg-dim;
    vertical-align: 0.5;
    font: "Inter 14";
    background-color: transparent;
}

element selected.normal {
    background-color: @selected-bg;
    text-color: @selected-fg;
    border: 1px;
    border-color: @selected-line;
    border-radius: 12px;
}

element selected.normal element-text {
    text-color: @selected-fg;
}

element-text highlight {
    text-color: @accent;
}

element selected.normal element-text highlight {
    text-color: @fg;
}
