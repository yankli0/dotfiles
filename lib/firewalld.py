"""Manage individual rules without reloading firewalld."""

from shlex import quote

from pyinfra import host, logger
from pyinfra.api import OperationError, operation
from pyinfra.facts.server import Command
from pyinfra.facts.systemd import SystemdStatus


def _rule(kind: str, value: str, zone: str | None, present: bool):
    services = host.get_fact(SystemdStatus, services="firewalld.service")
    if "firewalld.service" not in services:
        raise OperationError("Could not determine firewalld service state")
    if not services["firewalld.service"]:
        logger.warning(f"Firewalld inactive. Skipped {kind} {value}")
        return

    if zone is None:
        zone = host.get_fact(Command, command="firewall-cmd --get-default-zone")
    if not zone:
        raise OperationError("No firewalld zone selected")

    firewall = f"firewall-cmd --zone={quote(zone)}"
    if present and not host.get_fact(Command, command=f"{firewall} --list-interfaces"):
        raise OperationError(f"Check interface assignments before opening {value} in {zone}")

    # Compare each rule set independently. A reload would discard unrelated runtime rules.
    action = "add" if present else "remove"
    for command in (f"{firewall} --permanent", firewall):
        rules = host.get_fact(Command, command=f"{command} --list-{kind}s") or ""
        installed = value in rules.split()
        if installed != present:
            yield f"{command} --{action}-{kind}={quote(value)}"


@operation()
def service(service: str, zone: str | None = None, present: bool = True):
    """Manage a named service in one zone."""
    yield from _rule("service", service, zone, present)


@operation()
def port(port: int, protocol: str, zone: str | None = None, present: bool = True):
    """Manage a single TCP or UDP port in one zone."""
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("Port must be an integer from 1 to 65535")
    if protocol not in {"tcp", "udp"}:
        raise ValueError("Protocol must be tcp or udp")
    yield from _rule("port", f"{port}/{protocol}", zone, present)
