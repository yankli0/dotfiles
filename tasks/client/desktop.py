from collections.abc import Callable

from pyinfra import host

from operations.cosmic import install_theme_bundle
from operations.paths import expand_home


def install_cosmic_bundle(theme: str) -> None:
    dotfiles_dir = expand_home(host.data.dotfiles_repo_dir)
    install_theme_bundle(
        name=f"Install COSMIC theme bundle ({theme})",
        theme=theme,
        bundle_dir=f"{dotfiles_dir}/assets/{theme}",
    )


THEME_INSTALLERS: dict[tuple[str | None, str | None], Callable[[str], None]] = {
    ("cosmic", "cosmic_bundle"): install_cosmic_bundle,
}


def apply_desktop_config(desktop: dict | None) -> None:
    if not desktop:
        return

    key = (desktop.get("type"), desktop.get("theme_source"))
    installer = THEME_INSTALLERS.get(key)
    if installer is None:
        raise ValueError(f"Unsupported desktop config: type={key[0]!r}, theme_source={key[1]!r}")

    theme = desktop.get("theme")
    if not theme:
        raise ValueError("Desktop config requires a non-empty 'theme'")

    installer(theme)


apply_desktop_config(host.data.get("desktop"))
