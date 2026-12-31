from pyinfra import host

from operations import flatpak

flatpak.packages(apps=host.data.flatpak_apps, refs=host.data.flatpak_refs)
