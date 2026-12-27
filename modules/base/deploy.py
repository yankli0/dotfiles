import shlex

from pyinfra import host
from pyinfra.api import deploy
from pyinfra.facts.server import Home, User
from pyinfra.operations import dnf, git, server


@deploy("Base")
def apply():
    server.hostname(
        name=f"Set machine hostname to {host.data.machine_name}",
        hostname=host.data.machine_name,
        _sudo=True,
    )

    dnf.packages(
        name="Install base packages",
        packages=[
            host.data.default_shell,
            *host.data.shell_apps,
            *host.data.shell_tools,
            *host.data.extra_shell_packages,
            *host.data.system_packages,
        ],
        _sudo=True,
    )

    server.user(
        name=f"Set default shell to {host.data.default_shell}",
        user=host.get_fact(User),
        shell=f"/usr/bin/{host.data.default_shell}",
        _sudo=True,
    )

    for key, value in host.data.git_config.items():
        git.config(
            name=f"Set Git {key}",
            key=key,
            value=value,
        )

    mise_config = f"{host.get_fact(Home)}/.config/mise/config.toml"
    server.shell(
        name="Trust and install mise tools",
        commands=[
            f'PATH="$HOME/.local/bin:$PATH" mise trust {shlex.quote(mise_config)}',
            'PATH="$HOME/.local/bin:$PATH" mise install',
        ],
    )
