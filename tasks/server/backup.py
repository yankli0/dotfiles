from pyinfra import host
from pyinfra.facts.server import Home
from pyinfra.operations import files

from operations.restic import configure_backup

if backup := host.data.get("restic_backup"):
    unit_dir = f"{host.get_fact(Home)}/.config/systemd/user"

    files.template(
        name="Render restic-backup.service",
        src="templates/restic/restic-backup.service.j2",
        dest=f"{unit_dir}/restic-backup.service",
        create_remote_dir=True,
    )
    files.template(
        name="Render restic-backup.timer",
        src="templates/restic/restic-backup.timer.j2",
        dest=f"{unit_dir}/restic-backup.timer",
        create_remote_dir=True,
    )

    configure_backup(
        repo=backup["repo"],
        password=backup["password"],
        rclone_config=backup.get("rclone_config"),
    )
