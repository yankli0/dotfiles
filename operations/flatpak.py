from pyinfra import host
from pyinfra.api import FactBase, QuoteString, StringCommand, deploy, operation
from pyinfra.facts.flatpak import FlatpakPackages
from pyinfra.operations import dnf, flatpak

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
    remotes = host.get_fact(FlatpakUserRemotes)
    if remote in remotes:
        host.noop(f"flatpak remote {remote} already exists")
        return

    yield StringCommand(
        "flatpak", "remote-add", "--user", "--if-not-exists", QuoteString(remote), QuoteString(url)
    )


@operation()
def install_ref(app_id: str, ref: str):
    """Install a user Flatpak app from a .flatpakref URL if missing."""
    installed = host.get_fact(FlatpakPackages, user=True)
    if app_id in installed:
        host.noop(f"flatpak app {app_id} is already installed")
        return

    yield StringCommand("flatpak", "install", "--user", "--noninteractive", QuoteString(ref))


@deploy("Install Flatpak applications")
def install(apps: list[str], refs: dict[str, str]):
    dnf.packages(name="Install Flatpak", packages=["flatpak"], _sudo=True)
    if apps:
        add_remote(name="Ensure Flathub user remote")
        flatpak.packages(
            name="Install Flathub applications", packages=apps, remote="flathub", user=True
        )
    for app_id, url in refs.items():
        install_ref(name=f"Install {app_id}", app_id=app_id, ref=url)
