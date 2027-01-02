from shlex import quote

from pyinfra import host
from pyinfra.api import operation
from pyinfra.facts.files import File
from pyinfra.facts.server import Which


@operation()
def install(url: str, creates: str, binary: str):
    """Run an official shell installer once, after a successful download."""
    if host.get_fact(Which, binary) or host.get_fact(File, creates):
        host.noop(f"{binary} is already installed")
        return

    yield f'installer=$(curl -fsSL -- {quote(url)}) && printf "%s\\n" "$installer" | sh'
