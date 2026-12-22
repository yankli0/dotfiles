import shlex

from pyinfra import host
from pyinfra.api import operation
from pyinfra.facts.files import File

from operations.paths import expand_home


@operation()
def install_theme_bundle(theme: str, bundle_dir: str):
    """Install a COSMIC theme bundle into user XDG directories if not already installed."""
    home = expand_home("~")
    remote_bundle = expand_home(bundle_dir)
    metainfo_name = f"com.system76.CosmicThemeBundle.{theme}.metainfo.xml"

    if host.get_fact(File, f"{home}/.local/share/metainfo/{metainfo_name}"):
        return

    yield (
        f"mkdir -p {shlex.quote(f'{home}/.local/share/metainfo')} "
        f"{shlex.quote(f'{home}/.config/cosmic')}"
    )
    yield (
        f"cp -f {shlex.quote(f'{remote_bundle}/{metainfo_name}')} "
        f"{shlex.quote(f'{home}/.local/share/metainfo/{metainfo_name}')}"
    )
    yield (
        f"cp -a {shlex.quote(f'{remote_bundle}/config/cosmic')}/. "
        f"{shlex.quote(f'{home}/.config/cosmic')}/"
    )
    bg_base = f"{home}/.config/cosmic/com.system76.CosmicThemeBundle.{theme}.Background/v1/base"
    sed_expr = f's|Path("data/|Path("{home}/.local/share/|g'
    yield f"if [ -f {shlex.quote(bg_base)} ]; then sed -i {shlex.quote(sed_expr)} {shlex.quote(bg_base)}; fi"
    yield (
        f"if [ -d {shlex.quote(f'{remote_bundle}/data')} ]; then "
        f"cp -a {shlex.quote(f'{remote_bundle}/data')}/. {shlex.quote(f'{home}/.local/share')}/; "
        f"fi"
    )
    yield (
        f"if [ -d {shlex.quote(f'{remote_bundle}/data/fonts')} ] && command -v fc-cache >/dev/null 2>&1; then "
        f"fc-cache -f; fi"
    )
