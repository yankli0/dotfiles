from pyinfra import host
from pyinfra.api import FactBase, StringCommand, operation


class SyncthingInsecureHostCheck(FactBase[bool]):
    default = bool

    def requires_command(self) -> str:
        return "syncthing"

    def command(self) -> str:
        return "syncthing cli config gui insecure-skip-host-check get 2>/dev/null || echo false"

    def process(self, output: list[str]) -> bool:
        return bool(output and output[0].strip().lower() == "true")


@operation()
def allow_tailscale_host():
    """Allow Syncthing GUI access via Tailscale hostname if not already enabled."""
    if host.get_fact(SyncthingInsecureHostCheck):
        host.noop("syncthing insecure-skip-host-check is already enabled")
        return

    yield StringCommand(
        "syncthing", "cli", "config", "gui", "insecure-skip-host-check", "set", "true"
    )
