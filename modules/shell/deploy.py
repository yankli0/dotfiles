from pyinfra import host
from pyinfra.api import deploy
from pyinfra.facts.server import User
from pyinfra.operations import dnf, server


@deploy("Shell")
def apply():
    shell = host.data.default_shell

    dnf.packages(
        name="Install shell packages",
        packages=[
            shell["name"],
            *host.data.shell_apps,
            *host.data.shell_tools,
            *shell["plugins"],
        ],
        _sudo=True,
    )

    server.user(
        name=f"Set default shell to {shell['name']}",
        user=host.get_fact(User),
        shell=f"/usr/bin/{shell['name']}",
        _sudo=True,
    )
