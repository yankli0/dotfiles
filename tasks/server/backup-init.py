from pyinfra import host

from operations import restic

# Backup tools and credentials
backup = host.data.restic_backup
restic.prerequisites(
    password=backup["password"],
    rclone_config=backup.get("rclone_config"),
)

# One-time repository initialization
restic.initialize(name="Initialize new backup repository", repo=backup["repo"])
