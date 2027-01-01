"""Extend native Flatpak packages with user remotes and .flatpakref installs."""

from pyinfra import host
from pyinfra.api import FactBase, QuoteString, StringCommand, operation
from pyinfra.facts.flatpak import FlatpakPackages
from pyinfra.operations import flatpak as native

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
def remote(remote: str = "flathub", url: str = FLATHUB_URL):
    """Ensure a user Flatpak remote is configured."""
    remotes = host.get_fact(FlatpakUserRemotes)
    if remote in remotes:
        host.noop(f"flatpak remote {remote} already exists")
        return

    yield StringCommand(
        "flatpak", "remote-add", "--user", "--if-not-exists", QuoteString(remote), QuoteString(url)
    )


@operation()
def ref(app_id: str, ref: str, *, user: bool = True):
    """Install a Flatpak app from a .flatpakref URL if missing."""
    yield from _install_refs({app_id: ref}, user)


def _install_refs(refs: dict[str, str], user: bool):
    installed = set(host.get_fact(FlatpakPackages, user=user))
    scope = "--user" if user else "--system"
    for app_id, url in refs.items():
        if app_id in installed:
            host.noop(f"flatpak app {app_id} is already installed")
            continue
        yield StringCommand("flatpak", "install", scope, "--noninteractive", QuoteString(url))


@operation()
def packages(
    packages: str | list[str] | None = None,
    remote: str | None = None,
    present: bool = True,
    user: bool = False,
    *,
    refs: dict[str, str] | None = None,
):
    """Manage native Flatpak IDs and optional app ID to .flatpakref URL mappings.

    The remote applies only to ordinary IDs. Both sources share the installation
    scope. Removal uses installed IDs and never downloads reference files.
    """
    if refs:
        ids = [packages] if isinstance(packages, str) else packages or []
        if refs.keys() & set(ids):
            raise ValueError("Specify each Flatpak ID in either packages or refs")
        if not present:
            packages = [*ids, *refs]

    yield from native.packages._inner(packages=packages, remote=remote, present=present, user=user)
    if present and refs:
        yield from _install_refs(refs, user)
