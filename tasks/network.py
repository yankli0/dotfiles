from pyinfra import host, local

from operations import syncthing, tailscale

# Network services
local.include("tasks/tailscale.py")
local.include("tasks/syncthing.py")

# Authenticated Syncthing access over Tailscale
tailscale.serve(
    name="Publish the authenticated Syncthing proxy over Tailscale HTTPS",
    https_port=host.data.syncthing_https_port,
    target=syncthing.PROXY_PORT,
    _sudo=True,
    _if=syncthing.proxy_ready,
)
