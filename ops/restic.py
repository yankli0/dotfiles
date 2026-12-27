import io
import os
import shutil
import subprocess
from pathlib import Path
from shlex import quote as q

from pyinfra import host
from pyinfra.api import FactBase, QuoteString, StringCommand, deploy, operation
from pyinfra.facts.files import File
from pyinfra.facts.server import Home
from pyinfra.operations import dnf, files, systemd

SERVICE_TEMPLATE = """\
[Unit]
Description=Restic backup
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
Environment=RESTIC_REPOSITORY={repo}
Environment=RESTIC_PASSWORD_FILE={password_file}
ExecStart=/usr/bin/restic backup {paths}
ExecStartPost=/usr/bin/restic forget --prune --keep-daily {keep_daily} --keep-weekly {keep_weekly} --keep-monthly {keep_monthly}
"""

TIMER_TEMPLATE = """\
[Unit]
Description=Scheduled Restic backup

[Timer]
OnCalendar={schedule}
Persistent=true

[Install]
WantedBy=timers.target
"""


def _get_pass_secret(vault: str, item: str, field: str = "password") -> str:
    """Fetch a secret from Proton Pass CLI on the control host."""
    cli = shutil.which("pass-cli") or str(Path.home() / ".local" / "bin" / "pass-cli")
    env = {**os.environ, "PROTON_PASS_LINUX_KEYRING": os.environ.get("PROTON_PASS_LINUX_KEYRING", "dbus")}
    try:
        return subprocess.check_output(
            [cli, "item", "view", "--vault-name", vault, "--item-title", item, "--field", field],
            text=True,
            env=env,
        ).strip()
    except (FileNotFoundError, subprocess.CalledProcessError) as exc:
        raise RuntimeError(f"Could not read {vault}/{item} from pass-cli. Run 'pass-cli login' first.") from exc


class ResticRepoInitialized(FactBase[bool]):
    default = bool

    def requires_command(self, **_) -> str:
        return "restic"

    def command(self, repo: str, password_file: str) -> str:
        return f"RESTIC_REPOSITORY={q(repo)} RESTIC_PASSWORD_FILE={q(password_file)} restic cat config >/dev/null 2>&1 && echo true || echo false"

    def process(self, output: list[str]) -> bool:
        return bool(output and output[0].strip() == "true")


@operation()
def init_repo(repo: str, password_file: str):
    """Initialize the Restic repository if it does not already exist."""
    if host.get_fact(ResticRepoInitialized, repo=repo, password_file=password_file):
        host.noop(f"restic repository {repo} is already initialized")
        return

    env = f"RESTIC_REPOSITORY={q(repo)} RESTIC_PASSWORD_FILE={q(password_file)}"
    yield StringCommand("sh", "-c", QuoteString(f"{env} restic cat config >/dev/null 2>&1 || {env} restic init"))


@deploy("Configure Restic backup")
def configure_backup(
    repo: str,
    paths: list[str],
    vault: str,
    item: str,
    rclone_item: str | None = None,
    **opts,
):
    """Install backup tools, push secrets from Proton Pass, initialize the repo, and enable the timer."""
    dnf.packages(
        name="Install backup packages",
        packages=["restic", *(["rclone"] if rclone_item else [])],
        _sudo=True,
    )

    home = host.get_fact(Home)
    password_file = f"{home}/.config/restic/password"
    systemd_dir = f"{home}/.config/systemd/user"

    files.put(
        name="Upload restic repository password",
        src=io.StringIO(f"{_get_pass_secret(vault, item)}\n"),
        dest=password_file,
        mode="600",
        create_remote_dir=True,
    )

    if rclone_item:
        rclone_conf = f"{home}/.config/rclone/rclone.conf"
        if not host.get_fact(File, rclone_conf):
            files.put(
                name="Upload rclone.conf (initial seed)",
                src=io.StringIO(f"{_get_pass_secret(vault, rclone_item, field='config')}\n"),
                dest=rclone_conf,
                mode="600",
                create_remote_dir=True,
            )

    init_repo(name=f"Initialize restic repository ({repo})", repo=repo, password_file=password_file)

    resolved_paths = [p.replace("~", home, 1) if p.startswith("~") else p for p in paths]
    service = SERVICE_TEMPLATE.format(
        repo=repo,
        password_file=password_file,
        paths=" ".join(q(p) for p in resolved_paths),
        keep_daily=opts.get("keep_daily", 7),
        keep_weekly=opts.get("keep_weekly", 4),
        keep_monthly=opts.get("keep_monthly", 6),
    )
    timer = TIMER_TEMPLATE.format(schedule=opts.get("schedule", "daily"))

    files.put(
        name="Write restic-backup.service",
        src=io.StringIO(service),
        dest=f"{systemd_dir}/restic-backup.service",
        create_remote_dir=True,
    )
    files.put(
        name="Write restic-backup.timer",
        src=io.StringIO(timer),
        dest=f"{systemd_dir}/restic-backup.timer",
    )
    systemd.service(
        name="Enable and start restic-backup.timer",
        service="restic-backup.timer",
        running=True,
        enabled=True,
        daemon_reload=True,
        user_mode=True,
    )
