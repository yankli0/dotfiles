# Canonical home for shared user configuration files.
system_config_dir = "~/.config/dotfiles"
dotfiles_repo = "https://github.com/yankli0/dotfiles.git"
dotfiles_repo_dir = "~/.config/dotfiles-repo"
dotfiles_repo_pull = True
linger = False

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

# Keep the desktop/keyring-provided SSH agent unless a host overrides this.
ssh_agent = {"source": "system"}

# Optional per-host desktop configuration (e.g. COSMIC theme bundle).
desktop = None

# Syncthing GUI exposure over Tailscale Serve (https://<host>.<tailnet>.ts.net:<port>)
syncthing_tailscale_serve = True
syncthing_tailscale_port = 8384

# git setup
git_config = {
    "user.name": "Yaroslav Ustinov",
    "user.email": "y.ustinov2004@gmail.com",
    "init.defaultBranch": "main",
    "pull.rebase": "true",
    "fetch.prune": "true",
    "url.git@github.com:.pushInsteadOf": "https://github.com/",
}

# Flatpak applications
client_flatpak_apps = [
    {"name": "Discord", "id": "com.discordapp.Discord"},
    {"name": "Zen Browser", "id": "app.zen_browser.zen"},
    {"name": "LibreOffice", "id": "org.libreoffice.LibreOffice"},
    {"name": "Spotify", "id": "com.spotify.Client"},
    {"name": "Telegram", "id": "org.telegram.desktop"},
    {"name": "Chromium", "id": "org.chromium.Chromium"},
    {
        "name": "Sonora",
        "id": "io.github.nolight132.sonora",
        "ref": "https://sonorahq.github.io/sonora/sonora.flatpakref",
    },
    {"name": "Proton Pass", "id": "me.proton.Pass"},
]

games_flatpak_apps = [
    {"name": "Steam", "id": "com.valvesoftware.Steam"},
    {"name": "Epic Games (via Heroic Launcher)", "id": "com.heroicgameslauncher.hgl"},
]
