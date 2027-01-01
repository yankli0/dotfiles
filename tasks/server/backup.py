from shlex import quote

from pyinfra import host
from pyinfra.facts.files import File
from pyinfra.facts.server import User
from pyinfra.operations import server, systemd

from operations import restic

# Backup tools and credentials
backup = host.data.restic_backup
restic.prerequisites(
    password=backup["password"],
    rclone_config=backup.get("rclone_config"),
)

# Backup paths, retention and schedule
restic.backup(
    repo=backup["repo"],
    paths=backup["paths"],
    schedule=backup["schedule"],
    keep_daily=backup["keep_daily"],
    keep_weekly=backup["keep_weekly"],
    keep_monthly=backup["keep_monthly"],
)

# Keep scheduled backups running after logout
user = host.get_fact(User)
server.shell(
    name=f"Enable systemd lingering for {user}",
    commands=f"loginctl enable-linger {quote(user)}",
    _sudo=True,
    _if=lambda: not host.get_fact(File, f"/var/lib/systemd/linger/{user}"),
)
systemd.service(
    name="Enable backup timer", service=restic.TIMER, user_mode=True, running=True, enabled=True
)
