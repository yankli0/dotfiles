"""Inspect the user's mise installation."""

import json

from pyinfra.api import FactBase, FactError

# Non-interactive SSH sessions may omit the user's bin directory.
MISE = 'PATH="$HOME/.local/bin:$PATH" mise'


class MiseConfigs(FactBase[set[str]]):
    def command(self) -> str:
        return f"{MISE} config ls --json"

    def process(self, output: list[str]) -> set[str]:
        return {entry["path"] for entry in json.loads("\n".join(output))}


class MiseMissingTools(FactBase[set[str]]):
    def command(self) -> str:
        return f"{MISE} ls --missing --json"

    def process(self, output: list[str]) -> set[str]:
        tools = json.loads("\n".join(output))
        if not isinstance(tools, dict):
            raise FactError("Unexpected mise tool listing")
        return set(tools)
