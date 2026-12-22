from pyinfra import host
from pyinfra.operations import dnf, git

from operations.mise import install as mise_install
from operations.mise import install_tools as mise_install_tools

# System dependencies required by mise-managed tools (e.g. Node, Rust)
dnf.packages(
    name="Install env packages",
    packages=host.data.env_packages,
    _sudo=True,
)

# Git setup
for key, value in host.data.git_config.items():
    git.config(
        name=f"Set Git {key}",
        key=key,
        value=value,
    )

# Mise tools setup
mise_install(name="Install mise")
mise_install_tools(
    name="Install tools from mise config",
    config_dir=host.data.system_config_dir,
)
