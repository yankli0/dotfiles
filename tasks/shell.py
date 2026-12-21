from pyinfra import host
from pyinfra.facts.server import User
from pyinfra.operations import dnf, server

from operations.curl import install_script

shell_packages = host.data.shell_packages
default_shell = host.data.default_shell

install_script(
    name="Install Starship with the official installer",
    url="https://starship.rs/install.sh",
    creates="~/.local/bin/starship",
    binary="starship",
    args='--yes --bin-dir "$HOME/.local/bin"',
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
