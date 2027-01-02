"""Manage backup credentials and explicit repository initialization."""

from io import StringIO
from shlex import quote

from pyinfra import host, state
from pyinfra.api import OperationError, deploy, operation
from pyinfra.facts.files import File
from pyinfra.facts.server import Home
from pyinfra.operations import dnf, files

from facts.restic import ResticRepository
from operations import secrets

PASSWORD_FILE = ".config/restic/password"


@deploy("Restic prerequisites")
def prerequisites(password: str, rclone_config: str | None):
    # pyinfra's file diffs include both desired and previous contents.
    if state.config.DIFF:
        raise OperationError("Disable --diff for deployments containing backup credentials")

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


# Explicit repository initialization
@operation()
def initialize(repo: str):
    """Probe only during explicit execution, after installing tools and credentials."""
    password = f"{host.get_fact(Home)}/{PASSWORD_FILE}"
    command = f"restic --repo {quote(repo)} --password-file {quote(password)}"

    if state.is_executing:
        exists = host.get_fact(ResticRepository, restic=command)
        if exists is None:
            raise OperationError("Restic returned no repository status")
        if exists:
            host.noop("Restic repository already exists")
            return

    yield f"{command} init"


@operation()
def _seed_rclone(path: str, ref: str):
    """Leave OAuth tokens under rclone's control after the initial upload."""
    info = host.get_fact(File, path)
    if info is False:
        raise OperationError(f"Expected a regular file at {path}")
    if info is not None:
        host.noop("Keeping existing rclone credentials")
        return

    yield from files.put._inner(
        src=StringIO(secrets.get(ref) + "\n"),
        dest=path,
        mode="600",
        create_remote_dir=True,
    )
