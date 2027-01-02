from shlex import quote

from pyinfra import host
from pyinfra.facts.files import File
from pyinfra.facts.server import User
from pyinfra.operations import server

# Keep Syncthing and the backup timer running after logout.
user = host.get_fact(User)
server.shell(
    name=f"Enable systemd lingering for {user}",
    commands=f"loginctl enable-linger {quote(user)}",
    _sudo=True,
    _if=lambda: not host.get_fact(File, f"/var/lib/systemd/linger/{user}"),
)
