"""Add private HTTPS routes without replacing another service."""

import json

from pyinfra import host, state
from pyinfra.api import OperationError, operation
from pyinfra.facts.server import Command, Which


def _hostname() -> str | None:
    status = json.loads(host.get_fact(Command, command="tailscale status --json"))
    match status["BackendState"]:
        case "Running":
            return status["Self"]["DNSName"].rstrip(".")
        case "NeedsLogin" | "Stopped" | "NeedsMachineAuth":
            host.noop("Finish Tailscale setup before configuring Serve")
            return None
        case other:
            raise OperationError(f"Unexpected Tailscale state: {other}")


def _route_missing(routes: dict | None, hostname: str, port: int, target: str) -> bool:
    """Only an unused private HTTPS root may be claimed."""
    if routes is None:  # First Serve route on this machine.
        return True

    if not isinstance(routes, dict):
        raise OperationError("Unexpected Tailscale Serve configuration")

    endpoint = f"{hostname}:{port}"
    if routes.get("AllowFunnel", {}).get(endpoint):
        raise OperationError(f"Funnel makes {endpoint} public")

    listener = routes.get("TCP", {}).get(str(port))
    if listener is not None and listener.get("HTTPS") is not True:
        raise OperationError(f"Port {port} already has a non-HTTPS listener")

    site = routes.get("Web", {}).get(endpoint, {})
    handlers = site.get("Handlers", {})
    if "/" not in handlers:
        return True
    if handlers["/"].get("Proxy") in (target, target + "/"):
        return False
    raise OperationError(f"Another service owns https://{endpoint}/")


@operation()
def serve(https_port: int, target: int):
    """Serve one loopback port on this machine's private DNS name."""
    if not state.is_executing and not host.get_fact(Which, "tailscale"):
        return

    hostname = _hostname()
    if not hostname:
        return

    url = f"http://127.0.0.1:{target:d}"
    routes = json.loads(host.get_fact(Command, command="tailscale serve status --json"))
    if _route_missing(routes, hostname, https_port, url):
        yield f"timeout 15 tailscale serve --bg --https={https_port:d} {url}"
