import io
from shlex import quote

from pyinfra import host, state
from pyinfra.api import FactBase, deploy, operation
from pyinfra.facts.server import Home
from pyinfra.operations import dnf, files, systemd

from operations import secrets

PASSWORD_FILE = ".config/restic/password"
TIMER = "restic-backup.timer"


class RcloneConfigMissing(FactBase[bool]):
    def command(self, path: str) -> str:
        # lstat distinguishes absence from permission errors and broken symlinks.
        check = """
import os, stat, sys
try:
    mode = os.lstat(sys.argv[1]).st_mode
except FileNotFoundError:
    print("missing")
else:
    if not stat.S_ISREG(mode):
        sys.exit("Expected a regular rclone.conf")
    print("present")
"""
        return f"python3 -c {quote(check)} {quote(path)}"

    def process(self, output: list[str]) -> bool:
        if output not in (["missing"], ["present"]):
            raise ValueError("Unexpected rclone config status")
        return output == ["missing"]


def _credential(ref: str, dest: str, *, seed: bool = False):
    def missing():
        return host.get_fact(RcloneConfigMissing, path=dest)

    if seed and not missing():
        return
    files.put(
        name=f"Install protected {dest}",
        src=io.StringIO(secrets.get(ref) + "\n"),
        dest=dest,
        mode="600",
        _if=missing if seed else None,
        create_remote_dir=True,
    )


@deploy("Restic prerequisites")
def prerequisites(password: str, rclone_config: str | None = None):
    # pyinfra's file diffs include both desired and previous contents.
    if state.config.DIFF:
        raise RuntimeError("Disable --diff for deployments containing backup credentials")
    packages = ["restic", "rclone"] if rclone_config else ["restic"]
    dnf.packages(name="Install backup packages", packages=packages, _sudo=True)
    home = host.get_fact(Home)
    _credential(password, f"{home}/{PASSWORD_FILE}")
    if rclone_config:
        path = f"{home}/.config/rclone/rclone.conf"
        _credential(rclone_config, path, seed=True)


@deploy("Configure Restic user units")
def backup(
    repo: str, paths: list[str], schedule: str, keep_daily: int, keep_weekly: int, keep_monthly: int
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


class RepositoryExists(FactBase[bool]):
    def command(self, repo: str, password_file: str) -> str:
        # Only Restic's documented "repository does not exist" code permits init.
        return (
            f"if restic --no-cache --repo {quote(repo)} --password-file {quote(password_file)} "
            "cat config >/dev/null; then echo present; "
            'else code=$?; if [ "$code" = 10 ]; then echo missing; else exit "$code"; fi; fi'
        )

    def process(self, output: list[str]) -> bool:
        if output not in (["present"], ["missing"]):
            raise ValueError("Unexpected Restic repository status")
        return output == ["present"]


@operation()
def initialize(repo: str):
    """Probe only during explicit execution, after installing tools and credentials."""
    password = f"{host.get_fact(Home)}/{PASSWORD_FILE}"
    if state.is_executing:
        exists = host.get_fact(RepositoryExists, repo=repo, password_file=password)
        if exists is None:
            raise RuntimeError("Unable to determine Restic repository state")
        if exists:
            host.noop("Restic repository already exists")
            return
    yield f"restic --repo {quote(repo)} --password-file {quote(password)} init"
