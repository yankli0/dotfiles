from pyinfra import host

from operations import restic

backup = host.data.restic_backup
restic.install(password=backup["password"], rclone_config=backup.get("rclone_config"))
restic.configure(
    repo=backup["repo"],
    paths=backup["paths"],
    schedule=backup["schedule"],
    keep_daily=backup["keep_daily"],
    keep_weekly=backup["keep_weekly"],
    keep_monthly=backup["keep_monthly"],
)
restic.enable()
