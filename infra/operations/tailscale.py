import json

from pyinfra import host
from pyinfra.api import FactBase, StringCommand, deploy, operation


class TailscaleServeStatus(FactBase[dict]):
    default = dict

    def requires_command(self) -> str:
        return "tailscale"

    def command(self) -> str:
        return "tailscale serve status --json 2>/dev/null || echo '{}'"

    def process(self, output: list[str]) -> dict:
        try:
            return json.loads("\n".join(output) or "{}")
        except json.JSONDecodeError:
            return {}


@operation()
def serve(https_port: int, target: int | str):
    """Expose a local port or target over Tailscale Serve."""
    status = host.get_fact(TailscaleServeStatus) or {}
    if str(https_port) in (status.get("TCP") or {}):
        host.noop(f"tailscale serve already exposes HTTPS port {https_port}")
        return

    yield StringCommand("timeout", "15", "tailscale", "serve", "--bg", f"--https={https_port}", str(target))


@deploy("Configure Tailscale Serve")
def serve_configured():
    """Expose every service declared in host.data.tailscale_serve."""
    for service_name, cfg in (host.data.get("tailscale_serve") or {}).items():
        serve(
            name=f"Expose {service_name} via Tailscale Serve",
            https_port=cfg["https_port"],
            target=cfg["target"],
            _sudo=True,
        )
