import sys
from pathlib import Path

INFRA_DIR = Path(__file__).resolve().parent
REPO_ROOT = INFRA_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from pyinfra import host, local

TASKS_DIR = INFRA_DIR / "tasks"

for task in ("shell.py", "system.py", "env.py", "ssh.py", "sync.py", "tailscale.py"):
    local.include((TASKS_DIR / task).as_posix())

for group in host.groups:
    group_dir = TASKS_DIR / group
    if group_dir.is_dir():
        for task_file in sorted(p for p in group_dir.glob("*.py") if not p.name.startswith("_")):
            local.include(task_file.as_posix())
