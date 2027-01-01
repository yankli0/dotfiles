import json

from pyinfra import host
from pyinfra.api import FactBase, deploy
from pyinfra.facts.server import Home
from pyinfra.operations import files, server

MISE = 'PATH="$HOME/.local/bin:$PATH" mise'


class ActiveConfigs(FactBase[set[str]]):
    def command(self) -> str:
        return f"{MISE} config ls --json"

    def process(self, output: list[str]) -> set[str]:
        return {entry["path"] for entry in json.loads("\n".join(output))}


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
    files.put(
        name="Upload mise config", src="files/mise/config.toml", dest=path, create_remote_dir=True
    )

    def needs_install() -> bool:
        # Global config is trusted by mise unless explicitly ignored.
        if path not in host.get_fact(ActiveConfigs):
            raise RuntimeError(
                f"mise did not load {path}. Check ignored configs and MISE_CONFIG_DIR"
            )
        return host.get_fact(MissingTools)

    server.shell(
        name="Install missing tools",
        commands=f"{MISE} install",
        _if=needs_install,
    )
