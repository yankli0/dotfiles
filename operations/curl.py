from pyinfra import host
from pyinfra.api import QuoteString, StringCommand, operation
from pyinfra.facts.files import File
from pyinfra.facts.server import Home, Which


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

    home = host.get_fact(Home) or ""
    creates_path = creates.replace("~", home, 1) if creates.startswith("~") else creates
    if host.get_fact(File, creates_path):
        host.noop(f"{creates} already exists")
        return

    runner = f"{env} {shell}".strip()
    if args:
        runner += f" -s -- {args}"

    if creates.startswith("~/.local/bin/"):
        yield StringCommand("mkdir", "-p", '"$HOME/.local/bin"')

    pipeline = StringCommand("curl", "-fsSL", QuoteString(url), "|", runner)
    yield StringCommand("bash", "-o", "pipefail", "-c", QuoteString(pipeline))
