shell_packages = [
    "zsh",
    "zsh-autosuggestions",
    "zsh-syntax-highlighting",
    "neovim",
    "vim",
    "nano",
    "tmux",
    "btop",
    "fastfetch",
    # CLI utilities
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
    "syncthing": {"https_port": 8384, "target": 18384},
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
