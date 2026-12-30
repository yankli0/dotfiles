from pyinfra import host
from pyinfra.api import FactBase

# mise lives in ~/.local/bin, which non-interactive SSH shells don't have on PATH
MISE = 'PATH="$HOME/.local/bin:$PATH" mise'


class MiseMissingTools(FactBase[bool]):
    """True when a configured tool is not installed (or mise itself is missing/broken)."""

    default = bool

    def command(self) -> str:
        return f"{MISE} ls --missing --json 2>/dev/null || echo error"

    def process(self, output: list[str]) -> bool:
        return "\n".join(output).strip() != "{}"


def tools_missing() -> bool:
    """Execution-time check, for `_if=` (the mise config may change earlier in the same run)."""
    return bool(host.get_fact(MiseMissingTools))
