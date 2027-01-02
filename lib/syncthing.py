"""Keep Syncthing local and publish only an authenticated GUI."""

from collections.abc import Callable
from shlex import quote
from time import sleep

from pyinfra import host, state
from pyinfra.api import FactBase, FactError, OperationError, operation
from pyinfra.facts.files import File
from pyinfra.facts.server import Command, Which
from pyinfra.operations import systemd

GUI_ADDRESS = "127.0.0.1:8384"
PROXY_PORT = 18384
PROXY = "syncthing-proxy.service"


class GuiSettings(FactBase[dict]):
    """Evaluate credential presence on the target. Never return the user or password."""

    def command(self, path: str) -> str:
        query = """
            concat(
                /configuration/gui/address, '|',
                /configuration/gui/insecureSkipHostcheck, '|',
                boolean(/configuration/gui/user[string-length(.) > 0] and
                        /configuration/gui/password[string-length(.) > 0])
            )
        """
        # Suppress parser diagnostics that might quote lines from config.xml.
        return f"xmllint --nonet --xpath {quote(query)} {quote(path)} 2>/dev/null"

    def process(self, output: list[str]) -> dict:
        fields = "\n".join(output).split("|")
        if len(fields) != 3:
            raise FactError("Unexpected Syncthing GUI settings")
        address, skip, authenticated = fields
        if (
            not address
            or skip not in {"", "true", "false"}
            or authenticated not in {"true", "false"}
        ):
            raise FactError("Invalid Syncthing GUI settings")
        return {
            "address": address,
            "skip_host_check": skip == "true",
            "authenticated": authenticated == "true",
        }


def read_gui() -> dict | None:
    if not state.is_executing and (
        not host.get_fact(Which, "syncthing") or not host.get_fact(Which, "xmllint")
    ):
        return None

    paths = host.get_fact(Command, command="syncthing paths").splitlines()
    path = paths[1].strip() if len(paths) >= 2 else ""
    if not path.startswith("/") or not path.endswith("/config.xml"):
        raise FactError("Unexpected Syncthing configuration path")

    # The user service writes config.xml on first startup.
    for attempt in range(6):
        info = host.get_fact(File, path)
        if info is False:
            raise FactError(f"Expected a regular file at {path}")
        if info is not None:
            return host.get_fact(GuiSettings, path=path)
        if not state.is_executing or attempt == 5:
            break
        sleep(1)
    return None


@operation()
def gui():
    """Change only the address and host check. Credentials stay under user control."""
    settings = read_gui()
    if settings is None and not state.is_executing:
        return
    if settings is None:
        raise OperationError("Syncthing did not create config.xml. Check the user service")

    if settings["address"] != GUI_ADDRESS:
        yield f"syncthing cli config gui raw-address set {GUI_ADDRESS}"
    if settings["skip_host_check"]:
        yield "syncthing cli config gui insecure-skip-host-check set false"


def _gui_protected() -> bool:
    return read_gui() == {
        "address": GUI_ADDRESS,
        "skip_host_check": False,
        "authenticated": True,
    }


@operation()
def proxy_service(restart: Callable[[], bool]):
    """Stop and disable Caddy if the GUI loses protection."""
    protected = _gui_protected()
    yield from systemd.service._inner(
        service=PROXY,
        user_mode=True,
        running=protected,
        enabled=protected,
        restarted=protected and restart(),
    )


def proxy_ready() -> bool:
    """Require both a protected configuration and a live rejection before Serve."""
    if not _gui_protected():
        host.noop("Set Syncthing GUI credentials locally and rerun network")
        return False

    # /meta.js is public when GUI authentication is off.
    probe = (
        "curl --silent --show-error --noproxy '*' --retry 4 --retry-connrefused --max-time 5 "
        "--header 'Host: check.tailnet.ts.net:8384' --output /dev/null --write-out '%{http_code}' "
        f"http://127.0.0.1:{PROXY_PORT}/meta.js"
    )
    status = host.get_fact(Command, command=probe)
    if status not in {"401", "403"}:
        raise OperationError("Syncthing proxy did not reject anonymous access")
    return True
