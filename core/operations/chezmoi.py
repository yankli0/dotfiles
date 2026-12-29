import json
from pathlib import Path

from pyinfra import host
from pyinfra.api import QuoteString, StringCommand, deploy, operation
from pyinfra.facts.server import Home
from pyinfra.operations import files

from core.operations.curl import install_script


def _expand_home(path: str) -> str:
    if path.startswith("~"):
        return path.replace("~", host.get_fact(Home), 1)
    return path


@operation()
def apply(source_path: str, data: dict):
    """Apply a chezmoi source folder, running chezmoi through mise."""
    yield StringCommand(
        'PATH="$HOME/.local/bin:$PATH"',
        "mise", "exec", "chezmoi@latest", "--",
        "chezmoi", "--source", QuoteString(_expand_home(source_path)),
        "--override-data", QuoteString(json.dumps(data)),
        "apply", "--force",
    )


@deploy("Sync and apply dotfiles")
def sync_and_apply(local_dir: Path, remote_dir: str, data: dict):
    install_script(
        name="Install mise",
        url="https://mise.run",
        creates="~/.local/bin/mise",
        binary="mise",
        env='MISE_INSTALL_PATH="$HOME/.local/bin/mise"',
    )

    dest = _expand_home(remote_dir)
    files.sync(name="Upload dotfiles", src=str(local_dir), dest=dest, delete=True)
    apply(name="Apply dotfiles", source_path=dest, data=data)
