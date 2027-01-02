"""Inspect user-scoped Flatpak remotes."""

from pyinfra.api import FactBase


class FlatpakUserRemotes(FactBase[set[str]]):
    default = set

    def requires_command(self) -> str:
        return "flatpak"

    def command(self) -> str:
        return "flatpak remotes --user --columns=name"

    def process(self, output: list[str]) -> set[str]:
        return {line.strip() for line in output if line.strip()}
