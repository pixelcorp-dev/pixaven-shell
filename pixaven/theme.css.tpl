/* Pixelated Heaven · GTK 4 styles for the pixaven launcher and Settings.
   GENERATED from pixaven/theme.css.tpl + theme/theme.json.
   Edit the .tpl file, then run `node theme/apply.mjs`. */

/* ------------------------------------------------------------ launcher */

/* Layer surfaces have square native bounds. A transparent window lets the
   rounded card below show the desktop at the corners. */
window.launcher-window,
window.settings-window,
window.quick-window {
    background-color: transparent;
}

.launcher {
    background-color: {{rgba:base:launcher.opacity}};
    border: 1px solid {{rgba:text:0.16}};
    border-radius: {{num:launcher.radius}}px;
    color: {{#text}};
    font-family: Inter;
    box-shadow: 0 18px 48px {{rgba:crust:0.55}};
    backdrop-filter: blur(24px);
    -gtk-backdrop-filter: blur(24px);
}

.sidebar {
    background-color: {{rgba:mantle:0.55}};
    border-top-left-radius: {{num:launcher.radius}}px;
    border-bottom-left-radius: {{num:launcher.radius}}px;
    border-right: 1px solid {{rgba:text:0.10}};
    padding: 22px 18px 18px 18px;
}

.side-oslogo {
    color: {{#sky}};
    font-size: 44px;
    font-weight: 700;
}

.side-os {
    font-size: 15px;
    font-weight: 700;
    color: {{#text}};
}

.side-shell {
    font-size: 12px;
    color: {{#subtext}};
}

.side-sep {
    background-color: {{rgba:text:0.10}};
    min-height: 1px;
    margin: 10px 0;
}

.side-key {
    font-size: 11px;
    color: {{#overlay}};
}

.side-val {
    font-size: 12.5px;
    color: {{#subtext}};
}

.side-clock {
    font-size: 40px;
    font-weight: 700;
    color: {{#text}};
}

.side-date {
    font-size: 12.5px;
    color: {{#subtext}};
}

.side-uptime {
    font-size: 11.5px;
    color: {{#overlay}};
}

.swatch {
    border-radius: 999px;
    min-width: 10px;
    min-height: 10px;
    border: 1px solid {{rgba:text:0.25}};
}

/* main column */
.main-col {
    padding: 18px 18px 14px 18px;
}

.search-entry {
    background-color: {{rgba:surface0:0.75}};
    color: {{#text}};
    border: 1px solid {{rgba:text:0.14}};
    border-radius: 12px;
    padding: 9px 14px;
    font-size: 14px;
    min-height: 24px;
    box-shadow: none;
}

.search-entry:focus {
    border-color: {{#accent}};
    outline: none;
}

.app-list {
    background-color: transparent;
}

.app-list > row {
    border-radius: 12px;
    padding: 0;
    margin: 2px 0;
}

.app-list > row:selected {
    background-color: {{rgba:text:0.14}};
}

.app-row {
    padding: 9px 12px;
}

.app-row-name {
    font-size: 14px;
    font-weight: 600;
    color: {{#text}};
}

.app-row-comment {
    font-size: 12px;
    color: {{#subtext}};
}

.app-list > row:selected .app-row-comment {
    color: {{#subtext}};
}

.app-pin {
    color: {{#accent}};
    font-size: 11px;
}

.footer-hint {
    font-size: 11.5px;
    color: {{#overlay}};
}

.footer-count {
    font-size: 11.5px;
    color: {{rgba:text:0.45}};
}

.popover,
popover {
    background: {{#mantle}};
    background-color: {{#mantle}};
    color: {{#text}};
    border: none;
    border-radius: 12px;
    padding: 0;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
}

.popover > contents,
popover > contents,
.popover contents,
popover contents {
    background: {{#mantle}};
    background-color: {{#mantle}};
    color: {{#text}};
    border-radius: 11px;
    padding: 6px;
}

.popover button,
popover button {
    background-color: transparent;
    color: {{#text}};
    padding: 7px 12px;
    border-radius: 8px;
    border: none;
    font-size: 13px;
    box-shadow: none;
}

.popover button:hover,
popover button:hover {
    background-color: {{rgba:text:0.12}};
}

.popover-content,
popover .popover-content {
    background-color: {{#mantle}};
    color: {{#text}};
    border-radius: 11px;
    padding: 6px;
}

/* ------------------------------------------------------------ settings */

.settings {
    background-color: {{rgba:base:0.96}};
    border: 1px solid {{rgba:text:0.14}};
    border-radius: 22px;
    color: {{#text}};
    font-family: Inter;
}

.settings-header {
    padding: 18px 22px 12px 22px;
}

.settings-title {
    font-size: 22px;
    font-weight: 700;
    color: {{#text}};
}

.settings-subtitle {
    font-size: 12.5px;
    color: {{#subtext}};
}

.sidebar-nav {
    background-color: {{rgba:mantle:0.55}};
    border-right: 1px solid {{rgba:text:0.10}};
    padding: 10px;
}

.sidebar-nav > row {
    border-radius: 10px;
    padding: 9px 12px;
    margin: 2px 0;
    color: {{#subtext}};
    font-size: 13.5px;
}

.sidebar-nav > row:selected {
    background-color: {{rgba:text:0.12}};
    color: {{#text}};
    font-weight: 600;
}

.section-title {
    font-size: 17px;
    font-weight: 700;
    color: {{#text}};
    margin: 14px 0 2px 0;
}

.section-desc {
    font-size: 12px;
    color: {{#subtext}};
}

.card {
    background-color: {{rgba:surface0:0.55}};
    border: 1px solid {{rgba:text:0.10}};
    border-radius: 14px;
    padding: 4px 14px;
    margin: 8px 0 4px 0;
}

.setting-row {
    padding: 11px 0;
    border-bottom: 1px solid {{rgba:text:0.06}};
}

.setting-row:last-child {
    border-bottom: none;
}

.setting-title {
    font-size: 13.5px;
    font-weight: 600;
    color: {{#text}};
}

.setting-desc {
    font-size: 11.5px;
    color: {{#subtext}};
}

.setting-value {
    font-size: 12px;
    color: {{#overlay}};
}

button.pv-button {
    background-color: {{rgba:text:0.10}};
    border: 1px solid {{rgba:text:0.14}};
    border-radius: 10px;
    color: {{#text}};
    padding: 6px 14px;
    font-size: 13px;
    font-weight: 600;
    box-shadow: none;
}

button.pv-button:hover {
    background-color: {{rgba:text:0.18}};
}

button.pv-primary {
    background-color: {{#accent}};
    border: none;
    border-radius: 10px;
    color: {{#crust}};
    padding: 7px 16px;
    font-size: 13px;
    font-weight: 700;
    box-shadow: none;
}

button.pv-primary:hover {
    background-color: {{#sky}};
}

button.pv-danger {
    background-color: {{rgba:red:0.22}};
    border: 1px solid {{rgba:red:0.55}};
    border-radius: 10px;
    color: {{#text}};
    padding: 6px 14px;
    font-size: 13px;
    font-weight: 600;
    box-shadow: none;
}

button.pv-danger:hover {
    background-color: {{#red}};
    color: {{#crust}};
}

dropdown, entry, spinbutton, combobox {
    border-radius: 10px;
}

.scale slider {
    background-color: {{#text}};
    border: none;
    border-radius: 999px;
    min-width: 16px;
    min-height: 16px;
}

.scale trough {
    background-color: {{rgba:text:0.14}};
    border-radius: 999px;
    min-height: 4px;
}

.scale trough highlight {
    background-color: {{#accent}};
    border-radius: 999px;
}

.status-toast {
    background-color: {{rgba:surface1:0.95}};
    color: {{#text}};
    border: 1px solid {{rgba:text:0.14}};
    border-radius: 12px;
    padding: 8px 14px;
    font-size: 12.5px;
}

.key-capture {
    font-size: 18px;
    font-weight: 700;
    color: {{#accent}};
}

.settings-empty {
    font-size: 13px;
    color: {{#subtext}};
    padding: 24px;
}

/* ------------------------------------------------- quick settings card */

.quick {
    background-color: {{rgba:base:0.94}};
    border: 1px solid {{rgba:text:0.16}};
    border-radius: 22px;
    box-shadow: 0 18px 48px {{rgba:crust:0.55}};
    color: {{#text}};
    font-family: Inter;
    padding: 14px;
}

.quick-head {
    padding: 2px 4px 10px 4px;
}

.quick-title {
    font-size: 15px;
    font-weight: 700;
    color: {{#text}};
}

.quick-sep {
    background-color: {{rgba:text:0.10}};
    min-height: 1px;
    margin-bottom: 10px;
}

.quick-body {
    min-width: 340px;
}

.quick-section {
    font-size: 10.5px;
    font-weight: 700;
    color: {{#overlay}};
    letter-spacing: 1px;
    margin: 4px 4px 0 4px;
}

.quick-sub {
    font-size: 12px;
    color: {{#subtext}};
}

.quick-icon-btn {
    background: transparent;
    background-image: none;
    border: none;
    box-shadow: none;
    border-radius: 999px;
    min-width: 28px;
    min-height: 28px;
    padding: 0;
    color: {{#subtext}};
    font-size: 14px;
}

.quick-icon-btn:hover {
    background-color: {{rgba:text:0.12}};
    color: {{#text}};
}

.quick-row,
.quick-card-row,
.quick-info {
    background-color: {{rgba:surface0:0.55}};
    border: 1px solid {{rgba:text:0.08}};
    border-radius: 14px;
    padding: 9px 11px;
}

.quick-row.active {
    background-color: {{rgba:accent:0.16}};
    border-color: {{rgba:accent:0.45}};
}

.quick-card {
    background-color: {{rgba:surface0:0.72}};
    border: 1px solid {{rgba:text:0.12}};
    border-radius: 14px;
    padding: 12px;
}

.quick-row-title {
    font-size: 13px;
    font-weight: 600;
    color: {{#text}};
}

.quick-row-sub {
    font-size: 11.5px;
    color: {{#subtext}};
}

.quick-big {
    font-size: 28px;
    font-weight: 700;
    color: {{#text}};
}

.quick-btn {
    background-color: {{rgba:text:0.08}};
    background-image: none;
    border: 1px solid {{rgba:text:0.12}};
    border-radius: 10px;
    box-shadow: none;
    color: {{#text}};
    padding: 5px 11px;
    font-size: 12px;
    font-weight: 600;
}

.quick-btn:hover {
    background-color: {{rgba:text:0.16}};
}

.quick-btn.primary {
    background-color: {{rgba:accent:0.28}};
    border-color: {{rgba:accent:0.6}};
    color: {{#text}};
}

.quick-btn.primary:hover {
    background-color: {{rgba:accent:0.44}};
}

.quick-foot-btn {
    background-color: transparent;
    background-image: none;
    border: 1px solid {{rgba:text:0.12}};
    border-radius: 12px;
    box-shadow: none;
    color: {{#subtext}};
    padding: 8px 12px;
    font-size: 12.5px;
    font-weight: 600;
    margin-top: 2px;
}

.quick-foot-btn:hover {
    background-color: {{rgba:text:0.10}};
    color: {{#text}};
}

.quick-entry {
    background-color: {{rgba:crust:0.55}};
    border: 1px solid {{rgba:text:0.14}};
    border-radius: 10px;
    color: {{#text}};
    padding: 6px 10px;
    min-height: 20px;
}

.quick-entry:focus {
    border-color: {{rgba:accent:0.7}};
}

.quick-slider {
    padding: 2px 4px;
    color: {{#subtext}};
}

.quick-slider trough {
    background-color: {{rgba:text:0.14}};
    border-radius: 999px;
    min-height: 5px;
}

.quick-slider highlight {
    background-color: {{#accent}};
    border-radius: 999px;
}

.quick-slider slider {
    background-color: {{#text}};
    border: none;
    border-radius: 999px;
    min-width: 15px;
    min-height: 15px;
}

.quick-battery-bar trough {
    background-color: {{rgba:text:0.12}};
    border-radius: 999px;
    min-height: 8px;
}

.quick-battery-bar progress {
    background-color: {{#accent}};
    border-radius: 999px;
    min-height: 8px;
}

.quick-profiles {
    padding: 2px 0;
}

.quick-power-grid {
    margin-top: 2px;
}

.quick-tile {
    background-color: {{rgba:surface0:0.65}};
    background-image: none;
    border: 1px solid {{rgba:text:0.10}};
    border-radius: 16px;
    box-shadow: none;
    color: {{#text}};
    padding: 14px 8px;
    min-height: 20px;
}

.quick-tile:hover {
    background-color: {{rgba:accent:0.22}};
    border-color: {{rgba:accent:0.5}};
}

.quick-tile.warn:hover {
    background-color: {{rgba:red:0.28}};
    border-color: {{rgba:red:0.6}};
}

.quick-tile-label {
    font-size: 12px;
    font-weight: 600;
    color: {{#text}};
}

