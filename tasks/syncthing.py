from pyinfra import host
from pyinfra.facts.server import Home
from pyinfra.operations import dnf, files, systemd

from lib import firewalld, syncthing

# Syncthing service and local GUI
dnf.packages(
    name="Install Syncthing, XML tools and Caddy",
    packages=["syncthing", "libxml2", "caddy"],
    _sudo=True,
)

firewalld.service(
    name="Allow Syncthing sync traffic",
    service="syncthing",
    zone=host.data.syncthing_zone,
    _sudo=True,
)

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
    src="files/syncthing/Caddyfile.j2",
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

syncthing.proxy_service(
    name="Run the GUI proxy only with authentication",
    restart=lambda: unit.did_change() or config.did_change(),
)
