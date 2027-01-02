from pyinfra import host
from pyinfra.api import QuoteString, StringCommand, operation
from pyinfra.facts.flatpak import FlatpakPackages
from pyinfra.facts.server import Command, Which
from pyinfra.operations.flatpak import packages as packages


@operation()
def remote(remote: str, url: str):
    """Register a missing user remote without modifying an existing one."""
    if host.get_fact(Which, "flatpak"):
        remotes = host.get_fact(Command, command="flatpak remotes --user --columns=name")
        if remote in (remotes or "").splitlines():
            return

    yield StringCommand(
        "flatpak remote-add --user --if-not-exists", QuoteString(remote), QuoteString(url)
    )


@operation()
def references(refs: dict[str, str]):
    """Install missing user applications from direct .flatpakref URLs."""
    installed = host.get_fact(FlatpakPackages, user=True)
    for app_id, url in refs.items():
        if app_id not in installed:
            yield StringCommand("flatpak install --user --noninteractive", QuoteString(url))
