from pyinfra.operations import dnf, systemd

from operations.firewalld import allow_service as firewalld_allow_service

dnf.packages(
    name="Install Syncthing",
    packages=["syncthing"],
    _sudo=True,
)

firewalld_allow_service(
    name="Allow Syncthing in firewalld",
    service="syncthing",
    _sudo=True,
)

systemd.daemon_reload(
    name="Reload user systemd daemon",
    user_mode=True,
    _ignore_errors=True,
)

systemd.service(
    name="Enable and start Syncthing",
    service="syncthing.service",
    running=True,
    enabled=True,
    user_mode=True,
)
