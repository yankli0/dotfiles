import shlex

from pyinfra.api import operation

FLATHUB_URL = "https://dl.flathub.org/repo/flathub.flatpakrepo"


@operation()
def install_apps(apps):
    """Install the configured applications from the user's Flathub remote."""
    yield (f"flatpak remote-add --user --if-not-exists flathub {shlex.quote(FLATHUB_URL)}")

    for app in apps:
        app_id = shlex.quote(app["id"])
        yield (
            f"flatpak info --user {app_id} >/dev/null 2>&1 "
            f"|| flatpak install --user --assumeyes flathub {app_id}"
        )
