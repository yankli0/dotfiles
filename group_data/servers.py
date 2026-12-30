# Restic backup configuration for headless servers (Google Drive via rclone)
restic_backup = {
    "repo": "rclone:gdrive@y.ustinov2004:05_Backups/Core",
    "paths": ["~/core"],
    "password": "bws://restic_password",
    "rclone_config": "bws://rclone_gdrive_config",
    "schedule": "daily",
    "keep_daily": 7,
    "keep_weekly": 4,
    "keep_monthly": 6,
}
