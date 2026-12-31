from pyinfra import host
from pyinfra.operations import dnf

from operations import flatpak

dnf.packages(name="Install Flatpak", packages=["flatpak"], _sudo=True)

if apps := host.data.flatpak_apps:
    flatpak.remote(name="Add Flathub for the current user", remote="flathub")
    flatpak.packages(
        name="Install desktop applications from Flathub",
        packages=apps,
        remote="flathub",
        user=True,
    )

for app_id, url in host.data.flatpak_refs.items():
    flatpak.ref(name=f"Install {app_id} from its Flatpak reference", app_id=app_id, ref=url)
