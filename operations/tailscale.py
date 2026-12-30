import json

from pyinfra import host
from pyinfra.api import FactBase, StringCommand, deploy, operation
from pyinfra.operations import dnf, systemd

REPO_URL = "https://pkgs.tailscale.com/stable/fedora/tailscale.repo"


def _parse_json(output: list[str]) -> dict:
    try:
        return json.loads("\n".join(output) or "{}")
    except json.JSONDecodeError:
        return {}


class TailscaleServeStatus(FactBase[dict]):
    default = dict

    def requires_command(self) -> str:
        return "tailscale"

    def command(self) -> str:
        return "tailscale serve status --json 2>/dev/null || echo '{}'"

    def process(self, output: list[str]) -> dict:
        return _parse_json(output)


class TailscaleBackendState(FactBase[str]):
    """Running, NeedsLogin, Stopped, … (empty if tailscale is missing)."""

    default = str

    def requires_command(self) -> str:
        return "tailscale"

    def command(self) -> str:
        return "tailscale status --json 2>/dev/null || echo '{}'"

    def process(self, output: list[str]) -> str:
        return _parse_json(output).get("BackendState", "")


@deploy("Install Tailscale")
def install():
    dnf.repo(name="Add the Tailscale repository", src=REPO_URL, _sudo=True)
    dnf.packages(name="Install Tailscale", packages=["tailscale"], _sudo=True)
    systemd.service(
        name="Enable and start tailscaled",
        service="tailscaled.service",
        running=True,
        enabled=True,
        _sudo=True,
    )


@operation()
def serve(https_port: int, target: int | str):
    """Expose a local port or target over Tailscale Serve."""
    state = host.get_fact(TailscaleBackendState, _sudo=True)
    if state != "Running":
        host.noop(
            f"tailscale not logged in ({state or 'not installed'}); run `sudo tailscale up` first"
        )
        return

    status = host.get_fact(TailscaleServeStatus, _sudo=True) or {}
    if str(https_port) in (status.get("TCP") or {}):
        host.noop(f"tailscale serve already exposes HTTPS port {https_port}")
        return

    yield StringCommand(
        "timeout", "15", "tailscale", "serve", "--bg", f"--https={https_port}", str(target)
    )


@deploy("Configure Tailscale Serve")
def serve_all(services: dict[str, dict]):
    """Expose every service in `services` ({name: {https_port, target}})."""
    for service_name, cfg in services.items():
        serve(
            name=f"Expose {service_name} via Tailscale Serve",
            https_port=cfg["https_port"],
            target=cfg["target"],
            _sudo=True,
        )
