import shlex

from pyinfra.api import operation

from operations.curl import install_script
from operations.paths import expand_home


def install(name="Install mise"):
    """Install mise to the user's local bin directory if it is missing."""
    install_script(
        name=name,
        url="https://mise.run",
        creates="~/.local/bin/mise",
        binary="mise",
        env='MISE_INSTALL_PATH="$HOME/.local/bin/mise"',
    )


@operation()
def install_tools(config_dir):
    """Install the tools declared in the shared mise config."""
    resolved_dir = expand_home(config_dir)
    yield f'PATH="$HOME/.local/bin:$PATH" mise -C {shlex.quote(resolved_dir)} install'
