import shlex

from pyinfra import host
from pyinfra.operations import dnf, git, server

from infra.operations.curl import install_script
from infra.utils.paths import expand_home

dnf.packages(
    name="Install env packages",
    packages=host.data.env_packages,
    _sudo=True,
)

for key, value in host.data.git_config.items():
    git.config(
        name=f"Set Git {key}",
        key=key,
        value=value,
    )

install_script(
    name="Install mise",
    url="https://mise.run",
    creates="~/.local/bin/mise",
    binary="mise",
    env='MISE_INSTALL_PATH="$HOME/.local/bin/mise"',
)

config_dir = expand_home(host.data.system_config_dir)
server.shell(
    name="Install tools from mise config",
    commands=[f'PATH="$HOME/.local/bin:$PATH" mise -C {shlex.quote(config_dir)} install'],
)
