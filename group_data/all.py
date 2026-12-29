chezmoi_source_dir = "~/.local/share/dotfiles-source"

default_shell = {
    "name": "zsh",
    "plugins": [
        "zsh-autosuggestions",
        "zsh-syntax-highlighting",
    ],
}

# Interactive terminal apps
shell_apps = [
    "neovim",
    "vim",
    "nano",
    "tmux",
    "btop",
    "fastfetch",
]

# CLI utilities & developer tools
shell_tools = [
    "eza",
    "ripgrep",
    "bat",
    "fzf",
    "zoxide",
    "git",
    "jq",
    "just",
]

# Runtime / linker deps for mise-managed tools & virtualization
system_packages = [
    "libatomic",
    "gcc",
    "qemu-kvm",
]

# Extra SSH agents configured on top of the system default (list of provider dicts).
extra_ssh_agents = []

# Services exposed over Tailscale Serve: {name: {"https_port": ..., "target": ...}}
tailscale_serve = {
    "syncthing": {"https_port": 8384, "target": 8384},
}

# git setup
git_config = {
    "user.name": "Yaroslav Ustinov",
    "user.email": "y.ustinov2004@gmail.com",
    "init.defaultBranch": "main",
    "pull.rebase": "true",
    "fetch.prune": "true",
    "url.git@github.com:.pushInsteadOf": "https://github.com/",
}
