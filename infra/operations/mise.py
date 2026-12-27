from pyinfra.api import QuoteString, StringCommand, deploy, operation

from infra.operations.curl import install_script
from infra.utils.paths import expand_home


@deploy("Install mise")
def install():
    """Install mise to ~/.local/bin/mise if missing."""
    install_script(
        name="Install mise",
        url="https://mise.run",
        creates="~/.local/bin/mise",
        binary="mise",
        env='MISE_INSTALL_PATH="$HOME/.local/bin/mise"',
    )


@operation()
def install_tools(config_dir: str):
    """Trust the mise config and install all declared tools."""
    resolved_dir = expand_home(config_dir)
    yield StringCommand('PATH="$HOME/.local/bin:$PATH"', "mise", "trust", QuoteString(f"{resolved_dir}/.mise.toml"))
    yield StringCommand('PATH="$HOME/.local/bin:$PATH"', "mise", "-C", QuoteString(resolved_dir), "install")
