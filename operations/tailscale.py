"""Manage private Tailscale HTTPS routes."""

from pyinfra import host, state
from pyinfra.api import OperationError, QuoteString, StringCommand, operation
from pyinfra.facts.server import Which

from facts.tailscale import TailscaleServe, TailscaleStatus

REPO_URL = "https://pkgs.tailscale.com/stable/fedora/tailscale.repo"


@operation()
def serve(https_port: int, target: int):
    """Manage only the root handler of the named HTTPS endpoint."""
    hostname = _hostname()
    if hostname is None:
        return

    endpoint = f"{hostname}:{https_port}"
    url = f"http://127.0.0.1:{target}"

    # Check exposure and port ownership before accepting even an unchanged route.
    routes = host.get_fact(TailscaleServe)
    current = _private_root_proxy(routes, endpoint, https_port)

    if current.removesuffix("/") == url:
        host.noop(f"{endpoint} already serves the desired target")
        return

    yield StringCommand(
        "timeout 15 tailscale serve --bg", f"--https={https_port}", QuoteString(url)
    )


def _hostname() -> str | None:
    if not state.is_executing and not host.get_fact(Which, "tailscale"):
        host.noop("Tailscale is not installed yet")
        return None

    status = host.get_fact(TailscaleStatus)

    match status["BackendState"]:
        case "Running":
            return status["Self"]["DNSName"].rstrip(".")
        case "NeedsLogin" | "Stopped" | "NeedsMachineAuth" as pending:
            host.noop(f"Tailscale reports {pending}. Finish setup and rerun network")
            return None
        case backend:
            raise OperationError(f"Unexpected Tailscale state: {backend}")


def _private_root_proxy(status: dict, endpoint: str, port: int) -> str:
    if status.get("AllowFunnel", {}).get(endpoint):
        raise OperationError(f"Refusing to publish {endpoint} through public Funnel")

    listener = status.get("TCP", {}).get(str(port))
    if listener is None:
        return ""
    if not listener.get("HTTPS"):
        raise OperationError(f"Port {port} is already in use by another listener")

    site = status.get("Web", {}).get(endpoint, {})
    root = site.get("Handlers", {}).get("/", {})
    return root.get("Proxy", "")
