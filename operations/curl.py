import shlex

from pyinfra import host
from pyinfra.api import operation
from pyinfra.facts.files import File
from pyinfra.facts.server import Which

from operations.paths import expand_home


@operation()
def install_script(url, creates, binary=None, shell="sh", args="", env=""):
    """Run a curl-piped installer if the binary and target file are missing."""
    if binary and host.get_fact(Which, binary):
        return
    if host.get_fact(File, expand_home(creates)):
        return

    runner = f"{env} {shell}".strip()
    if args:
        runner += f" -s -- {args}"

    if creates.startswith("~/.local/bin/"):
        yield 'mkdir -p "$HOME/.local/bin"'
    yield (
        f"bash -o pipefail -c "
        f"{shlex.quote(f'curl -fsSL {shlex.quote(url)} | {runner}')}"
    )
