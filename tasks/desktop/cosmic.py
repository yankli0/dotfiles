from pyinfra import host
from pyinfra.operations import dnf

from operations import cosmic, flatpak

# COSMIC Flatpak remote
dnf.packages(
    name="Install Flatpak package manager",
    packages=["flatpak"],
    _sudo=True,
)

flatpak.remote(
    name="Ensure COSMIC Flatpak user remote",
    remote="cosmic",
    url="https://apt.pop-os.org/cosmic/cosmic.flatpakrepo",
)

# Optional theme bundle
if theme := (host.data.desktop.get("cosmic") or {}).get("theme"):
    cosmic.theme(theme=theme)
