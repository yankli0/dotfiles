import shlex

from pyinfra import host
from pyinfra.api import deploy
from pyinfra.facts.server import Home
from pyinfra.operations import dnf, git, server


@deploy("System")
def apply():
    server.hostname(
        name=f"Set machine hostname to {host.data.machine_name}",
        hostname=host.data.machine_name,
        _sudo=True,
    )

    dnf.packages(
        name="Install system packages",
        packages=["git", *host.data.system_packages],
        _sudo=True,
    )

    for key, value in host.data.git_config.items():
        git.config(name=f"Set Git {key}", key=key, value=value)

    mise_config = f"{host.get_fact(Home)}/.config/mise/config.toml"
    server.shell(
        name="Trust and install mise tools",
        commands=[
            f'PATH="$HOME/.local/bin:$PATH" mise trust {shlex.quote(mise_config)}',
            'PATH="$HOME/.local/bin:$PATH" mise install',
        ],
    )
