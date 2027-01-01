from io import StringIO
from shlex import quote
from textwrap import dedent

from pyinfra import host, state
from pyinfra.api import deploy, operation
from pyinfra.facts.server import Command, Home
from pyinfra.operations import dnf, files, systemd

from operations import secrets

PASSWORD_FILE = ".config/restic/password"
TIMER = "restic-backup.timer"


def _rclone_config_missing(path: str) -> bool:
    # Only a missing file permits seeding. Permission errors and links must fail.
    check = dedent("""\
        import os
        import stat
        import sys

        try:
            mode = os.lstat(sys.argv[1]).st_mode
        except FileNotFoundError:
            print("missing")
        else:
            if not stat.S_ISREG(mode):
                sys.exit("Expected a regular rclone.conf")
            print("present")
    """)
    result = host.get_fact(Command, command=f"python3 -c {quote(check)} {quote(path)}")
    if result not in {"missing", "present"}:
        raise RuntimeError("Unexpected rclone config status")
    return result == "missing"


@operation()
def _seed_rclone(path: str, ref: str):
    """Leave OAuth tokens under rclone's control after the initial upload."""
    if not _rclone_config_missing(path):
        host.noop("Keeping existing rclone credentials")
        return

    yield from files.put._inner(
        src=StringIO(secrets.get(ref) + "\n"), dest=path, mode="600", create_remote_dir=True
    )


@deploy("Restic prerequisites")
def prerequisites(password: str, rclone_config: str | None = None):
    # pyinfra's file diffs include both desired and previous contents.
    if state.config.DIFF:
        raise RuntimeError("Disable --diff for deployments containing backup credentials")

    packages = ["restic", "rclone"] if rclone_config else ["restic"]
    dnf.packages(name="Install backup packages", packages=packages, _sudo=True)

    home = host.get_fact(Home)
    files.put(
        name="Install repository password",
        src=StringIO(secrets.get(password) + "\n"),
        dest=f"{home}/{PASSWORD_FILE}",
        mode="600",
        create_remote_dir=True,
    )
    if rclone_config:
        _seed_rclone(
            name="Seed missing rclone credentials",
            path=f"{home}/.config/rclone/rclone.conf",
            ref=rclone_config,
        )


@deploy("Configure Restic user units")
def backup(
    *,
    repo: str,
    paths: list[str],
    schedule: str,
    keep_daily: int,
    keep_weekly: int,
    keep_monthly: int,
):
    units = f"{host.get_fact(Home)}/.config/systemd/user"
    service = files.template(
        name="Configure backup service",
        src="templates/restic/restic-backup.service.j2",
        dest=f"{units}/restic-backup.service",
        create_remote_dir=True,
        repo=repo,
        paths=paths,
        password_file=PASSWORD_FILE,
        keep_daily=keep_daily,
        keep_weekly=keep_weekly,
        keep_monthly=keep_monthly,
    )
    timer = files.template(
        name="Configure backup timer",
        src=f"templates/restic/{TIMER}.j2",
        dest=f"{units}/{TIMER}",
        create_remote_dir=True,
        schedule=schedule,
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
        command="try-restart",
        _if=timer.did_change,
    )


def _repository_exists(command: str) -> bool:
    probe = f'{command} --no-cache cat config >/dev/null && echo 0 || echo "$?"'
    code = host.get_fact(Command, command=probe)
    if code == "0":
        return True
    if code == "10":  # Restic explicitly reports a missing repository.
        return False
    raise RuntimeError(f"Restic repository check failed (exit code {code})")


@operation()
def initialize(repo: str):
    """Probe only during explicit execution, after installing tools and credentials."""
    password = f"{host.get_fact(Home)}/{PASSWORD_FILE}"
    command = f"restic --repo {quote(repo)} --password-file {quote(password)}"
    if state.is_executing and _repository_exists(command):
        host.noop("Restic repository already exists")
        return
    yield f"{command} init"
