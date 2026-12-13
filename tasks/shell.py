from pyinfra import host
from pyinfra.facts.server import User
from pyinfra.operations import dnf, server

shell_packages = host.data.shell_packages
default_shell = host.data.default_shell

server.shell(
    name="Install Starship with the official installer",
    commands=[
        (
            'if [ ! -x "$HOME/.local/bin/starship" ]; then '
            'mkdir -p "$HOME/.local/bin" && '
            "bash -o pipefail -c 'curl -fsSL https://starship.rs/install.sh | "
            'sh -s -- --yes --bin-dir "$HOME/.local/bin"\'; '
            "fi"
        )
    ],
)

dnf.packages(
    name="Install shell packages",
    packages=shell_packages,
    _sudo=True,
)

server.user(
    name=f"Set default shell to {default_shell}",
    user=host.get_fact(User),
    shell=f"/usr/bin/{default_shell}",
    _sudo=True,
)
