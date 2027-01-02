from pyinfra.operations import dnf, systemd

REPO_URL = "https://pkgs.tailscale.com/stable/fedora/tailscale.repo"

dnf.repo(name="Add the Tailscale repository", src=REPO_URL, _sudo=True)
dnf.packages(name="Install Tailscale", packages=["tailscale"], _sudo=True)

systemd.service(
    name="Enable and start the Tailscale daemon",
    service="tailscaled.service",
    running=True,
    enabled=True,
    _sudo=True,
)
