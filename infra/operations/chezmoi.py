import json

from pyinfra.api import QuoteString, StringCommand, deploy, operation

from infra.operations.curl import install_script
from infra.utils.paths import expand_home


@deploy("Install chezmoi")
def install():
    """Install chezmoi to the user's local bin directory if missing."""
    install_script(
        name="Install chezmoi",
        url="https://get.chezmoi.io",
        creates="~/.local/bin/chezmoi",
        binary="chezmoi",
        args='-b "$HOME/.local/bin"',
    )


@operation()
def apply(source_path: str, data: dict | None = None):
    """Apply tracked chezmoi source files to the user's home directory."""
    parts: list[str | QuoteString] = [
        'PATH="$HOME/.local/bin:$PATH"',
        "chezmoi",
        "--source",
        QuoteString(expand_home(source_path)),
    ]
    if data:
        parts.extend(["--override-data", QuoteString(json.dumps(data))])
    parts.append("apply")
    yield StringCommand(*parts)
