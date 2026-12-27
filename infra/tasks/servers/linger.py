import shlex

from pyinfra import host
from pyinfra.facts.files import File
from pyinfra.facts.server import User
from pyinfra.operations import server

user = host.get_fact(User)
if not host.get_fact(File, f"/var/lib/systemd/linger/{user}"):
    server.shell(
        name=f"Enable systemd lingering for {user}",
        commands=[f"loginctl enable-linger {shlex.quote(user)}"],
        _sudo=True,
    )
