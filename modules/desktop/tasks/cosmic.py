from pathlib import Path

from pyinfra import host
from pyinfra.api import deploy

from core.operations.cosmic import install_theme_bundle

THEMES_DIR = Path(__file__).resolve().parents[1] / "assets" / "themes"


@deploy("COSMIC theme")
def apply():
    if theme := ((host.data.desktop or {}).get("cosmic") or {}).get("theme"):
        install_theme_bundle(
            theme=theme,
            bundle_dir=THEMES_DIR / theme,
        )
