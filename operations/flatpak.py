"""Extend native Flatpak packages with user remotes and .flatpakref installs."""

from pyinfra import host
from pyinfra.api import OperationError, QuoteString, StringCommand, operation
from pyinfra.facts.flatpak import FlatpakPackages
from pyinfra.operations import flatpak as native

from facts.flatpak import FlatpakUserRemotes

FLATHUB_URL = "https://dl.flathub.org/repo/flathub.flatpakrepo"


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
def packages(packages: list[str], *, refs: dict[str, str]):
    """Install user applications from Flathub and direct .flatpakref URLs."""
    if refs.keys() & packages:
        raise OperationError("Specify each Flatpak ID in either packages or refs")

    yield from native.packages._inner(packages=packages or None, remote="flathub", user=True)

    installed = set(host.get_fact(FlatpakPackages, user=True)) if refs else set()

    for app_id, url in refs.items():
        if app_id not in installed:
            yield StringCommand(
                "flatpak", "install", "--user", "--noninteractive", QuoteString(url)
            )
