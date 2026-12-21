import shlex

from pyinfra import host
from pyinfra.api import FactBase, operation

FLATHUB_URL = "https://dl.flathub.org/repo/flathub.flatpakrepo"


class FlatpakUserRemotes(FactBase[set[str]]):
    default = set

    def requires_command(self) -> str:
        return "flatpak"

    def command(self) -> str:
        return "flatpak remotes --user --columns=name"

    def process(self, output: list[str]) -> set[str]:
        return {line.strip() for line in output if line.strip()}


class FlatpakUserApps(FactBase[set[str]]):
    default = set

    def requires_command(self) -> str:
        return "flatpak"

    def command(self) -> str:
        return "flatpak list --user --app --columns=application"

    def process(self, output: list[str]) -> set[str]:
        return {line.strip() for line in output if line.strip()}


@operation()
def install_apps(apps):
    """Install missing configured Flatpak applications for the current user."""
    installed = host.get_fact(FlatpakUserApps) or set()
    missing = [app for app in apps if app["id"] not in installed]
    if not missing:
        return

    remotes = host.get_fact(FlatpakUserRemotes) or set()
    if any("ref" not in app for app in missing) and "flathub" not in remotes:
        yield f"flatpak remote-add --user --if-not-exists flathub {shlex.quote(FLATHUB_URL)}"

    for app in missing:
        source = shlex.quote(app["ref"]) if "ref" in app else f"flathub {shlex.quote(app['id'])}"
        yield f"flatpak install --user --assumeyes {source}"
