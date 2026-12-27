from pathlib import Path

from pyinfra import host

from modules import base, desktop, server, ssh, syncthing, tailscale
from ops.chezmoi import sync_and_apply as chezmoi_sync_and_apply

REPO_ROOT = Path(__file__).resolve().parent

MODULES = {
    "base": base.apply,
    "ssh": ssh.apply,
    "tailscale": tailscale.apply,
    "syncthing": syncthing.apply,
    "server": server.apply,
    "desktop": desktop.apply,
}

chezmoi_sync_and_apply(
    local_dir=REPO_ROOT,
    remote_dir=f"{host.data.dotfiles_repo_dir}/home",
    data={
        "modules": host.data.modules,
        "extra_shell_packages": host.data.extra_shell_packages,
        "extra_ssh_agents": host.data.extra_ssh_agents,
        "desktop": {
            "ghostty": {"theme": ((host.data.desktop or {}).get("ghostty") or {}).get("theme", "")},
        },
    },
)

for name in host.data.modules:
    MODULES[name]()
