import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def collect_dotfiles(machine: str, modules: list[str]) -> Path:
    """Merge modules/<name>/dotfiles of the picked modules into one chezmoi source."""
    out = ROOT / "build" / machine
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    owners: dict[Path, str] = {}

    for name in modules:
        source = ROOT / "modules" / name / "dotfiles"
        for path in source.rglob("*"):
            if not path.is_file():
                continue
            relative = path.relative_to(source)
            if relative in owners:
                raise ValueError(f"{relative}: owned by {owners[relative]} and {name}")
            owners[relative] = name
            target = out / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
    return out
