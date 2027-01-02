from pyinfra import host
from pyinfra.operations import dnf

from lib import flatpak

apps = host.data.flatpak_apps
refs = host.data.flatpak_refs
if refs.keys() & set(apps):
    raise ValueError("Specify each Flatpak ID in either apps or refs")

dnf.packages(name="Install Flatpak", packages=["flatpak"], _sudo=True)

if apps:
    flatpak.remote(
        name="Add Flathub for the current user",
        remote="flathub",
        url="https://dl.flathub.org/repo/flathub.flatpakrepo",
    )
    flatpak.packages(
        name="Install Flathub applications", packages=apps, remote="flathub", user=True
    )

if refs:
    flatpak.references(name="Install direct Flatpak references", refs=refs)
