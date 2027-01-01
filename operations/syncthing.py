from shlex import quote
from textwrap import dedent
from time import sleep

from pyinfra import host, state
from pyinfra.api import FactBase, operation
from pyinfra.facts.server import Command
from pyinfra.operations import systemd

GUI_ADDRESS = "127.0.0.1:8384"
PROXY_PORT = 18384
PROXY = "syncthing-proxy.service"


class GuiSettings(FactBase[dict | None]):
    def requires_command(self) -> str:
        return "syncthing"

    def command(self) -> str:
        # CLI getters may POST configuration. Read XML locally and omit credentials.
        check = dedent("""\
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
        """)
        return f"python3 -c {quote(check)}"

    def process(self, output: list[str]) -> dict | None:
        if output == ["unconfigured"]:
            return None
        address, skip, authenticated = output
        if skip not in {"true", "false"} or authenticated not in {"True", "False"}:
            raise ValueError("Invalid Syncthing GUI settings")
        return {
            "address": address,
            "skip_host_check": skip == "true",
            "authenticated": authenticated == "True",
        }


def _gui_settings() -> dict | None:
    """Allow a newly started service time to generate its first configuration."""
    settings = host.get_fact(GuiSettings)
    if settings is not None or not state.is_executing:
        return settings

    for _ in range(5):
        sleep(1)
        settings = host.get_fact(GuiSettings)
        if settings is not None:
            return settings
    raise RuntimeError("Syncthing did not create its configuration. Check the user service")


@operation()
def gui():
    """Bind the GUI to loopback and enforce Syncthing host checks."""
    settings = _gui_settings()
    if settings is None:
        host.noop("Syncthing is not configured yet")
        return

    if settings["address"] != GUI_ADDRESS:
        yield f"syncthing cli config gui raw-address set {GUI_ADDRESS}"
    if settings["skip_host_check"]:
        yield "syncthing cli config gui insecure-skip-host-check set false"


def authenticated() -> bool:
    settings = host.get_fact(GuiSettings)
    return (
        settings is not None
        and settings["address"] == GUI_ADDRESS
        and not settings["skip_host_check"]
        and settings["authenticated"]
    )


@operation()
def proxy_service():
    ready = authenticated()
    yield from systemd.service._inner(service=PROXY, user_mode=True, running=ready, enabled=ready)


def proxy_ready() -> bool:
    if not authenticated():
        host.noop("Set Syncthing GUI credentials locally and rerun network")
        return False
    probe = (
        "curl -sS --noproxy '*' --retry 4 --retry-connrefused --max-time 5 "
        "-H 'Host: check.tailnet.ts.net:8384' -o /dev/null -w '%{http_code}' "
        f"http://127.0.0.1:{PROXY_PORT}/meta.js"
    )
    if host.get_fact(Command, command=probe) not in {"401", "403"}:
        raise RuntimeError("Syncthing proxy did not reject anonymous access")
    return True
