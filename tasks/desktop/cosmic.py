from pyinfra import host
from pyinfra.operations import dnf

from operations import cosmic, flatpak

# COSMIC Flatpak remote
dnf.packages(name="Install Flatpak", packages=["flatpak"], _sudo=True)

flatpak.remote(
    name="Ensure COSMIC Flatpak user remote",
    remote="cosmic",
    url="https://apt.pop-os.org/cosmic/cosmic.flatpakrepo",
)

# Keyboard and theme
settings = host.data.desktop["cosmic"]

cosmic.keyboard(name="Configure COSMIC keyboard", **settings["keyboard"])

if theme := settings.get("theme"):
    cosmic.theme(name=f"Install COSMIC theme {theme}", theme=theme)
