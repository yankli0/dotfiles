from shlex import quote

from pyinfra import host
from pyinfra.api import operation
from pyinfra.facts.server import Command


@operation()
def install(url: str, creates: str, binary: str):
    """Run an official shell installer once, after a successful download."""
    if host.get_fact(Command, command=f"if test -x {quote(creates)}; then echo installed; fi"):
        host.noop(f"{binary} is already installed")
        return

    yield (
        f'installer=$(curl -fsSL -- {quote(url)}) && printf "%s\\n" "$installer" | sh'
        f" && test -x {quote(creates)}"
    )
