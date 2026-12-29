from typing import NotRequired, TypedDict

from pydantic import with_config

from core.schema import STRICT


@with_config(STRICT)
class SshAgent(TypedDict):
    name: str
    socket: str
    keyring: str
    vault: NotRequired[str]
    host: NotRequired[str]


class Settings(TypedDict):
    extra_ssh_agents: list[SshAgent]
