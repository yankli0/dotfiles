from pyinfra import host
from pyinfra.facts.server import Home
from pyinfra.operations import dnf, files, systemd

from operations import firewalld, syncthing, tailscale

# Network packages
dnf.repo(name="Add the Tailscale repository", src=tailscale.REPO_URL, _sudo=True)
dnf.packages(
    name="Install Tailscale, Syncthing and Caddy",
    packages=["tailscale", "syncthing", "caddy"],
    _sudo=True,
)

# Tailscale daemon
systemd.service(
    name="Enable and start the Tailscale daemon",
    service="tailscaled.service",
    running=True,
    enabled=True,
    _sudo=True,
)

# Syncthing and its local GUI
firewalld.service(name="Allow Syncthing sync traffic", service="syncthing", _sudo=True)
systemd.service(
    name="Enable and start Syncthing for the current user",
    service="syncthing.service",
    running=True,
    enabled=True,
    user_mode=True,
)
syncthing.gui(name="Restrict the Syncthing GUI to loopback and enforce host checks")

# Caddy loopback proxy
home = host.get_fact(Home)
config = files.template(
    name="Configure loopback Caddy",
    src="templates/syncthing/Caddyfile.j2",
    proxy_port=syncthing.PROXY_PORT,
    dest=f"{home}/.config/syncthing-proxy/Caddyfile",
    create_remote_dir=True,
)
unit = files.put(
    name="Install Syncthing proxy unit",
    src=f"files/syncthing/{syncthing.PROXY}",
    dest=f"{home}/.config/systemd/user/{syncthing.PROXY}",
    create_remote_dir=True,
)
systemd.daemon_reload(name="Reload proxy unit", user_mode=True, _if=unit.did_change)
systemd.service(
    name="Restart changed proxy",
    service=syncthing.PROXY,
    user_mode=True,
    restarted=True,
    _if=lambda: (unit.did_change() or config.did_change()) and syncthing.authenticated(),
)
syncthing.proxy_service(name="Run the GUI proxy only with authentication")

# Tailscale Serve routes
for name, service in host.data.tailscale_serve.items():
    tailscale.serve(
        name=f"Publish {name} on Tailscale HTTPS port {service['https_port']}",
        https_port=service["https_port"],
        target=syncthing.PROXY_PORT if name == "syncthing" else service["target"],
        _sudo=True,
        _if=syncthing.proxy_ready if name == "syncthing" else None,
    )
