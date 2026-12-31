from shlex import quote

from pyinfra import host
from pyinfra.api import FactBase, operation


class FirewalldServices(FactBase[set[str] | None]):
    def requires_command(self) -> str:
        return "firewall-cmd"

    def command(self, permanent: bool) -> str:
        options = "--permanent" if permanent else ""
        return (
            "if firewall-cmd --state; then "
            f"firewall-cmd {options} --list-services; "
            'else code=$?; test "$code" = 252; fi'
        )

    def process(self, output: list[str]) -> set[str] | None:
        if output[0] == "not running":
            return None
        if output[0] != "running":
            raise ValueError("Unexpected firewalld status")
        return set(" ".join(output[1:]).split())


@operation()
def allow_service(service: str):
    for permanent in (True, False):
        services = host.get_fact(FirewalldServices, permanent=permanent)
        if services is None:
            host.noop("firewalld is inactive")
            return
        if service not in services:
            options = "--permanent" if permanent else ""
            yield f"firewall-cmd {options} --add-service={quote(service)}"
