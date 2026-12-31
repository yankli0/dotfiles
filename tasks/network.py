from pyinfra import host

from operations import firewalld, syncthing, tailscale

tailscale.install()
tailscale.service()
syncthing.install()
firewalld.service(name="Allow Syncthing sync traffic", service="syncthing", _sudo=True)
syncthing.service()
syncthing.gui()

for name, service in host.data.tailscale_serve.items():
    tailscale.serve(
        name=f"Expose {name} via Tailscale Serve",
        https_port=service["https_port"],
        target=service["target"],
        _sudo=True,
        _if=syncthing.proxy_ready if name == "syncthing" else None,
    )
