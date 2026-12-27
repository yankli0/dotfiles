from pyinfra import host
from pyinfra.operations import dnf

from infra.operations.flatpak import install_apps as flatpak_install_apps

dnf.packages(
    name="Install Flatpak package manager",
    packages=["flatpak"],
    _sudo=True,
)

flatpak_install_apps(apps=host.data.flatpak_apps)
