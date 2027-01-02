import socket
from os import environ
from pathlib import Path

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


def _desktop(cosmic: str, ghostty: str) -> dict:
    return {
        "cosmic": _defaults["cosmic"] | {"theme": cosmic},
        "ghostty": _defaults["ghostty"] | {"theme": ghostty},
    }


workstations = [
    _host("brisingamen", desktop=_desktop("brisingamen", "Catppuccin Mocha")),
    _host("gleipnir", desktop=_desktop("gleipnir", "Gruvbox Dark")),
]
servers = [_host("geko")]

# Restrict --limit to one exact host and validate its task before connecting.
if "target" in environ:
    _options = {"-v", "-vv", "-vvv", "--debug", "--diff", "--yes", "-y", "--no-wait"}
    if set(environ["flags"].split()) - _options:
        raise PyinfraError("Unsupported pyinfra options. Target and task must be explicit.")
    _target = environ["target"]
    if _target not in dict(workstations + servers):
        _names = [data["machine_name"] for _, data in workstations + servers]
        raise PyinfraError(
            f"Unknown machine {_local or _target!r}. Choose from {', '.join(_names)}"
        )

    _role = "server" if _target in dict(servers) else "desktop"
    _task = environ["task"]
    _allowed = ["deploy", _role]
    _allowed.extend(p.stem for p in Path("tasks").glob("*.py"))
    _allowed.extend(f"{_role}/{p.stem}" for p in Path("tasks", _role).glob("*.py"))
    if _task not in _allowed:
        raise PyinfraError(f"Invalid task {_task!r}. Choose from {', '.join(_allowed)}")
