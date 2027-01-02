from pathlib import Path

from pyinfra import host, local

task = host.data.get("task", "deploy")

if task not in {"deploy", "desktop", "server"}:
    path = Path("tasks") / f"{task}.py"
    if path not in Path("tasks").rglob("*.py"):
        raise ValueError(f"Unknown task: {task}")
    local.include(str(path))

if task == "deploy":
    local.include("tasks/system.py")
    local.include("tasks/shell.py")
    local.include("tasks/mise.py")
    local.include("tasks/network.py")

if "workstations" in host.groups and task in {"deploy", "desktop"}:
    local.include("tasks/desktop/cosmic.py")
    local.include("tasks/desktop/ghostty.py")
    local.include("tasks/desktop/editors.py")
    local.include("tasks/desktop/apps.py")

if "servers" in host.groups and task in {"deploy", "server"}:
    local.include("tasks/server/backup.py")
