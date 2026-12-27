from pathlib import Path

from pyinfra import host
from pyinfra.api import deploy
from pyinfra.facts.server import Home
from pyinfra.operations import files, server


@deploy("Install COSMIC theme bundle")
def install_theme_bundle(theme: str, bundle_dir: Path | str):
    """Install or update a COSMIC theme bundle using built-in pyinfra file operations."""
    bundle = Path(bundle_dir)
    home = host.get_fact(Home)
    share = f"{home}/.local/share"
    cosmic_cfg = f"{home}/.config/cosmic"
    metainfo = f"com.system76.CosmicThemeBundle.{theme}.metainfo.xml"

    files.put(
        name=f"Install {theme} metainfo",
        src=str(bundle / metainfo),
        dest=f"{share}/metainfo/{metainfo}",
        create_remote_dir=True,
    )

    files.sync(
        name=f"Sync {theme} COSMIC config",
        src=str(bundle / "config" / "cosmic"),
        dest=cosmic_cfg,
    )

    bg_rel = Path(f"com.system76.CosmicThemeBundle.{theme}.Background") / "v1" / "base"
    if (bundle / "config" / "cosmic" / bg_rel).is_file():
        files.replace(
            name=f"Rewrite {theme} wallpaper paths",
            path=f"{cosmic_cfg}/{bg_rel.as_posix()}",
            text=r'Path\("data/',
            replace=f'Path("{share}/',
        )

    data_dir = bundle / "data"
    if data_dir.is_dir():
        data_sync = files.sync(
            name=f"Sync {theme} bundle data",
            src=str(data_dir),
            dest=share,
        )
        if (data_dir / "fonts").is_dir():
            server.shell(
                name="Rebuild font cache",
                commands=["command -v fc-cache >/dev/null 2>&1 && fc-cache -f || true"],
                _if=data_sync.did_change,
            )
