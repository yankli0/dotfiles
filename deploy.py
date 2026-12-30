from pyinfra import host, local

local.include("tasks/system.py")
local.include("tasks/shell.py")
local.include("tasks/network.py")

if "workstations" in host.groups:
    local.include("tasks/ssh.py")
    local.include("tasks/desktop/deploy.py")

if "servers" in host.groups:
    local.include("tasks/server/deploy.py")
