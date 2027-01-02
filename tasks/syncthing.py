from pyinfra import host
from pyinfra.operations import dnf, systemd

from lib import firewalld

# Syncthing service
dnf.packages(
    name="Install Syncthing",
    packages=["syncthing"],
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
