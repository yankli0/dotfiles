import json
import shlex

from pyinfra import host
from pyinfra.api import operation
from pyinfra.facts.server import Which


@operation()
def install():
    """Install chezmoi to the user's local bin directory if it is missing."""
    if host.get_fact(Which, "chezmoi"):
        return

    yield 'mkdir -p "$HOME/.local/bin"'
    yield 'curl -fsSL https://get.chezmoi.io | sh -s -- -b "$HOME/.local/bin"'


@operation()
def apply(source_path, data=None):
    """Apply the tracked chezmoi source files to the user's home directory."""
    cmd = f'PATH="$HOME/.local/bin:$PATH" chezmoi --source {shlex.quote(source_path)}'
    if data:
        cmd += f" --override-data {shlex.quote(json.dumps(data))}"
    yield f"{cmd} apply"
