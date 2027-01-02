from pyinfra import host, local
from pyinfra.api.exceptions import PyinfraError
from pyinfra.operations import server

common = ["system", "shell", "mise"]
network = ["tailscale", "syncthing"]
desktop = ["desktop/cosmic", "desktop/ghostty", "desktop/editors", "desktop/apps"]
server_tasks = ["server/backup"]

if "servers" in host.groups:
    role = "server"
    role_tasks = server_tasks
    linger = ["server/linger"]
else:
    role = "desktop"
    role_tasks = desktop
    linger = []

deployments = {
    "deploy": common + linger + network + role_tasks,
    "common": common,
    "network": linger + network,
    "syncthing-web": linger + network + ["syncthing-web"],
    role: linger + role_tasks,
}

task = host.data.task
if task in deployments:
    tasks = deployments[task]
elif task in common + network + role_tasks + linger:
    tasks = linger + [task] if task in {"syncthing", "server/backup"} else [task]
else:
    raise PyinfraError(f"Invalid task {task!r} for {role}")

if task == "deploy" and host.name == "@local":
    server.hostname(name="Set local hostname", hostname=host.data.machine_name, _sudo=True)

for name in tasks:
    local.include(f"tasks/{name}.py")
