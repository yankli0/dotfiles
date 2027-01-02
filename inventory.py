from os import environ
from socket import gethostname

from pyinfra.api.exceptions import PyinfraError

# Machines
workstations: list[tuple[str, dict]] = [
    (
        "brisingamen",
        {
            "desktop": {
                "cosmic": {"theme": "brisingamen", "keyboard": {"caps_lock": "escape"}},
                "ghostty": {"theme": "Catppuccin Mocha"},
            }
        },
    ),
    (
        "gleipnir",
        {
            "desktop": {
                "cosmic": {"theme": "gleipnir", "keyboard": {"caps_lock": "escape"}},
                "ghostty": {"theme": "Gruvbox Dark"},
            }
        },
    ),
]
servers = [("geko", {})]

# Select one machine
if "target" not in environ:
    raise PyinfraError("A target is required")

_target = environ["target"]
_hostname = environ.get("hostname", "")  # noqa: SIM112 - exported by Just
if _hostname and _target != "@local":
    raise PyinfraError("--hostname is only valid for @local")

_name = _target
if _target == "@local":
    _name = _hostname or gethostname().split(".")[0]

_machines = dict(workstations + servers)
if _name not in _machines:
    raise PyinfraError(f"Unknown machine {_name!r}")

_selected = [(_target, {"machine_name": _name, **_machines[_name]})]
workstations = _selected if _name in dict(workstations) else []
servers = _selected if _name in dict(servers) else []
