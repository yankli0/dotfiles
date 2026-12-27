from pyinfra import host
from pyinfra.facts.server import Home


def expand_home(path: str) -> str:
    """Expand a leading ~ or ~/ using the remote host's Home fact."""
    if path == "~":
        return host.get_fact(Home)
    if path.startswith("~/"):
        return f"{host.get_fact(Home)}/{path[2:]}"
    return path
