from pyinfra import host
from pyinfra.api.exceptions import PyinfraError
from pyinfra.facts.server import Home
from pyinfra.operations import files, systemd

from lib import restic

if "servers" not in host.groups:
    raise PyinfraError("server tasks require a host in servers")

TIMER = "restic-backup.timer"

# Backup tools and credentials
backup = host.data.restic_backup

restic.prerequisites(
    password=backup["password"],
    rclone_config=backup["rclone_config"],
)

# Restic service and timer
units = f"{host.get_fact(Home)}/.config/systemd/user"

service = files.template(
    name="Configure backup service",
    src="files/restic/restic-backup.service.j2",
    dest=f"{units}/restic-backup.service",
    create_remote_dir=True,
    repo=backup["repo"],
    paths=backup["paths"],
    password_file=restic.PASSWORD_FILE,
    keep_daily=backup["keep_daily"],
    keep_weekly=backup["keep_weekly"],
    keep_monthly=backup["keep_monthly"],
)

timer = files.template(
    name="Configure backup timer",
    src=f"files/restic/{TIMER}.j2",
    dest=f"{units}/{TIMER}",
    create_remote_dir=True,
    schedule=backup["schedule"],
)

systemd.daemon_reload(
    name="Reload changed user units",
    user_mode=True,
    _if=lambda: service.did_change() or timer.did_change(),
)

systemd.service(
    name="Apply changed schedule",
    service=TIMER,
    user_mode=True,
    restarted=True,
    _if=timer.did_change,
)

systemd.service(
    name="Enable backup timer", service=TIMER, user_mode=True, running=True, enabled=True
)
