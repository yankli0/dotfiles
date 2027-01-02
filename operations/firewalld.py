from shlex import quote

from pyinfra import host
from pyinfra.api import operation
from pyinfra.facts.server import Command, Which


def _running() -> bool:
    if not host.get_fact(Which, "firewall-cmd"):
        return False

    status = host.get_fact(
        Command, command="firewall-cmd --state 2>&1", _success_exit_codes=[0, 252]
    )
    if status not in {"running", "not running"}:
        raise ValueError(f"Unexpected firewalld status: {status}")
    return status == "running"


@operation()
def service(service: str):
    if not _running():
        host.noop("firewalld is inactive")
        return

    for command in ("firewall-cmd --permanent", "firewall-cmd"):
        services = host.get_fact(Command, command=f"{command} --list-services")
        if service not in (services or "").split():
            yield f"{command} --add-service={quote(service)}"
