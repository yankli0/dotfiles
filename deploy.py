from pyinfra import host, local
from pyinfra.operations import server

# Hostname
if host.name == "@local":
    server.hostname(name="Set local hostname", hostname=host.data.machine_name, _sudo=True)

# All machines
local.include("tasks/system.py")
local.include("tasks/shell.py")
local.include("tasks/mise.py")
local.include("tasks/tailscale.py")
local.include("tasks/syncthing.py")

if "workstations" in host.groups:
    local.include("tasks/desktop/cosmic.py")
    local.include("tasks/desktop/ghostty.py")
    local.include("tasks/desktop/editors.py")
    local.include("tasks/desktop/apps.py")

if "servers" in host.groups:
    local.include("tasks/server/backup.py")
