from dataclasses import dataclass, field
import json
from pathlib import Path

from pyinfra import host
from pyinfra.api import QuoteString, StringCommand, deploy, operation
from pyinfra.facts.server import Home
from pyinfra.operations import files

from ops.curl import install_script


@dataclass(frozen=True)
class ChezmoiLink:
    files: tuple[str, ...] = ()
    data: dict = field(default_factory=dict)


def _expand_home(path: str) -> str:
    if path.startswith("~"):
        return path.replace("~", host.get_fact(Home), 1)
    return path


def _files_under(home_dir: Path, target: Path) -> list[str]:
    if target.is_file():
        return [target.relative_to(home_dir).as_posix()]
    return [p.relative_to(home_dir).as_posix() for p in target.rglob("*") if p.is_file()]


def validate_links(home_dir: Path, declared: dict[str, tuple[str, ...]]) -> None:
    """Ensure every managed file in home/ is claimed by exactly one module."""
    entries = [e for mod_files in declared.values() for e in mod_files]
    missing = [e for e in entries if not (home_dir / e).exists()]
    assert not missing, f"Missing in home/: {missing}"

    claimed = [f for e in entries for f in _files_under(home_dir, home_dir / e)]
    assert len(claimed) == len(set(claimed)), "Duplicate claims in link.py"

    actual = {f for f in _files_under(home_dir, home_dir) if not f.startswith(".chezmoi")}
    unclaimed = sorted(actual - set(claimed))
    assert not unclaimed, f"Unclaimed in home/: {unclaimed}"


@operation()
def apply(source_path: str, data: dict | None = None, paths: list[str] | None = None):
    """Apply tracked chezmoi source files using chezmoi managed by mise."""
    resolved = _expand_home(source_path)
    override = ["--override-data", QuoteString(json.dumps(data))] if data else []
    source_args = ["--source-path", *(QuoteString(f"{resolved}/{p}") for p in paths)] if paths else []

    yield StringCommand(
        'PATH="$HOME/.local/bin:$PATH"',
        "mise", "exec", "chezmoi@latest", "--",
        "chezmoi", "--source", QuoteString(resolved),
        *override,
        "apply",
        *source_args,
    )


@deploy("Sync and apply chezmoi dotfiles")
def sync_and_apply(
    local_dir: Path | str,
    remote_dir: str,
    data: dict | None = None,
    paths: list[str] | None = None,
):
    """Ensure mise is installed, sync chezmoi source to host, and apply."""
    install_script(
        name="Install mise",
        url="https://mise.run",
        creates="~/.local/bin/mise",
        binary="mise",
        env='MISE_INSTALL_PATH="$HOME/.local/bin/mise"',
    )

    source_path = _expand_home(remote_dir)
    files.sync(
        name="Sync local chezmoi files to host",
        src=str(Path(local_dir) / "home"),
        dest=source_path,
        delete=True,
    )
    apply(
        name="Apply repository chezmoi files",
        source_path=source_path,
        data=data,
        paths=paths,
    )
