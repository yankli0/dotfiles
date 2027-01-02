from pyinfra import host
from pyinfra.operations import dnf

from operations import flatpak

# Flatpak and Flathub
dnf.packages(name="Install Flatpak", packages=["flatpak"], _sudo=True)

apps = host.data.flatpak_apps
if apps:
    flatpak.remote(name="Add Flathub for the current user")

# User applications
flatpak.packages(
    name="Install desktop applications from Flathub and Flatpak references",
    packages=apps,
    refs=host.data.flatpak_refs,
)
