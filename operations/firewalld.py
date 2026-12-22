import shlex

from pyinfra import host
from pyinfra.api import FactBase, operation


class FirewalldServices(FactBase[set[str] | None]):
    def requires_command(self) -> str:
        return "firewall-cmd"

    def command(self) -> str:
        return (
            "firewall-cmd --state 2>/dev/null"
            " && firewall-cmd --permanent --list-services 2>/dev/null"
            " || true"
        )

    def process(self, output: list[str]) -> set[str] | None:
        if not output or output[0].strip() != "running":
            return None
        return set(" ".join(output[1:]).split())


@operation()
def allow_service(service: str):
    """Allow a permanent firewalld service if firewalld is running."""
    services = host.get_fact(FirewalldServices)
    if services is None or service in services:
        return

    yield f"firewall-cmd --permanent --add-service={shlex.quote(service)}"
    yield "firewall-cmd --reload"
