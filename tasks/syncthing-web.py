from pyinfra import host
from pyinfra.api import OperationError
from pyinfra.facts.server import Command, Home
from pyinfra.operations import dnf, files, systemd

from lib import tailscale

proxy_port = 18384
proxy = "syncthing-proxy.service"
home = host.get_fact(Home)


def anonymous_status(port: int, hostname: str) -> str:
    # /meta.js is public when GUI authentication is off.
    return host.get_fact(
        Command,
        command=(
            "curl --disable --silent --show-error --noproxy '*' --max-time 5 "
            f"--header 'Host: {hostname}:8384' --output /dev/null --write-out '%{{http_code}}' "
            f"http://127.0.0.1:{port}/meta.js"
        ),
    )


def gui_protected() -> bool:
    listeners = host.get_fact(Command, command="ss -H -ltn 'sport = :8384'")
    return (
        [line.split()[3] for line in listeners.splitlines()] == ["127.0.0.1:8384"]
        and anonymous_status(8384, "127.0.0.1") == "401"
        and anonymous_status(8384, "invalid.example") == "403"
    )


def proxy_ready() -> bool:
    if not gui_protected():
        raise OperationError("Check Syncthing GUI credentials, loopback binding and host checks")
    if anonymous_status(proxy_port, "check.tailnet.ts.net") not in {"401", "403"}:
        raise OperationError("Syncthing proxy did not reject anonymous access")
    return True


# Caddy loopback proxy
dnf.packages(name="Install Caddy and GUI checks", packages=["caddy", "curl", "iproute"], _sudo=True)

config = files.template(
    name="Configure loopback Caddy",
    src="files/syncthing/Caddyfile.j2",
    proxy_port=proxy_port,
    dest=f"{home}/.config/syncthing-proxy/Caddyfile",
    create_remote_dir=True,
)

unit = files.put(
    name="Install Syncthing proxy unit",
    src=f"files/syncthing/{proxy}",
    dest=f"{home}/.config/systemd/user/{proxy}",
    create_remote_dir=True,
)

systemd.daemon_reload(name="Reload proxy unit", user_mode=True, _if=unit.did_change)

systemd.service(
    name="Disable the proxy if the GUI is unprotected",
    service=proxy,
    running=False,
    enabled=False,
    user_mode=True,
    _if=lambda: not gui_protected(),
)

systemd.service(
    name="Enable the authenticated GUI proxy",
    service=proxy,
    running=True,
    enabled=True,
    user_mode=True,
    _if=gui_protected,
)

systemd.service(
    name="Restart the proxy after configuration changes",
    service=proxy,
    restarted=True,
    user_mode=True,
    _if=lambda: (unit.did_change() or config.did_change()) and gui_protected(),
)

tailscale.serve(
    name="Publish the authenticated Syncthing proxy over Tailscale HTTPS",
    https_port=host.data.syncthing_https_port,
    target=proxy_port,
    _sudo=True,
    _if=proxy_ready,
)
