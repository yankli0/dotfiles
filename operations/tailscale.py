import json
from shlex import quote

from pyinfra import host
from pyinfra.api import FactBase, deploy, operation
from pyinfra.operations import dnf, systemd

REPO_URL = "https://pkgs.tailscale.com/stable/fedora/tailscale.repo"


class Status(FactBase[dict]):
    def requires_command(self) -> str:
        return "tailscale"

    def command(self) -> str:
        return "tailscale status --json"

    def process(self, output: list[str]) -> dict:
        status = json.loads("\n".join(output))
        if not isinstance(status, dict):
            raise ValueError("Unexpected Tailscale status")
        return status


class ServeStatus(Status):
    def command(self) -> str:
        return "tailscale serve status --json"

    def process(self, output: list[str]) -> dict:
        # A successful query may return JSON null before the first route exists.
        if output == ["null"]:
            return {}
        return super().process(output)


@deploy("Install Tailscale")
def install():
    dnf.repo(name="Add the Tailscale repository", src=REPO_URL, _sudo=True)
    dnf.packages(name="Install Tailscale", packages=["tailscale"], _sudo=True)


@deploy("Enable Tailscale")
def enable():
    systemd.service(
        name="Enable and start tailscaled",
        service="tailscaled.service",
        running=True,
        enabled=True,
        _sudo=True,
    )


def _matches(status: dict, endpoint: str, port: int, target: str) -> bool:
    if status.get("AllowFunnel", {}).get(endpoint):
        raise RuntimeError(f"Refusing to publish {endpoint} through public Funnel")
    tcp = status.get("TCP", {}).get(str(port))
    if tcp is None:
        return False
    if not tcp.get("HTTPS"):
        raise RuntimeError(f"Port {port} is already in use by another listener")
    handlers = status.get("Web", {}).get(endpoint, {}).get("Handlers", {})
    proxy = handlers.get("/", {}).get("Proxy", "")
    return proxy.removesuffix("/") == target.removesuffix("/")


@operation()
def configure(https_port: int, target: int | str):
    """Own only the root handler for the specified HTTPS endpoint."""
    status = host.get_fact(Status)
    if status is None or status["BackendState"] in {"NeedsLogin", "Stopped", "NeedsMachineAuth"}:
        host.noop("Finish Tailscale setup manually and rerun network")
        return
    if status["BackendState"] != "Running":
        raise RuntimeError("Tailscale is not ready")
    name = status["Self"]["DNSName"].rstrip(".")
    endpoint = f"{name}:{https_port}"
    desired = f"http://127.0.0.1:{target}" if isinstance(target, int) else target
    current = host.get_fact(ServeStatus)
    if current is None:
        raise RuntimeError("Cannot determine Tailscale Serve status")
    if _matches(current, endpoint, https_port, desired):
        host.noop(f"{endpoint} already serves the desired target")
        return
    yield f"timeout 15 tailscale serve --bg --https={https_port} {quote(desired)}"
