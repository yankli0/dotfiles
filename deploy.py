from pathlib import Path

from pyinfra import host

from modules import base, desktop, server, ssh, syncthing, tailscale
from modules.base import link as base_link
from modules.desktop import link as desktop_link
from modules.ssh import link as ssh_link
from ops.chezmoi import sync_and_apply as chezmoi_sync_and_apply, validate_links

REPO_ROOT = Path(__file__).resolve().parent

MODULES = {
    "base": base.apply,
    "ssh": ssh.apply,
    "tailscale": tailscale.apply,
    "syncthing": syncthing.apply,
    "server": server.apply,
    "desktop": desktop.apply,
}

LINKS = {
    "base": base_link,
    "ssh": ssh_link,
    "desktop": desktop_link,
}

validate_links(REPO_ROOT / "home", {name: mod.FILES for name, mod in LINKS.items()})

only_module = getattr(host.data, "only_module", None)
active_modules = [only_module] if only_module else host.data.modules

linked = {name: LINKS[name].link() for name in active_modules if name in LINKS}
paths = [path for res in linked.values() for path in res.files]
data = {name: res.data for name, res in linked.items() if res.data}

if paths:
    chezmoi_sync_and_apply(
        local_dir=REPO_ROOT,
        remote_dir=f"{host.data.dotfiles_repo_dir}/home",
        data=data,
        paths=paths,
    )

for name in active_modules:
    MODULES[name]()
