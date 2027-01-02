from pyinfra import host, local
from pyinfra.operations import server

task = host.data.task
full = task == "deploy"
network = full or task == "network"
backups = full or task in {"server", "server/backup"}

if full:
    if host.name == "@local":
        server.hostname(name="Set local hostname", hostname=host.data.machine_name, _sudo=True)
    local.include("tasks/system.py")
    local.include("tasks/shell.py")
    local.include("tasks/mise.py")

if "servers" in host.groups and (network or backups or task == "syncthing"):
    local.include("tasks/server/linger.py")

if network:
    local.include("tasks/tailscale.py")
    local.include("tasks/syncthing.py")
    local.include("tasks/network.py")

if "workstations" in host.groups and (full or task == "desktop"):
    local.include("tasks/desktop/cosmic.py")
    local.include("tasks/desktop/ghostty.py")
    local.include("tasks/desktop/editors.py")
    local.include("tasks/desktop/apps.py")
elif "servers" in host.groups and backups:
    local.include("tasks/server/backup.py")
elif not network:
    local.include(f"tasks/{task}.py")
