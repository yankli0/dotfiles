from pyinfra.operations import dnf, systemd

from infra.operations.firewalld import allow_service as firewalld_allow_service
from infra.operations.syncthing import allow_tailscale_host
from infra.operations.tailscale import serve_configured

# Syncthing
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

# Tailscale Serve (exposes all services declared in host.data.tailscale_serve)
serve_configured()
