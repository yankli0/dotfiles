"""Inspect Syncthing without reading credentials into pyinfra."""

from dataclasses import dataclass
from shlex import quote
from time import sleep

from pyinfra import host, state
from pyinfra.api import FactBase, FactError
from pyinfra.facts.files import File
from pyinfra.facts.server import Command, Which


@dataclass(frozen=True)
class Gui:
    address: str
    skip_host_check: bool
    authenticated: bool


def read_gui(*, wait: bool = False) -> Gui | None:
    if not state.is_executing and not host.get_fact(Which, "syncthing"):
        return None

    path = _config_path()
    info = host.get_fact(File, path)

    # First startup can take a few seconds to write config.xml.
    retries = 5 if wait else 0
    while info is None and retries:
        sleep(1)
        info = host.get_fact(File, path)
        retries -= 1

    if info is None and wait:
        raise FactError("Syncthing did not create its configuration. Check the user service")
    if info is False:
        raise FactError(f"Expected a regular file at {path}")

    return host.get_fact(GuiSettings, path=path) if info is not None else None


def _config_path() -> str:
    paths = host.get_fact(Command, command="syncthing paths")
    lines = paths.splitlines()
    if len(lines) < 2 or not lines[1].strip().startswith("/"):
        raise FactError("Unexpected Syncthing configuration path")
    return lines[1].strip()


class GuiSettings(FactBase[Gui]):
    # Read only non-secret fields. Syncthing CLI getters can POST configuration.
    query = """
        concat(
            /configuration/gui/address, '|',
            /configuration/gui/insecureSkipHostcheck, '|',
            boolean(/configuration/gui/user[string-length(.) > 0] and
                    /configuration/gui/password[string-length(.) > 0])
        )
    """

    def command(self, path: str) -> str:
        return f"xmllint --nonet --xpath {quote(self.query)} {quote(path)} 2>/dev/null"

    def process(self, output: list[str]) -> Gui:
        address, skip, authenticated = output[0].split("|")
        # An omitted insecureSkipHostcheck defaults to false.
        flags = {"true", "false"}
        skip = skip or "false"
        if not address or skip not in flags or authenticated not in flags:
            raise FactError("Invalid Syncthing GUI settings")

        return Gui(address, skip == "true", authenticated == "true")


class ProxyStatus(FactBase[str]):
    """HTTP status for an anonymous request with a tailnet Host header."""

    def command(self, port: int) -> str:
        return (
            "curl -sS --noproxy '*' --retry 4 --retry-connrefused --max-time 5 "
            "-H 'Host: check.tailnet.ts.net:8384' -o /dev/null -w '%{http_code}' "
            f"http://127.0.0.1:{port}/meta.js"
        )
