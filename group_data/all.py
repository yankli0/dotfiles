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
    "jq",
    "just",
]

# Core tools, runtime / linker deps for mise-managed tools & virtualization
system_packages = [
    "git",
    "libatomic",
    "gcc",
    "qemu-kvm",
]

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
