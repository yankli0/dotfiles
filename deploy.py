from pyinfra import host

from modules.desktop.deploy import apply as desktop
from modules.network.deploy import apply as network
from modules.server.deploy import apply as server
from modules.shell.deploy import apply as shell
from modules.ssh.deploy import apply as ssh
from modules.system.deploy import apply as system
from core.collect import collect_dotfiles
from core.operations.chezmoi import sync_and_apply
from core.schema import module_data

MODULES = {
    "system": system,
    "shell": shell,
    "ssh": ssh,
    "network": network,
    "desktop": desktop,
    "server": server,
}

# 1. validate settings, 2. collect and apply dotfiles, 3. run modules
data = module_data(host.data.modules, host.data.get)
source = collect_dotfiles(host.data.machine_name, host.data.modules)
sync_and_apply(local_dir=source, remote_dir=host.data.chezmoi_source_dir, data=data)

only_module = getattr(host.data, "only_module", None)
for name in [only_module] if only_module else host.data.modules:
    if name in MODULES:  # a dotfiles-only module has nothing to run
        MODULES[name]()
