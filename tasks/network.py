from pyinfra import host
from pyinfra.operations import dnf, systemd

from operations import firewalld, syncthing, tailscale

dnf.repo(name="Add the Tailscale repository", src=tailscale.REPO_URL, _sudo=True)
dnf.packages(
    name="Install Tailscale, Syncthing and Caddy",
    packages=["tailscale", "syncthing", "caddy"],
    _sudo=True,
)
systemd.service(
    name="Enable and start the Tailscale daemon",
    service="tailscaled.service",
    running=True,
    enabled=True,
    _sudo=True,
)

firewalld.service(name="Allow Syncthing sync traffic", service="syncthing", _sudo=True)
systemd.service(
    name="Enable and start Syncthing for the current user",
    service="syncthing.service",
    running=True,
    enabled=True,
    user_mode=True,
)
syncthing.gui(name="Restrict the Syncthing GUI to loopback and enforce host checks")
syncthing.proxy()

for name, service in host.data.tailscale_serve.items():
    tailscale.serve(
        name=f"Publish {name} on Tailscale HTTPS port {service['https_port']}",
        https_port=service["https_port"],
        target=service["target"],
        _sudo=True,
        _if=syncthing.proxy_ready if name == "syncthing" else None,
    )
