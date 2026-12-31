from io import StringIO
from pathlib import Path

from pyinfra import host
from pyinfra.api import deploy
from pyinfra.facts.server import Home
from pyinfra.operations import files, server


@deploy("Install COSMIC theme bundle")
def configure(theme: str, bundle_dir: Path | str):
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

    config = bundle / "config" / "cosmic"
    background = config / f"com.system76.CosmicThemeBundle.{theme}.Background/v1/base"
    files.sync(
        name=f"Sync {theme} COSMIC config",
        src=str(config),
        dest=cosmic_cfg,
        exclude=str(background.resolve()),
    )
    if background.is_file():
        content = background.read_text().replace('Path("data/', f'Path("{share}/')
        files.put(
            name=f"Install {theme} wallpaper settings",
            src=StringIO(content),
            dest=f"{cosmic_cfg}/{background.relative_to(config)}",
            create_remote_dir=True,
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
                commands=["if command -v fc-cache >/dev/null; then fc-cache -f; fi"],
                _if=data_sync.did_change,
            )
