"""Restrict the Syncthing GUI and manage its authenticated loopback proxy."""

from collections.abc import Callable

from pyinfra import host, state
from pyinfra.api import OperationError, operation
from pyinfra.operations import systemd

from facts.syncthing import Gui, ProxyStatus, read_gui

GUI_ADDRESS = "127.0.0.1:8384"
PROXY_PORT = 18384
PROXY = "syncthing-proxy.service"


# The proxy requires all three settings. Credentials stay under user control.
PROTECTED_GUI = Gui(address=GUI_ADDRESS, skip_host_check=False, authenticated=True)


@operation()
def gui():
    """Bind the GUI to loopback and enforce Syncthing host checks."""
    settings = read_gui(wait=state.is_executing)
    if settings is None:
        host.noop("Syncthing is not configured yet")
        return

    if settings.address != GUI_ADDRESS:
        yield f"syncthing cli config gui raw-address set {GUI_ADDRESS}"

    if settings.skip_host_check:
        yield "syncthing cli config gui insecure-skip-host-check set false"


@operation()
def proxy_service(restart: Callable[[], bool]):
    """Stop and disable the proxy whenever the GUI is unprotected."""
    ready = read_gui() == PROTECTED_GUI

    yield from systemd.service._inner(
        service=PROXY,
        user_mode=True,
        running=ready,
        enabled=ready,
        restarted=ready and restart(),
    )


def proxy_ready() -> bool:
    """Recheck the GUI and verify anonymous requests fail before publishing."""
    if read_gui() != PROTECTED_GUI:
        host.noop("Set Syncthing GUI credentials locally and rerun network")
        return False

    status = host.get_fact(ProxyStatus, port=PROXY_PORT)
    if status not in {"401", "403"}:
        raise OperationError("Syncthing proxy did not reject anonymous access")

    return True
