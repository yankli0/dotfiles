from pathlib import Path

from pyinfra import host, local

TASKS_DIR = Path("tasks")

for role in host.data.get("roles", []):
    role_path = TASKS_DIR / role
    task_files = (
        sorted(path for path in role_path.rglob("*.py") if path.name != "__init__.py")
        if role_path.is_dir()
        else [role_path.with_suffix(".py")]
    )

    for task_file in task_files:
        local.include(task_file.as_posix())
