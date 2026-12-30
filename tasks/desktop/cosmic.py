from pyinfra import host
from pyinfra.operations import dnf

from operations.cosmic import install_theme_bundle
from operations.flatpak import add_remote

COSMIC_FLATPAK_URL = "https://apt.pop-os.org/cosmic/cosmic.flatpakrepo"

dnf.packages(
    name="Install Flatpak package manager",
    packages=["flatpak"],
    _sudo=True,
)

add_remote(
    name="Ensure COSMIC Flatpak user remote",
    remote="cosmic",
    url=COSMIC_FLATPAK_URL,
)

if theme := (host.data.desktop.get("cosmic") or {}).get("theme"):
    install_theme_bundle(
        theme=theme,
        bundle_dir=f"files/cosmic-themes/{theme}",
    )
