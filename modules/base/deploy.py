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

    shell = host.data.default_shell
    shell_name = shell["name"]
    shell_extra_packages = shell.get("extra_packages") or []

    dnf.packages(
        name="Install base packages",
        packages=[
            shell_name,
            *host.data.shell_apps,
            *host.data.shell_tools,
            *shell_extra_packages,
            *host.data.system_packages,
        ],
        _sudo=True,
    )

    server.user(
        name=f"Set default shell to {shell_name}",
        user=host.get_fact(User),
        shell=f"/usr/bin/{shell_name}",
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
