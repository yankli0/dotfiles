import json
from pathlib import Path

from pyinfra import host
from pyinfra.api import QuoteString, StringCommand, deploy, operation
from pyinfra.facts.server import Home
from pyinfra.operations import files

from ops.curl import install_script


@operation()
def apply(source_path: str, data: dict | None = None):
    """Apply tracked chezmoi source files using chezmoi managed by mise."""
    home = host.get_fact(Home)
    resolved = source_path.replace("~", home, 1) if source_path.startswith("~") else source_path

    parts: list[str | QuoteString] = [
        'PATH="$HOME/.local/bin:$PATH"',
        "mise",
        "exec",
        "chezmoi@latest",
        "--",
        "chezmoi",
        "--source",
        QuoteString(resolved),
    ]
    if data:
        parts.extend(["--override-data", QuoteString(json.dumps(data))])
    parts.append("apply")
    yield StringCommand(*parts)


@deploy("Sync and apply chezmoi dotfiles")
def sync_and_apply(local_dir: Path | str, remote_dir: str, data: dict | None = None):
    """Ensure mise is installed, sync chezmoi source to remote hosts, and apply."""
    install_script(
        name="Install mise",
        url="https://mise.run",
        creates="~/.local/bin/mise",
        binary="mise",
        env='MISE_INSTALL_PATH="$HOME/.local/bin/mise"',
    )

    local_root = Path(local_dir)
    if host.name == "@local":
        source_path = str(local_root)
    else:
        home = host.get_fact(Home)
        source_path = remote_dir.replace("~", home, 1) if remote_dir.startswith("~") else remote_dir
        files.sync(
            name="Sync local chezmoi files to host",
            src=str(local_root / "home"),
            dest=source_path,
            delete=True,
        )

    apply(
        name="Apply repository chezmoi files",
        source_path=source_path,
        data=data,
    )
