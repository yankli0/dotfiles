from pyinfra import host
from pyinfra.api import QuoteString, StringCommand, operation
from pyinfra.facts.files import File
from pyinfra.facts.server import Which

from infra.utils.paths import expand_home


@operation()
def install_script(
    url: str,
    creates: str,
    binary: str | None = None,
    shell: str = "sh",
    args: str = "",
    env: str = "",
):
    """Run a curl-piped installer if the binary and target file are missing."""
    if binary and host.get_fact(Which, binary):
        host.noop(f"{binary} is already installed")
        return

    if host.get_fact(File, expand_home(creates)):
        host.noop(f"{creates} already exists")
        return

    runner = f"{env} {shell}".strip()
    if args:
        runner += f" -s -- {args}"

    if creates.startswith("~/.local/bin/"):
        yield StringCommand("mkdir", "-p", '"$HOME/.local/bin"')

    pipeline = StringCommand("curl", "-fsSL", QuoteString(url), "|", runner)
    yield StringCommand("bash", "-o", "pipefail", "-c", QuoteString(pipeline))
