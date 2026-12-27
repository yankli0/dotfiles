from pathlib import Path

from pyinfra import host

from infra.operations.cosmic import install_theme_bundle

ASSETS_DIR = Path(__file__).resolve().parents[2] / "assets" / "cosmic-themes"
theme = host.data.desktop["cosmic_theme"]

install_theme_bundle(
    theme=theme,
    bundle_dir=ASSETS_DIR / theme,
)
