from pyinfra.api import deploy
from pyinfra.operations import dnf, systemd

from core.operations.firewalld import allow_service as firewalld_allow_service
from core.operations.syncthing import allow_tailscale_host
from core.operations.tailscale import serve_configured


@deploy("Network")
def apply():
    serve_configured()

    dnf.packages(
        name="Install Syncthing",
        packages=["syncthing"],
        _sudo=True,
    )

    firewalld_allow_service(
        name="Allow Syncthing in firewalld",
        service="syncthing",
        _sudo=True,
    )

    systemd.service(
        name="Enable and start Syncthing",
        service="syncthing.service",
        running=True,
        enabled=True,
        daemon_reload=True,
        user_mode=True,
    )

    allow_tailscale_host(name="Allow Syncthing GUI access via Tailscale hostname")
