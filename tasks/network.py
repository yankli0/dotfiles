from pyinfra import host
from pyinfra.operations import dnf, systemd

from operations.firewalld import allow_service as firewalld_allow_service
from operations.syncthing import allow_tailscale_host
from operations.tailscale import install as install_tailscale
from operations.tailscale import serve_all

install_tailscale()
serve_all(services=host.data.get("tailscale_serve") or {})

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
