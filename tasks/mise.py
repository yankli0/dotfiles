from shlex import quote

from pyinfra import host
from pyinfra.facts.server import Home
from pyinfra.operations import dnf, files, server

from lib import curl

# Build dependencies
dnf.packages(
    name="Install mise tool prerequisites",
    packages=["git", "gcc", "libatomic", "curl"],
    _sudo=True,
)

# User installation
home = host.get_fact(Home)
bin_dir = f"{home}/.local/bin"
binary = f"{bin_dir}/mise"

files.directory(name="Create the user executable directory", path=bin_dir)

curl.install(
    name="Install mise in the user executable directory",
    url="https://mise.run",
    creates=binary,
    binary="mise",
    _env={"MISE_INSTALL_PATH": binary},
)

# Development tools
mise_config = f"{home}/.config/mise/config.toml"

files.put(
    name="Install mise configuration",
    src="files/mise/config.toml",
    dest=mise_config,
    create_remote_dir=True,
)

server.shell(
    name="Install tools from the global mise configuration",
    commands=f"{quote(binary)} install",
    _chdir="/",
    _env={"MISE_GLOBAL_CONFIG_FILE": mise_config, "MISE_YES": "1"},
)
