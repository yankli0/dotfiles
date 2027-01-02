import socket
from os import environ

from pyinfra.api.exceptions import PyinfraError

from group_data.workstations import desktop as _defaults

_local = None
if "target" in environ:
    if environ["target"] == "@local":
        _local = environ["hostname"] or socket.gethostname().split(".")[0]
    elif environ["hostname"]:
        raise PyinfraError("--hostname is only valid for @local")


def _host(name: str, **data):
    return ("@local" if name == _local else name, {"machine_name": name, **data})


workstations = [
    _host(
        "brisingamen",
        desktop={
            "cosmic": _defaults["cosmic"] | {"theme": "brisingamen"},
            "ghostty": {"theme": "Catppuccin Mocha"},
        },
    ),
    _host(
        "gleipnir",
        desktop={
            "cosmic": _defaults["cosmic"] | {"theme": "gleipnir"},
            "ghostty": {"theme": "Gruvbox Dark"},
        },
    ),
]
servers = [_host("geko")]

if "target" in environ and environ["target"] not in dict(workstations + servers):
    raise PyinfraError(f"Unknown machine {_local or environ['target']!r}")
