# System
system_packages = [
    "git",
    "qemu-kvm",
]

git_config = {
    "user.name": "Yaroslav Ustinov",
    "user.email": "y.ustinov2004@gmail.com",
    "init.defaultBranch": "main",
    "pull.rebase": "true",
    "fetch.prune": "true",
}

# Shell
shell_packages = [
    "zsh",
    "zsh-autosuggestions",
    "zsh-syntax-highlighting",
    "tmux",
    # Editors
    "nano",
    "neovim",
    "vim",
    # CLI utilities
    "bat",
    "btop",
    "eza",
    "fastfetch",
    "fzf",
    "jq",
    "just",
    "ripgrep",
    "zoxide",
]

# Network
syncthing_https_port = 8384
# Preserve the existing default zone unless a host explicitly overrides it.
syncthing_zone = None
