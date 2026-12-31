from pyinfra import host

from operations import restic

backup = host.data.restic_backup
restic.prerequisites(
    password=backup["password"],
    rclone_config=backup.get("rclone_config"),
)

restic.initialize(name="Initialize new backup repository", repo=backup["repo"])
