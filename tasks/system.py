import shlex

from pyinfra import host
from pyinfra.facts.server import Home
from pyinfra.operations import dnf, files, git, server

from operations.curl import install_script
from operations.mise import MISE, tools_missing

home = host.get_fact(Home)

server.hostname(
    name=f"Set machine hostname to {host.data.machine_name}",
    hostname=host.data.machine_name,
    _sudo=True,
)

dnf.packages(
    name="Install system packages",
    packages=host.data.system_packages,
    _sudo=True,
)

for key, value in host.data.git_config.items():
    git.config(name=f"Set Git {key}", key=key, value=value)

install_script(
    name="Install mise",
    url="https://mise.run",
    creates="~/.local/bin/mise",
    binary="mise",
    env='MISE_INSTALL_PATH="$HOME/.local/bin/mise"',
)

install_script(
    name="Install npass CLI",
    url="https://downloads.npass.app/cli/install.sh",
    creates="~/.local/bin/np",
    binary="np",
    shell="bash",
)

mise_config = f"{home}/.config/mise/config.toml"
files.put(
    name="Upload mise config",
    src="templates/mise/config.toml",
    dest=mise_config,
    create_remote_dir=True,
)

server.shell(
    name="Trust and install mise tools",
    commands=[
        f"{MISE} trust {shlex.quote(mise_config)}",
        f"{MISE} install",
    ],
    _if=tools_missing,
)
