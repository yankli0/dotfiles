from pyinfra import host
from pyinfra.facts.server import Home
from pyinfra.operations import dnf, files, git, server

from operations import curl, mise

# Hostname and base packages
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

# Git defaults
for key, value in host.data.git_config.items():
    git.config(name=f"Set Git {key}", key=key, value=value)

# mise installation
home = host.get_fact(Home)
bin_dir = f"{home}/.local/bin"
files.directory(name="Create the user executable directory", path=bin_dir)
curl.install(
    name="Install mise in the user executable directory",
    url="https://mise.run",
    creates=f"{bin_dir}/mise",
    binary="mise",
    _env={"MISE_INSTALL_PATH": f"{bin_dir}/mise"},
)

# mise configuration and tools
mise_config = f"{home}/.config/mise/config.toml"
files.put(
    name="Install mise configuration",
    src="files/mise/config.toml",
    dest=mise_config,
    create_remote_dir=True,
)
mise.tools(name="Install missing mise tools", config=mise_config)
