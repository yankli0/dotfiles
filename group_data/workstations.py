# Workstation defaults (desktop machines)
# Bitwarden Desktop SSH agent socket (workstation helper only; unrelated to dotfiles secrets).
ssh_agents = [
    {"socket": ".var/app/com.bitwarden.desktop/data/.bitwarden-ssh-agent.sock"},
]

# Flatpak applications (plain IDs install from Flathub; dicts install from .flatpakref)
flatpak_apps = [
    # Desktop apps
    "com.bitwarden.desktop",
    "com.discordapp.Discord",
    "app.zen_browser.zen",
    "org.libreoffice.LibreOffice",
    "com.spotify.Client",
    "org.telegram.desktop",
    "org.chromium.Chromium",
    {
        "id": "io.github.nolight132.sonora",
        "ref": "https://sonorahq.github.io/sonora/sonora.flatpakref",
    },
    # Games
    "com.valvesoftware.Steam",
    "com.heroicgameslauncher.hgl",
]
