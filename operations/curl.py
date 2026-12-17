import shlex

from pyinfra import host
from pyinfra.api import operation
from pyinfra.facts.files import File
from pyinfra.facts.server import Home


@operation()
def install_script(url, creates, shell="sh", args="", env=""):
    """Run a curl-piped installer if the target file does not exist."""
    home = host.get_fact(Home)
    if host.get_fact(File, creates.replace("~/", f"{home}/", 1)):
        return

    runner = f"{env} {shell}".strip()
    if args:
        runner += f" -s -- {args}"

    yield 'mkdir -p "$HOME/.local/bin"'
    yield f"bash -o pipefail -c {shlex.quote(f'curl -fsSL {shlex.quote(url)} | {runner}')}"
