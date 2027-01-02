import re
from io import StringIO
from pathlib import Path
from shlex import quote

from pyinfra import host
from pyinfra.api import deploy, operation
from pyinfra.facts.files import File
from pyinfra.facts.server import Command, Home, Which
from pyinfra.operations import files, server

CAPS_LOCK = {
    "ctrl": "ctrl:nocaps",
    "swap_with_ctrl": "ctrl:swapcaps",
    "escape": "caps:escape",
    "swap_with_escape": "caps:swapescape",
    "backspace": "caps:backspace",
    "super": "caps:super",
    "menu": "caps:menu",
    "disabled": "caps:none",
}

DEFAULT_XKB_CONFIG = """(
    rules: "",
    model: "",
    layout: "",
    variant: "",
    options: None,
    repeat_delay: 600,
    repeat_rate: 25,
)"""


def _keyboard_config(current: str, caps_lock: str) -> str:
    selected = CAPS_LOCK[caps_lock]

    field = re.search(r'\boptions\s*:\s*(None|Some\(\s*"([^"]*)"\s*\))', current)
    if field is None:
        raise ValueError("Missing or unsupported options in COSMIC xkb_config")

    options = [key for key in (field.group(2) or "").split(",") if key]
    caps = [key for key in options if key.startswith("caps:") or key in CAPS_LOCK.values()]
    if caps == [selected]:
        return current

    options = [key for key in options if key not in caps]
    options.append(selected)
    value = f'Some("{",".join(options)}")'
    return current[: field.start(1)] + value + current[field.end(1) :]


@operation()
def keyboard(caps_lock: str | None):
    """Configure Caps Lock while preserving unrelated XKB options."""
    if caps_lock is None:
        host.noop("Leave Caps Lock unchanged")
        return

    home = host.get_fact(Home)
    path = f"{home}/.config/cosmic/com.system76.CosmicComp/v1/xkb_config"

    info = host.get_fact(File, path)
    if info is False:
        raise ValueError(f"Expected a regular file at {path}")

    current = DEFAULT_XKB_CONFIG
    if info is not None:
        current = host.get_fact(Command, command=f"cat -- {quote(path)}") or ""

    updated = _keyboard_config(current, caps_lock)
    if updated == current:
        host.noop("COSMIC keyboard settings already match")
        return

    yield from files.put._inner(src=StringIO(updated), dest=path, create_remote_dir=True)


@deploy("Install COSMIC theme bundle")
def theme(theme: str):
    """Install or update a COSMIC theme bundle using built-in pyinfra file operations."""
    bundle = Path("files/cosmic") / theme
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
    if not data_dir.is_dir():
        return

    data_sync = files.sync(
        name=f"Sync {theme} bundle data",
        src=str(data_dir),
        dest=share,
    )

    if (data_dir / "fonts").is_dir():
        server.shell(
            name="Rebuild font cache",
            commands=["fc-cache -f"],
            _if=lambda: data_sync.did_change() and bool(host.get_fact(Which, "fc-cache")),
        )
