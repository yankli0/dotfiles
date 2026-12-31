from pyinfra import host

from operations import firewalld, syncthing, tailscale

tailscale.install()
tailscale.enable()
syncthing.install()
firewalld.allow_service(name="Allow Syncthing sync traffic", service="syncthing", _sudo=True)
syncthing.enable()
syncthing.configure()

for name, service in host.data.tailscale_serve.items():
    tailscale.configure(
        name=f"Expose {name} via Tailscale Serve",
        https_port=service["https_port"],
        target=service["target"],
        _sudo=True,
        _if=syncthing.proxy_ready if name == "syncthing" else None,
    )
