from pyinfra import host
from pyinfra.operations import dnf

from lib import syncthing, tailscale

# Authenticated Syncthing access over Tailscale
dnf.packages(name="Install curl for the anonymous access check", packages=["curl"], _sudo=True)

tailscale.serve(
    name="Publish the authenticated Syncthing proxy over Tailscale HTTPS",
    https_port=host.data.syncthing_https_port,
    target=syncthing.PROXY_PORT,
    _sudo=True,
    _if=syncthing.proxy_ready,
)
