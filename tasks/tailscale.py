from pyinfra.operations import dnf, systemd

from operations import tailscale

dnf.repo(name="Add the Tailscale repository", src=tailscale.REPO_URL, _sudo=True)
dnf.packages(name="Install Tailscale", packages=["tailscale"], _sudo=True)

systemd.service(
    name="Enable and start the Tailscale daemon",
    service="tailscaled.service",
    running=True,
    enabled=True,
    _sudo=True,
)
