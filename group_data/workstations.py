# Workstation defaults (desktop machines)
extra_ssh_agents = [
    {
        "name": "proton_pass",
        "vault": "Dotfiles",
        "keyring": "dbus",
        "socket": ".ssh/proton-pass-agent.sock",
    },
]

# Flatpak applications (plain IDs install from Flathub; dicts install from .flatpakref)
flatpak_apps = [
    # Desktop apps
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
    "me.proton.Pass",
    # Games
    "com.valvesoftware.Steam",
    "com.heroicgameslauncher.hgl",
]
