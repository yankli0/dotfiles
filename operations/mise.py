from pyinfra import host
from pyinfra.api import operation
from pyinfra.facts.server import Which


@operation()
def install():
    """Install mise to the user's local bin directory if it is missing."""
    if host.get_fact(Which, "mise"):
        return

    yield 'mkdir -p "$HOME/.local/bin"'
    yield 'curl -fsSL https://mise.run | MISE_INSTALL_PATH="$HOME/.local/bin/mise" sh'


@operation()
def install_tools(config_dir):
    """Install the tools declared in the shared mise config."""
    config_dir = config_dir.replace("~/", "$HOME/", 1)
    yield f'PATH="$HOME/.local/bin:$PATH" mise -C "{config_dir}" install'
