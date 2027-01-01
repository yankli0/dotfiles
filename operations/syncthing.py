from shlex import quote
from time import sleep

from pyinfra import host, state
from pyinfra.api import FactBase, operation
from pyinfra.operations import systemd

PROXY_PORT = 18384
PROXY = "syncthing-proxy.service"


# The CLI's config getters may POST the full configuration. Read only the
# non-sensitive fields and presence of credentials on the target instead.
_READ_GUI = """
import subprocess
import xml.etree.ElementTree as ET

paths = subprocess.check_output(["syncthing", "paths"], text=True)
path = paths.splitlines()[1].strip()
try:
    gui = ET.parse(path).find("gui")
except FileNotFoundError:
    print("unconfigured")
else:
    print(gui.findtext("address"))
    print(gui.findtext("insecureSkipHostcheck", "false"))
    print(bool(gui.findtext("user") and gui.findtext("password")))
"""


class GuiSettings(FactBase[tuple[str, bool, bool] | None]):
    def requires_command(self) -> str:
        return "syncthing"

    def command(self) -> str:
        return f"python3 -c {quote(_READ_GUI)}"

    def process(self, output: list[str]) -> tuple[str, bool, bool] | None:
        if output == ["unconfigured"]:
            return None
        address, skip, authenticated = output
        if skip not in {"true", "false"} or authenticated not in {"True", "False"}:
            raise ValueError("Unexpected Syncthing GUI settings")
        return address, skip == "true", authenticated == "True"


class ProxyStatus(FactBase[str]):
    def command(self) -> str:
        return (
            "curl -sS --noproxy '*' --retry 4 --retry-connrefused --max-time 5 "
            "-H 'Host: check.tailnet.ts.net:8384' -o /dev/null -w '%{http_code}' "
            f"http://127.0.0.1:{PROXY_PORT}/meta.js"
        )


@operation()
def gui():
    """Bind the GUI to loopback and enforce Syncthing host checks."""
    settings = host.get_fact(GuiSettings)
    # A newly started user service may still be generating its first config.
    if state.is_executing:
        for _ in range(5):
            if settings is not None:
                break
            sleep(1)
            settings = host.get_fact(GuiSettings)
    if settings is None:
        if state.is_executing:
            raise RuntimeError("Wait for Syncthing to create its configuration and retry network")
        host.noop("Syncthing is not configured yet")
        return
    address, skip, _ = settings
    if address != "127.0.0.1:8384":
        yield "syncthing cli config gui raw-address set 127.0.0.1:8384"
    if skip:
        yield "syncthing cli config gui insecure-skip-host-check set false"


def authenticated() -> bool:
    settings = host.get_fact(GuiSettings)
    return settings == ("127.0.0.1:8384", False, True)


@operation()
def proxy_service():
    ready = authenticated()
    yield from systemd.service._inner(service=PROXY, user_mode=True, running=ready, enabled=ready)


def proxy_ready() -> bool:
    if not authenticated():
        host.noop("Set Syncthing GUI credentials locally and rerun network")
        return False
    if host.get_fact(ProxyStatus) not in {"401", "403"}:
        raise RuntimeError("Syncthing proxy did not reject anonymous access")
    return True
