from typing import TypedDict

from pydantic import with_config

from core.schema import STRICT


@with_config(STRICT)
class Shell(TypedDict):
    name: str
    plugins: list[str]


class Settings(TypedDict):
    default_shell: Shell
    shell_apps: list[str]
    shell_tools: list[str]
