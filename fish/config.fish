# Pixelated Heaven · fish shell config (CachyOS and most Arch users use fish).
# Started from ~/.config/fish/config.fish. Works for any user.
# install.sh moves an existing config.fish to config.fish.bak-<date>.
# Docs: https://fishshell.com/docs/current/

if status is-interactive
    set -g fish_greeting ""

    # starship prompt (the same clean look as the bash prompt)
    if command -q starship
        starship init fish | source
    end

    # friendly aliases
    if command -q eza
        alias ls 'eza --icons --group-directories-first'
        alias ll 'eza -lah --icons --group-directories-first --git'
    else
        alias ll 'ls -lah --color=auto'
    end
    alias la 'ls -A'
    alias .. 'cd ..'
    alias ... 'cd ../..'
    alias gs 'git status'
    alias ga 'git add'
    alias gc 'git commit -m'
    alias gp 'git push'
    alias gl 'git log --oneline --graph --decorate -15'

    # pixaven shortcuts
    alias settings '$HOME/.config/hypr/scripts/settings.sh'
    alias launcher '$HOME/.config/hypr/scripts/launcher.sh'
    alias sysupdate 'sudo pacman -Syu'

    # fastfetch with the pixaven logo (config: ~/.config/fastfetch/config.jsonc)
    if command -q fastfetch
        alias ff 'fastfetch'
        # show it once on a login shell (TTY login), like CachyOS does
        if status is-login
            fastfetch
        end
    end

    # time / tools
    set -gx EDITOR nano
    set -gx VISUAL nano

    # no core dumps in the home folder
    ulimit -c 0 2>/dev/null
end
