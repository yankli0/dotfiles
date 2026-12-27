from pyinfra.api import deploy

from ops.tailscale import serve_configured


@deploy("Tailscale")
def apply():
    serve_configured()
