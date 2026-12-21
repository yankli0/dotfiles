import json
import shlex

from pyinfra.api import operation

from operations.curl import install_script
from operations.paths import expand_home


def install(name="Install chezmoi"):
    """Install chezmoi to the user's local bin directory if it is missing."""
    install_script(
        name=name,
        url="https://get.chezmoi.io",
        creates="~/.local/bin/chezmoi",
        binary="chezmoi",
        args='-b "$HOME/.local/bin"',
    )


@operation()
def apply(source_path, data=None):
    """Apply the tracked chezmoi source files to the user's home directory."""
    resolved_source = expand_home(source_path)
    cmd = f'PATH="$HOME/.local/bin:$PATH" chezmoi --source {shlex.quote(resolved_source)}'
    if data:
        cmd += f" --override-data {shlex.quote(json.dumps(data))}"
    yield f"{cmd} apply"
