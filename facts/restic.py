"""Inspect a Restic repository during explicit initialization only."""

from pyinfra.api import FactBase, FactError


class ResticRepository(FactBase[bool]):
    def command(self, restic: str) -> str:
        return f'{restic} --no-cache cat config >/dev/null && echo 0 || echo "$?"'

    def process(self, output: list[str]) -> bool:
        match output:
            case ["0"]:
                return True
            case ["10"]:  # Restic reserves this exit code for a missing repository.
                return False
            case _:
                raise FactError("Could not verify the Restic repository")
