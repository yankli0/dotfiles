from pyinfra import host
from pyinfra.operations import dnf

from operations import flatpak

# Flatpak and Flathub setup
dnf.packages(name="Install Flatpak", packages=["flatpak"], _sudo=True)

if host.data.flatpak_apps:
    flatpak.remote(name="Add Flathub for the current user", remote="flathub")

# User applications
flatpak.packages(
    name="Install desktop applications from Flathub and Flatpak references",
    packages=host.data.flatpak_apps,
    refs=host.data.flatpak_refs,
    remote="flathub",
    user=True,
)
