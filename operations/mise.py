import json
from shlex import quote

from pyinfra import host
from pyinfra.api import FactBase, deploy
from pyinfra.facts.server import Home
from pyinfra.operations import files, server

MISE = 'PATH="$HOME/.local/bin:$PATH" mise'


class MissingTools(FactBase[bool]):
    def command(self) -> str:
        return f"{MISE} ls --missing --json"

    def process(self, output: list[str]) -> bool:
        tools = json.loads("\n".join(output))
        if not isinstance(tools, dict):
            raise ValueError("Unexpected mise tool listing")
        return bool(tools)


@deploy("Configure mise")
def tools():
    path = f"{host.get_fact(Home)}/.config/mise/config.toml"
    config = files.put(
        name="Upload mise config", src="files/mise/config.toml", dest=path, create_remote_dir=True
    )
    server.shell(
        name="Trust managed mise config",
        commands=f"{MISE} trust {quote(path)}",
        _if=config.did_change,
    )
    server.shell(
        name="Install missing tools",
        commands=f"{MISE} install",
        _if=lambda: host.get_fact(MissingTools),
    )
