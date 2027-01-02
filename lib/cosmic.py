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


# COSMIC stores XKB options as None or Some("option1,option2") in a RON record.
XKB_OPTIONS = re.compile(
    r"\boptions\s*:\s*"
    r'(?P<value>None|Some\(\s*"(?P<options>[^"]*)"\s*\))'
    r"(?=\s*[,)])"
)


def _keyboard_config(current: str, caps_lock: str) -> str:
    """Replace only the options value, preserving layout, variant and formatting."""
    field = XKB_OPTIONS.search(current)
    if field is None:
        raise ValueError("Missing or unsupported options in COSMIC xkb_config")

    # ctrl:nocaps and ctrl:swapcaps also remap Caps Lock. Preserve other ctrl: options.
    existing_caps = []
    other_options = []
    raw_options = field["options"] or ""
    for option in raw_options.split(","):
        option = option.strip()
        if option.startswith("caps:") or option in CAPS_LOCK.values():
            existing_caps.append(option)
        elif option:
            other_options.append(option)

    desired = CAPS_LOCK[caps_lock]
    if existing_caps == [desired]:
        return current

    updated = ",".join([*other_options, desired])
    start, end = field.span("value")
    return current[:start] + f'Some("{updated}")' + current[end:]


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
    """Install a complete bundle with its wallpaper settings, data and fonts."""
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

    # Sync everything except the wallpaper setting, which needs an absolute path.
    config = (bundle / "config" / "cosmic").resolve()
    background = config / f"com.system76.CosmicThemeBundle.{theme}.Background/v1/base"

    files.sync(
        name=f"Sync {theme} COSMIC config",
        src=str(config),
        delete=False,
        dest=cosmic_cfg,
        exclude=str(background),
    )

    content = background.read_text().replace('Path("data/', f'Path("{share}/')
    files.put(
        name=f"Install {theme} wallpaper settings",
        src=StringIO(content),
        dest=f"{cosmic_cfg}/{background.relative_to(config)}",
        create_remote_dir=True,
    )

    data_dir = bundle / "data"

    # Track fonts separately so wallpaper changes never trigger a cache rebuild.
    files.sync(
        name=f"Sync {theme} bundle data",
        src=str(data_dir),
        dest=share,
        exclude_dir="fonts",
        delete=False,
    )

    fonts = files.sync(
        name=f"Sync {theme} fonts",
        src=str(data_dir / "fonts"),
        dest=f"{share}/fonts",
        delete=False,
    )
    server.shell(
        name="Rebuild font cache",
        commands=["fc-cache -f"],
        _if=lambda: fonts.did_change() and bool(host.get_fact(Which, "fc-cache")),
    )
