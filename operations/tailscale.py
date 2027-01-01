import json
from shlex import quote

from pyinfra import host
from pyinfra.api import operation
from pyinfra.facts.server import Command, Which

REPO_URL = "https://pkgs.tailscale.com/stable/fedora/tailscale.repo"


def _hostname() -> str | None:
    if not host.get_fact(Which, "tailscale"):
        host.noop("Tailscale is not installed yet")
        return None

    status = json.loads(host.get_fact(Command, command="tailscale status --json"))
    backend = status["BackendState"]
    if backend in {"NeedsLogin", "Stopped", "NeedsMachineAuth"}:
        host.noop(f"Tailscale reports {backend}. Finish setup and rerun network")
        return None
    if backend != "Running":
        raise RuntimeError(f"Unexpected Tailscale state: {backend}")
    return status["Self"]["DNSName"].rstrip(".")


def _root_proxy(endpoint: str, port: int) -> str:
    status = json.loads(host.get_fact(Command, command="tailscale serve status --json"))
    if status is None:  # JSON null means no routes are configured.
        return ""
    if status.get("AllowFunnel", {}).get(endpoint):
        raise RuntimeError(f"Refusing to publish {endpoint} through public Funnel")

    listener = status.get("TCP", {}).get(str(port))
    if listener is None:
        return ""
    if not listener.get("HTTPS"):
        raise RuntimeError(f"Port {port} is already in use by another listener")

    site = status.get("Web", {}).get(endpoint, {})
    root = site.get("Handlers", {}).get("/", {})
    return root.get("Proxy", "")


@operation()
def serve(https_port: int, target: int | str):
    """Manage only the root handler of the named HTTPS endpoint."""
    hostname = _hostname()
    if hostname is None:
        return

    endpoint = f"{hostname}:{https_port}"
    url = f"http://127.0.0.1:{target}" if isinstance(target, int) else target
    current = _root_proxy(endpoint, https_port)
    if current.removesuffix("/") == url.removesuffix("/"):
        host.noop(f"{endpoint} already serves the desired target")
        return

    yield f"timeout 15 tailscale serve --bg --https={https_port} {quote(url)}"
