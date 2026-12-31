from shlex import quote

from pyinfra import host
from pyinfra.api import QuoteString, StringCommand, operation
from pyinfra.facts.files import File
from pyinfra.facts.server import Home, Which


@operation()
def install(url: str, creates: str, binary: str):
    """Run an official shell installer once, after a successful download."""
    home = host.get_fact(Home)
    if not home:
        raise RuntimeError("Cannot determine install directory")
    path = creates.replace("~/", f"{home}/", 1)
    if host.get_fact(Which, binary) or host.get_fact(File, path):
        host.noop(f"{binary} is already installed")
        return

    script = f'installer=$(curl -fsSL -- {quote(url)}) && printf "%s\\n" "$installer" | sh'
    yield StringCommand("sh", "-c", QuoteString(script))
