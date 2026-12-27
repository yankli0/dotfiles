import json
from pathlib import Path

from pyinfra import host
from pyinfra.api import QuoteString, StringCommand, deploy, operation
from pyinfra.operations import files

from infra.operations.mise import install as mise_install
from infra.utils.paths import expand_home


@operation()
def apply(source_path: str, data: dict | None = None):
    """Apply tracked chezmoi source files using chezmoi managed by mise."""
    parts: list[str | QuoteString] = [
        'PATH="$HOME/.local/bin:$PATH"',
        "mise",
        "exec",
        "chezmoi@latest",
        "--",
        "chezmoi",
        "--source",
        QuoteString(expand_home(source_path)),
    ]
    if data:
        parts.extend(["--override-data", QuoteString(json.dumps(data))])
    parts.append("apply")
    yield StringCommand(*parts)


@deploy("Sync and apply chezmoi dotfiles")
def sync_and_apply(local_dir: Path | str, remote_dir: str, data: dict | None = None):
    """Ensure mise is installed, sync local chezmoi files on remote hosts, and apply."""
    mise_install()

    if host.name == "@local":
        source_path = str(local_dir)
    else:
        source_path = expand_home(remote_dir)
        files.sync(
            name="Sync local chezmoi files to host",
            src=str(local_dir),
            dest=source_path,
            delete=True,
        )

    apply(
        name="Apply repository chezmoi files",
        source_path=source_path,
        data=data,
    )
