from typing import TypedDict


class Settings(TypedDict):
    machine_name: str
    system_packages: list[str]
    git_config: dict[str, str]
