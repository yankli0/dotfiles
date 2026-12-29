import shlex

from pyinfra import host
from pyinfra.api import deploy
from pyinfra.facts.files import File
from pyinfra.facts.server import User
from pyinfra.operations import server

from core.operations.restic import configure_backup


@deploy("Server")
def apply():
    user = host.get_fact(User)
    server.shell(
        name=f"Enable systemd lingering for {user}",
        commands=[f"loginctl enable-linger {shlex.quote(user)}"],
        _sudo=True,
        _if=lambda: not host.get_fact(File, f"/var/lib/systemd/linger/{user}"),
    )

    if restic_backup := host.data.get("restic_backup"):
        configure_backup(**restic_backup)
