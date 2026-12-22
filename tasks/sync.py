from pyinfra import host
from pyinfra.operations import dnf, server, systemd

from operations.firewalld import allow_service as firewalld_allow_service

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

systemd.daemon_reload(
    name="Reload user systemd daemon",
    user_mode=True,
    _ignore_errors=True,
)

systemd.service(
    name="Enable and start Syncthing",
    service="syncthing.service",
    running=True,
    enabled=True,
    user_mode=True,
)

if host.data.get("syncthing_tailscale_serve"):
    port = host.data.get("syncthing_tailscale_port", 8384)
    server.shell(
        name="Allow Syncthing GUI access via Tailscale hostname",
        commands=["syncthing cli config gui insecure-skip-host-check set true"],
    )
    server.shell(
        name="Expose Syncthing GUI via Tailscale Serve",
        commands=[f"timeout 15 tailscale serve --bg --https={port} 8384"],
        _sudo=True,
    )
