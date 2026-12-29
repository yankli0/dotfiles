from pyinfra import host
from pyinfra.api import FactBase, QuoteString, StringCommand, deploy, operation
from pyinfra.facts.flatpak import FlatpakPackages
from pyinfra.operations import flatpak

FLATHUB_URL = "https://dl.flathub.org/repo/flathub.flatpakrepo"


class FlatpakUserRemotes(FactBase[set[str]]):
    default = set

    def requires_command(self) -> str:
        return "flatpak"

    def command(self) -> str:
        return "flatpak remotes --user --columns=name"

    def process(self, output: list[str]) -> set[str]:
        return {line.strip() for line in output if line.strip()}


@operation()
def add_remote(remote: str = "flathub", url: str = FLATHUB_URL):
    """Ensure a user Flatpak remote is configured."""
    remotes = host.get_fact(FlatpakUserRemotes) or set()
    if remote in remotes:
        host.noop(f"flatpak remote {remote} already exists")
        return

    yield StringCommand(
        "flatpak", "remote-add", "--user", "--if-not-exists", QuoteString(remote), QuoteString(url)
    )


@operation()
def install_ref(app_id: str, ref: str):
    """Install a user Flatpak app from a .flatpakref URL if missing."""
    installed = host.get_fact(FlatpakPackages, user=True) or {}
    if app_id in installed:
        host.noop(f"flatpak app {app_id} is already installed")
        return

    yield StringCommand("flatpak", "install", "--user", "--noninteractive", QuoteString(ref))


@deploy("Install Flatpak applications")
def install_apps(apps: list[str | dict[str, str]]):
    """Install user Flatpak apps from Flathub (plain IDs) or .flatpakref dicts."""
    flathub_ids = [app for app in apps if isinstance(app, str)]
    ref_apps = [app for app in apps if isinstance(app, dict)]

    if flathub_ids:
        add_remote(name="Ensure Flathub user remote")
        flatpak.packages(
            name="Install Flathub applications",
            packages=flathub_ids,
            remote="flathub",
            user=True,
        )

    for app in ref_apps:
        install_ref(
            name=f"Install {app['id']} from flatpakref",
            app_id=app["id"],
            ref=app["ref"],
        )
