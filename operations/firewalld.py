from pyinfra import host
from pyinfra.api import FactBase, QuoteString, StringCommand, operation


class FirewalldServices(FactBase[set[str] | None]):
    def requires_command(self) -> str:
        return "firewall-cmd"

    def command(self) -> str:
        return (
            "firewall-cmd --state 2>/dev/null"
            " && firewall-cmd --permanent --list-services 2>/dev/null || true"
        )

    def process(self, output: list[str]) -> set[str] | None:
        if not output or output[0].strip() != "running":
            return None
        return set(" ".join(output[1:]).split())


@operation()
def allow_service(service: str):
    """Allow a permanent firewalld service if firewalld is running."""
    services = host.get_fact(FirewalldServices)
    if services is None:
        host.noop("firewalld is not running")
        return

    if service in services:
        host.noop(f"firewalld service {service} is already allowed")
        return

    yield StringCommand("firewall-cmd", "--permanent", QuoteString(f"--add-service={service}"))
    yield StringCommand("firewall-cmd", "--reload")
