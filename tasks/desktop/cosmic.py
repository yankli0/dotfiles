from pyinfra import host
from pyinfra.operations import dnf

from operations import cosmic, flatpak

dnf.packages(
    name="Install Flatpak package manager",
    packages=["flatpak"],
    _sudo=True,
)

flatpak.add_remote(
    name="Ensure COSMIC Flatpak user remote",
    remote="cosmic",
    url="https://apt.pop-os.org/cosmic/cosmic.flatpakrepo",
)

if theme := (host.data.desktop.get("cosmic") or {}).get("theme"):
    cosmic.configure(
        theme=theme,
        bundle_dir=f"files/cosmic-themes/{theme}",
    )
