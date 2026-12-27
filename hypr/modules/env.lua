-- Environment variables. Docs: https://wiki.hypr.land/configuring/core/environment-variables/

hl.env("XCURSOR_SIZE", "24")
hl.env("HYPRCURSOR_SIZE", "24")

-- Qt / KDE apps
hl.env("QT_QPA_PLATFORM", "wayland;xcb")
hl.env("QT_WAYLAND_DISABLE_WINDOWDECORATION", "1")

-- GTK apps
hl.env("GDK_BACKEND", "wayland,x11,*")

-- Firefox / Thunderbird
hl.env("MOZ_ENABLE_WAYLAND", "1")

-- Electron apps
hl.env("ELECTRON_OZONE_PLATFORM_HINT", "auto")

-- Optional hardening: set ecosystem.enforce_permissions = true in
-- modules/look.lua, then allow the tools this config calls:
--   hl.permission("/usr/(bin|local/bin)/grim", "screencopy", "allow")
--   hl.permission("/usr/(lib|libexec|lib64)/xdg-desktop-portal-hyprland", "screencopy", "allow")
