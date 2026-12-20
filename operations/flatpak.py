import shlex

from pyinfra.api import operation

FLATHUB_URL = "https://dl.flathub.org/repo/flathub.flatpakrepo"


@operation()
def install_apps(apps):
    """Install the configured Flatpak applications for the current user."""
    yield f"flatpak remote-add --user --if-not-exists flathub {shlex.quote(FLATHUB_URL)}"

    for app in apps:
        app_id = shlex.quote(app["id"])
        source = shlex.quote(app["ref"]) if "ref" in app else f"flathub {app_id}"
        yield (
            f"flatpak info --user {app_id} >/dev/null 2>&1 "
            f"|| flatpak install --user --assumeyes {source}"
        )
