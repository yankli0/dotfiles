from pyinfra import host
from pyinfra.operations import dnf

from operations.flatpak import install_apps as flatpak_install_apps

dnf.packages(
    name="Install Flatpak package manager",
    packages=["flatpak"],
    _sudo=True,
)

flatpak_install_apps(
    name="Install game launchers from Flathub",
    apps=host.data.games_flatpak_apps,
)
