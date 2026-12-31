from shlex import quote
from time import sleep

from pyinfra import host, state
from pyinfra.api import FactBase, deploy, operation
from pyinfra.facts.server import Home
from pyinfra.operations import dnf, files, systemd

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
            "http://127.0.0.1:18384/rest/system/status"
        )


@deploy("Install Syncthing and its loopback proxy")
def install():
    dnf.packages(name="Install Syncthing and Caddy", packages=["syncthing", "caddy"], _sudo=True)


@deploy("Enable Syncthing")
def enable():
    systemd.service(
        name="Start Syncthing",
        service="syncthing.service",
        running=True,
        enabled=True,
        user_mode=True,
    )


@operation()
def _secure_gui():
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


def _authenticated() -> bool:
    settings = host.get_fact(GuiSettings)
    return settings == ("127.0.0.1:8384", False, True)


@operation()
def _proxy_service():
    ready = _authenticated()
    yield from systemd.service._inner(service=PROXY, user_mode=True, running=ready, enabled=ready)


def proxy_ready() -> bool:
    if not _authenticated():
        host.noop("Set Syncthing GUI credentials locally and rerun network")
        return False
    if host.get_fact(ProxyStatus) not in {"401", "403"}:
        raise RuntimeError("Syncthing proxy did not reject anonymous access")
    return True


@deploy("Configure Syncthing GUI")
def configure():
    _secure_gui(name="Enforce loopback and GUI host validation")
    home = host.get_fact(Home)
    config = files.put(
        name="Configure loopback Caddy",
        src="files/syncthing/Caddyfile",
        dest=f"{home}/.config/syncthing-proxy/Caddyfile",
        create_remote_dir=True,
    )
    unit = files.put(
        name="Install Syncthing proxy unit",
        src=f"files/syncthing/{PROXY}",
        dest=f"{home}/.config/systemd/user/{PROXY}",
        create_remote_dir=True,
    )
    systemd.daemon_reload(name="Reload proxy unit", user_mode=True, _if=unit.did_change)
    systemd.service(
        name="Restart changed proxy",
        service=PROXY,
        user_mode=True,
        restarted=True,
        _if=lambda: (unit.did_change() or config.did_change()) and _authenticated(),
    )
    _proxy_service(name="Run the GUI proxy only with authentication")
