import io
from shlex import quote

from pyinfra import host
from pyinfra.api import FactBase, QuoteString, StringCommand, deploy, operation
from pyinfra.facts.files import File
from pyinfra.facts.server import Home
from pyinfra.operations import dnf, files, systemd

from operations.secrets import secret

# must match RESTIC_PASSWORD_FILE in templates/restic/restic-backup.service.j2
PASSWORD_FILE = ".config/restic/password"
RCLONE_CONF = ".config/rclone/rclone.conf"


def _restic_env(repo: str, password_file: str) -> str:
    return f"RESTIC_REPOSITORY={quote(repo)} RESTIC_PASSWORD_FILE={quote(password_file)}"


def _put_secret(name: str, ref: str, dest: str, *, seed_only: bool = False) -> None:
    if seed_only and host.get_fact(File, dest):
        return
    files.put(
        name=name,
        src=io.StringIO(f"{secret(ref)}\n"),
        dest=dest,
        mode="600",
        create_remote_dir=True,
    )


class ResticRepoInitialized(FactBase[bool]):
    default = bool

    def requires_command(self, **_) -> str:
        return "restic"

    def command(self, repo: str, password_file: str) -> str:
        env = _restic_env(repo, password_file)
        return f"{env} restic cat config >/dev/null 2>&1 && echo true || echo false"

    def process(self, output: list[str]) -> bool:
        return bool(output and output[0].strip() == "true")


@operation()
def init_repo(repo: str, password_file: str):
    """Initialize the Restic repository if it does not already exist."""
    if host.get_fact(ResticRepoInitialized, repo=repo, password_file=password_file):
        host.noop(f"restic repository {repo} is already initialized")
        return

    env = _restic_env(repo, password_file)
    yield StringCommand(
        "sh", "-c", QuoteString(f"{env} restic cat config >/dev/null 2>&1 || {env} restic init")
    )


@deploy("Configure Restic backup")
def configure_backup(repo: str, password: str, rclone_config: str | None = None):
    """Install backup tools, upload secrets, initialize the repo, and enable the timer."""
    packages = ["restic", "rclone"] if rclone_config else ["restic"]
    dnf.packages(name="Install backup packages", packages=packages, _sudo=True)

    home = host.get_fact(Home)
    password_file = f"{home}/{PASSWORD_FILE}"

    _put_secret("Upload restic repository password", password, password_file)
    if rclone_config:
        # rclone rotates OAuth tokens in place, so only seed the initial file
        _put_secret(
            "Upload rclone.conf (initial seed)",
            rclone_config,
            f"{home}/{RCLONE_CONF}",
            seed_only=True,
        )

    init_repo(name=f"Initialize restic repository ({repo})", repo=repo, password_file=password_file)

    systemd.service(
        name="Enable and start restic-backup.timer",
        service="restic-backup.timer",
        running=True,
        enabled=True,
        daemon_reload=True,
        user_mode=True,
    )
