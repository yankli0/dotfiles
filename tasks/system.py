from shlex import quote

from pyinfra import host
from pyinfra.facts.files import File
from pyinfra.facts.server import User
from pyinfra.operations import dnf, git, server

dnf.packages(
    name="Install system packages",
    packages=host.data.system_packages,
    _sudo=True,
)

# Git defaults
for key, value in host.data.git_config.items():
    git.config(name=f"Set Git {key}", key=key, value=value)

# Keep user services running after logout.
if "servers" in host.groups:
    user = host.get_fact(User)
    server.shell(
        name=f"Enable systemd lingering for {user}",
        commands=f"loginctl enable-linger {quote(user)}",
        _sudo=True,
        _if=lambda: not host.get_fact(File, f"/var/lib/systemd/linger/{user}"),
    )
