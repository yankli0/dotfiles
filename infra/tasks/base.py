from pathlib import Path

from pyinfra import host
from pyinfra.facts.server import User
from pyinfra.operations import dnf, git, server

from infra.operations.chezmoi import sync_and_apply as chezmoi_sync_and_apply
from infra.operations.mise import install_tools as mise_install_tools

LOCAL_CHEZMOI_DIR = Path(__file__).resolve().parents[2] / "chezmoi"

# Machine identity
server.hostname(
    name=f"Set machine hostname to {host.data.machine_name}",
    hostname=host.data.machine_name,
    _sudo=True,
)

# Base packages & default shell
dnf.packages(
    name="Install base packages",
    packages=host.data.base_packages,
    _sudo=True,
)

server.user(
    name=f"Set default shell to {host.data.default_shell}",
    user=host.get_fact(User),
    shell=f"/usr/bin/{host.data.default_shell}",
    _sudo=True,
)

# Git configuration
for key, value in host.data.git_config.items():
    git.config(
        name=f"Set Git {key}",
        key=key,
        value=value,
    )

# Dotfiles (chezmoi) & runtime tools (mise)
chezmoi_sync_and_apply(
    local_dir=LOCAL_CHEZMOI_DIR,
    remote_dir=f"{host.data.dotfiles_repo_dir}/chezmoi",
    data={
        "ssh_agent": host.data.ssh_agent,
        "desktop": {"ghostty_theme": (host.data.desktop or {}).get("ghostty_theme", "")},
    },
)

mise_install_tools(
    name="Trust and install mise tools",
    config_dir=host.data.system_config_dir,
)
