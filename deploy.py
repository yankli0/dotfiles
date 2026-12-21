from pathlib import Path

from pyinfra import host, local

TASKS_DIR = Path(__file__).resolve().parent / "tasks"


def resolve_role(role: str) -> list[Path]:
    role_dir = TASKS_DIR / role
    if role_dir.is_dir():
        return sorted(p for p in role_dir.rglob("*.py") if not p.name.startswith("_"))

    role_file = role_dir.with_suffix(".py")
    if role_file.is_file():
        return [role_file]

    raise FileNotFoundError(f"Unknown role {role!r}")


for role in dict.fromkeys(host.data.get("roles", [])):
    for task_file in resolve_role(role):
        local.include(task_file.as_posix())
