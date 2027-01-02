# Restic backup configuration for headless servers (Google Drive via rclone)
restic_backup = {
    "repo": "rclone:gdrive@y.ustinov2004:05_Backups/Core",
    "paths": ["~/core"],
    "password": "restic_password",
    # Use None for repositories that do not need rclone.
    "rclone_config": "rclone_gdrive_config",
    "schedule": "daily",
    "keep_daily": 7,
    "keep_weekly": 4,
    "keep_monthly": 6,
}
