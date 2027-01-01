import json

from pyinfra import host, state
from pyinfra.api import operation
from pyinfra.facts.server import Command

# Non-interactive SSH shells may omit the user bin directory.
MISE = 'PATH="$HOME/.local/bin:$PATH" mise'


@operation()
def tools(config: str):
    """Install missing tools after mise and its configuration are in place."""
    if state.is_executing:
        configs = json.loads(host.get_fact(Command, command=f"{MISE} config ls --json"))
        if not any(entry["path"] == config for entry in configs):
            raise RuntimeError(
                f"mise did not load {config}. Check ignored configs and MISE_CONFIG_DIR"
            )

        missing = json.loads(host.get_fact(Command, command=f"{MISE} ls --missing --json"))
        if not isinstance(missing, dict):
            raise ValueError("Unexpected mise tool listing")
        if not missing:
            host.noop("All configured mise tools are installed")
            return

    yield f"{MISE} install"
