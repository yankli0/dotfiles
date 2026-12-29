from pyinfra import host
from pyinfra.api import deploy
from pyinfra.operations import dnf

from core.operations.flatpak import install_apps as flatpak_install_apps


@deploy("Desktop apps")
def apply():
    dnf.packages(
        name="Install Flatpak package manager",
        packages=["flatpak"],
        _sudo=True,
    )

    flatpak_install_apps(apps=host.data.flatpak_apps)
