# Canonical home for shared user configuration files.
system_config_dir = "~/.config/dotfiles"
dotfiles_repo = "https://github.com/yankli0/dotfiles.git"
dotfiles_repo_dir = "~/.config/dotfiles-repo"

# shell setup
shell_packages = [
    "zsh",
    "eza",
    "ripgrep",
    "bat",
    "btop",
    "fzf",
    "zoxide",
    "fastfetch",
    "tmux",
    "git",
    "zsh-autosuggestions",
    "zsh-syntax-highlighting",
]

default_shell = "zsh"

# env setup (system runtime/linker deps for mise-managed tools like Node and Rust)
env_packages = [
    "libatomic",
    "gcc",
]

# Keep the desktop/keyring-provided SSH agent unless a group or host overrides this.
ssh_agent = {"source": "system", "vault": "", "keyring": "dbus", "socket": ""}

# Optional per-host desktop configuration (COSMIC theme bundle, Ghostty theme).
desktop = None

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
