#!/usr/bin/env bash
# Start the first polkit authentication agent that is installed.
# Without an agent, apps cannot ask for your password (for example to install
# updates or mount a disk). install.sh installs hyprpolkitagent by default.

for agent in \
    /usr/lib/hyprpolkitagent/hyprpolkitagent \
    /usr/libexec/hyprpolkitagent \
    /usr/lib/polkit-gnome/polkit-gnome-authentication-agent-1 \
    /usr/libexec/polkit-gnome-authentication-agent-1 \
    /usr/lib/polkit-kde-authentication-agent-1 \
    /usr/libexec/polkit-kde-authentication-agent-1; do
    if [ -x "$agent" ]; then
        exec "$agent"
    fi
done

for name in hyprpolkitagent polkit-gnome-authentication-agent-1 polkit-kde-authentication-agent-1 lxqt-policykit-agent; do
    if command -v "$name" >/dev/null 2>&1; then
        exec "$name"
    fi
done

# no agent found: the session still works, only password prompts are missing
exit 0
